"""Run the installed client's 2D routines in an isolated x86 CPU. No process access.
The imports, entry points and networking of the two files are never run.
The render device is a small in-memory implementation of the RW Im2D interface.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack, unpack_from, iter_unpack
from time import perf_counter
import re, json
from unicorn import Uc, UcError, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_MEM_INVALID
from unicorn.x86_const import (UC_X86_REG_EAX as EAX, UC_X86_REG_ECX as ECX,
 UC_X86_REG_ESP as ESP, UC_X86_REG_EIP as EIP, UC_X86_REG_FPCW as FPCW,
 UC_X86_REG_FPTAG as FPTAG, UC_X86_REG_FPSW as FPSW)
from .localize import decode_output, readable, pawn_literal
from .scene import GAME, SceneError, normalized, rgba, transmit, encoded

EXPECTED = {
 'gta_sa.exe':'f01a00ce950fa40ca1ed59df0e789848c6edcf6405456274965885d0929343ac',
 'samp.dll':'b72b5dbe725f81864ca3f78bc7063bda56cc05fc7188af822fa7a754432553a2'
}
# Only virtual addresses in the private Unicorn address space.
STACK=0x20000000
PARAMS=0x30000000
OBJ=PARAMS+0x100
STRING=PARAMS+0x1000
DEVICE=PARAMS+0x5000
CAMERA=DEVICE+0x1000
TX=DEVICE+0x2000
STUB=0x31000000
STOP=STUB+0x800
STATE=STUB+0x20
PRIMITIVE=STUB+0x30
INDEXED=STUB+0x34
FONTDATA=0xc718b0
FONT_SPRITES=0xc71ad0
HOVER=0x9d1
ORIGIN=0x9c1
SPRITE_TABLE=0x1026b568
SPRITE_SLOTS=0x1026b888
ALLOCATE_SLOT=0x100b2b20
DRAW_SPRITE_RECT=0x100b2ca0
SPRITE_LOAD=0x100b2cd0
DRAW=0x100b3480
CONSTRUCTOR=0x100b36e0
FLUSH=0x719840
SCREEN=0xc17044
FONTS=['fonts:font2','fonts:font1',None,'pcbtns:up','pcbtns:down','pcbtns:left','pcbtns:right']

@dataclass(slots=True)
class Batch:
    texture: str | None
    kind: int
    vertices: bytes
    indices: bytes
    blend: bool
    filtering: int
    layer: int
    def points(self):
        return list(iter_unpack('<4fI2f',self.vertices))

def read_fonts(path):
    clean='\n'.join(line.split('#')[0].strip() for line in path.read_text('latin1').splitlines())
    result=bytearray(420)
    parts=re.split(r'\[([A-Z_]+)\]',clean)
    for k,data in zip(parts[1::2],parts[2::2]):
        nums=list(map(int,data.split()))
        if k=='FONT_ID':
            index=nums[0]*210
            if index not in (0,210): raise SceneError('Неверный FONT_ID')
        if k=='PROP':
            if len(nums)!=208: raise SceneError('Ожидалось 26 строк по 8 ширин')
            result[index:index+208]=bytes(nums)
        if k=='UNPROP': result[index+209]=nums[0]
        if k=='REPLACEMENT_SPACE_CHAR': result[index+208]=nums[0]
    return bytes(result)

def image_sections(raw):
    pe=unpack_from('<I',raw,60)[0]
    ns,opsize=unpack_from('<H12xH',raw,pe+6)
    base=unpack_from('<I',raw,pe+52)[0]
    size=unpack_from('<I',raw,pe+80)[0]
    sections=[]
    for j in range(ns):
        pos=pe+24+opsize+40*j
        va,n,p=unpack_from('<III',raw,pos+12)
        if n: sections.append((base+va,raw[p:p+n]))
    return base,(size+4095)&~4095,sections

def model_key(d):
    # The source raster depends only on the preview parameters, not the sprite's final rectangle.
    stream=transmit(d)
    return '@model/'+sha256(stream[27:31]+stream[41:]).hexdigest()[:32]

def f32(n):return unpack('<I',pack('<f',n))[0]

class RenderCPU:
    def __init__(self,game=GAME,debug=False,font_dat=None):
        self.game=Path(game)
        self.debug=debug
        self.cpu=c=Uc(UC_ARCH_X86,UC_MODE_32)
        self.put=c.mem_write
        self.get=lambda a,n: bytes(c.mem_read(a,n))
        self.w32=lambda a,i:self.put(a,pack('<I',i&0xffffffff))
        self.r32=lambda a:unpack('<I',c.mem_read(a,4))[0]
        for name,digest in EXPECTED.items():
            raw=(self.game/name).read_bytes()
            if sha256(raw).hexdigest()!=digest: raise SceneError(f'{name} не совпадает с проверенной сборкой GTA US 1.0 / SA-MP 0.3.7-R5-1')
            base,size,sections=image_sections(raw)
            c.mem_map(base,size)
            for address,block in sections:self.put(address,block)
        c.mem_map(STACK,0x100000)
        c.mem_map(PARAMS,0x40000)
        c.mem_map(STUB,0x1000)
        self.put(STUB,b'\xc3'*0x1000)
        self.w32(0xc97b24,DEVICE)
        self.w32(0xc1703c,CAMERA)
        self.w32(CAMERA+0x80,f32(0.29999998211860657))
        self.w32(DEVICE+0x18,f32(0))
        for a in [STATE,PRIMITIVE,INDEXED]: self.w32(DEVICE+a-STUB,a)
        c.hook_add(UC_HOOK_CODE,self._rw,begin=STUB,end=STUB+0x70)
        c.hook_add(UC_HOOK_CODE,self._texture,begin=SPRITE_LOAD,end=SPRITE_LOAD)
        c.hook_add(UC_HOOK_MEM_INVALID,self._invalid)
        for a in (0x71a700,0x719b40,0x727b60,DRAW_SPRITE_RECT):
            c.hook_add(UC_HOOK_CODE,self._observe,begin=a,end=a)
        self.error=''
        self.textures={}
        self.has_texture=None
        self.bindings=json.loads(Path(__file__).with_name('controls.json').read_text('utf-8'))
        for i,(name,_) in enumerate(self.bindings):
            self.put(0xb703bc+i*40,name.encode('ascii').ljust(40,b'\0'))
        c.hook_add(UC_HOOK_CODE,self._key,begin=0x5303d0,end=0x5303d0)
        self.put(FONTDATA,read_fonts(font_dat or self.game/'data/fonts.dat'))
        for i,k in enumerate(FONTS):
            if k:self._sprite(i,k)
        # CHudColours ctor palette, for the verified GTA build.
        self.put(0xbab22c,b''.join(bytes((*rgb,255)) for rgb in [(180,25,29),(54,104,44),(50,60,127),
                 (172,203,241),(225,225,225),(0,0,0),(144,98,16),(168,110,252),(150,150,150),
                 (104,15,17),(38,71,31),(226,192,99),(74,90,107),(20,25,200),(255,255,0)]))
        # Direct3D9 sets x87 precision control to 24 significand bits.
        self.fp=0x007f
        self.hud=True
        self.ready=c.context_save()
        self.snapshot=[(a,self.get(a,n)) for a,n in [(0xc716a0,0x460),(0xc80450,0x160)]]
    def _sprite(self,i,key):
        addr=TX+i*32
        self.w32(addr,addr+8)
        self.w32(addr+8,addr+16)
        self.textures[addr+16]=key
        if i<len(FONTS):self.w32(FONT_SPRITES+4*i,addr+8)
        else:self.w32(SPRITE_TABLE+(i-8)*4,addr)
    def _observe(self,c,a,size,data):
        sp=c.reg_read(ESP)
        if a==0x71a700:
            self.pos=list(unpack('<ff',self.get(sp+4,8)))
        elif a==0x719b40:
            ret=self.r32(sp)
            if 0x71a220<=ret<0x71a5e0:
                x,y,start,end,spacing=unpack('<ffIIf',self.get(sp+4,20))
                self.lines.append([x,y,max(0,end-start)])
        elif a in (0x727b60,DRAW_SPRITE_RECT):
            ptr=self.r32(sp+(4 if a==0x727b60 else 8))
            x1,y1,x2,y2=unpack('<4f',self.get(ptr,16))
            self.rect=[x1,y1,x2,y2] if a==0x727b60 else [x1,y2,x2,y1]
            if a==DRAW_SPRITE_RECT:self.pos=[x1,y2]
    def _invalid(self,c,access,a,n,val,data):
        self.error=f'недоступная область {a:#x}, {n} байт'
        return False
    def _return(self,value=0,drop=0):
        c=self.cpu
        p=c.reg_read(ESP)
        c.reg_write(EAX,value)
        c.reg_write(ESP,p+4+drop)
        c.reg_write(EIP,self.r32(p))
    def _key(self,c,a,size,data):
        action,dest,limit=unpack('<3I',self.get(c.reg_read(ESP)+4,12))
        label=self.bindings[action][1].encode('latin1') if action<len(self.bindings) else b''
        self.put(dest,label[:limit-1]+b'\0')
        self._return(len(label),12)
    def _texture(self,c,a,size,data):
        # CTextDraw::SetText passes the TXD name here. Actual file IO is handled by the host.
        index=self.r32(OBJ+0x9a3)
        key=self.get(OBJ,801).split(b'\0')[0].decode('latin1').lower()
        if index<200 and self.has_texture and not self.has_texture(key):
            self.missing.add(key)
            self.w32(SPRITE_TABLE+4*index,0)
        elif index<200:self._sprite(8+index,key)
        self._return(1)
    def _rw(self,c,addr,size,data):
        p=c.reg_read(ESP)+4
        if addr==STATE:
            key,value=unpack('<II',self.get(p,8))
            self.states[key]=value
        elif addr==PRIMITIVE or addr==INDEXED:
            kind,v,n,idx,num=unpack('<5I',self.get(p,20))
            if n>65535 or (addr==INDEXED and num>196608): raise SceneError('Слишком много вершин')
            tex=self.textures.get(self.states.get(1,0))
            b=Batch(tex,kind,self.get(v,n*28),self.get(idx,num*2) if addr==INDEXED else b'',
                    bool(self.states.get(12,1)),self.states.get(9,2),self.index)
            self.batches.append(b)
        c.reg_write(EAX,1)
    def _call(self,addr,*args,this=0,limit=2800000):
        c=self.cpu
        sp=STACK+0xff000-4*(1+len(args))
        self.put(sp,pack('<'+'I'*(len(args)+1),STOP,*args))
        c.reg_write(ESP,sp)
        c.reg_write(ECX,this)
        try:
            c.emu_start(addr,STOP,count=limit)
            if c.reg_read(EIP)!=STOP: raise SceneError('Превышен лимит команд для одной надписи')
        except UcError as ex:
            pc=c.reg_read(EIP)
            raise SceneError(f'GTA / R5-1, #{self.index}, {addr:#x} → {pc:#x}: {ex}. {self.error}') from None
        return c.reg_read(EAX)
    def begin(self,w,h,near):
        self.index=-1
        self.error=''
        self.cpu.context_restore(self.ready)
        self.cpu.reg_write(FPCW,self.fp)
        self.cpu.reg_write(FPTAG,0xffff)
        self.cpu.reg_write(FPSW,0)
        for a,b in self.snapshot:self.put(a,b)
        self.put(SPRITE_SLOTS,b'\0'*800)
        self.put(SPRITE_TABLE,b'\0'*800)
        self.w32(CAMERA+0x80,f32(near))
        self.put(SCREEN,pack('<II',w,h))
        self.batches=[]
        self.states={9:2,12:int(self.hud)}
        self.missing=set()
        self._call(0x727350)
        self._call(0x719800)
        for addr,args in [(0x719500,(f32(255),)),(0x719400,(f32(w),0)),(0x719420,(0,)),(0x7194f0,(0,))]:
            self._call(addr,*args)
    def draw(self,d,encoding):
        self.lines=[];self.pos=None;self.rect=None
        raw=encoded(d,encoding)
        nbytes=len(raw)
        if len(raw)>799:raw=raw[:800]
        self.put(PARAMS,transmit(d))
        self.put(STRING,raw+b'\0')
        self.put(OBJ,b'\0'*2518)
        self._call(CONSTRUCTOR,PARAMS,STRING,this=OBJ)
        if d['selected']: self.put(OBJ+HOVER,b'\1'+rgba(d['hover']))
        if d['font']==5:
            key=model_key(d)
            if not self.has_texture or not self.has_texture(key):
                raise SceneError('Не удалось построить текстуру модели из локальных ресурсов')
            slot=self._call(ALLOCATE_SLOT)
            if slot>=200:raise SceneError('В пуле больше 200 текстур')
            self.w32(OBJ+0x9a3,slot)
            self._sprite(8+slot,key)
        self._call(DRAW,this=OBJ)
        output=self.get(OBJ,801).split(b'\0')[0]
        return dict(id=self.index,pos=self.pos,rect=self.rect,lines=self.lines,drawn=bool(self.get(OBJ+0x9bf,1)[0]),hit=list(unpack('<4i',self.get(OBJ+ORIGIN,16))),
                    text=(readable(d['text'],encoding) if output==raw else decode_output(output,encoding)),
                    bytes=nbytes,pawnLiteral=pawn_literal(output),
                    resolved=decode_output(self.get(OBJ+801,1602).split(b'\0')[0],encoding) if d['font']<4 else '')
    def render(self,scene,near=0.29999998211860657):
        s=normalized(scene)
        t=perf_counter()
        self.begin(s['width'],s['height'],near)
        rows=[]
        for i,d in enumerate(s['layers']):
            if not d['visible']:continue
            self.index=i
            rows.append(self.draw(d,s['encoding']))
        self._call(FLUSH)
        return self.batches,dict(layers=rows,near=near,missing=sorted(self.missing),ms=round(1000*(perf_counter()-t),2))
