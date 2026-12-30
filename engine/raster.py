"""Read local TXD textures and submit the original indexed geometry to Direct3D 9."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import ctypes as C
import struct
import re
from time import perf_counter
from PIL import Image
from .scene import GAME, SceneError, normalized, rgba
from .core import RenderCPU,model_key
from .profiles import describe

BASE=Path(__file__).resolve().parents[1]
@dataclass(slots=True)
class Texture:
    name:str
    w:int
    h:int
    fmt:int
    bits:bytes
    alpha:bool=True
    sampler:int=0x1102
    mips:tuple[bytes,...]=()

def chunks(buf):
    pos=0
    while pos+12<=len(buf):
        code,n,_=struct.unpack_from('<III',buf,pos)
        if pos+12+n>len(buf): raise SceneError('Повреждён TXD')
        yield code,buf[pos+12:pos+12+n]
        pos+=12+n

def txd(buf, *, levels=False):
    for typ,top in chunks(buf):
        if typ!=22:continue
        for code,chunk in chunks(top):
            if code!=21:continue
            key,raw=next(chunks(chunk))
            if key!=1 or len(raw)<92:continue
            platform,flags,name,mask,fmt,dfmt,w,h,bpp,mip,kind,alpha=struct.unpack_from('<II32s32sIIHH4B',raw)
            name=name.split(b'\0')[0].decode('latin1')
            base=88
            has_alpha=bool(alpha&1) if platform==9 else bool(dfmt)
            if platform==8:
                dfmt={1:b'DXT1',2:b'DXT2',3:b'DXT3',4:b'DXT4',5:b'DXT5'}.get(alpha)
                if dfmt is not None:dfmt=int.from_bytes(dfmt,'little')
                else:dfmt={1:25,2:23,3:26,5:21,6:22}.get((fmt>>8)&15,0)
            elif platform!=9:continue
            if fmt&0x2000:base+=1024
            if fmt&0x4000:base+=128
            if len(raw)<base+4: continue
            n=struct.unpack_from('<I',raw,base)[0]
            bits=raw[base+4:base+4+n]
            if n!=len(bits): continue
            if fmt&0x2000:
                palette=[bytes((b,g,r,a if fmt&0xf00==0x500 else 255)) for r,g,b,a in struct.iter_unpack('4B',raw[88:1112])]
                bits=b''.join(palette[i] for i in bits)
                dfmt=21
            if dfmt not in (21,22,23,24,25,26,0x31545844,0x32545844,0x33545844,0x34545844,0x35545844):continue
            chain=[]
            # UI textures retain only level zero. Mesh samplers can access the
            # original mip pyramid, including per-level RenderWare padding.
            if levels and mip>1 and not (fmt&0x6000):
                pos=base+4+n
                for level in range(1,min(mip,max(w,h).bit_length())):
                    if pos+4>len(raw):break
                    size=struct.unpack_from('<I',raw,pos)[0]
                    pos+=4
                    mw,mh=max(1,w>>level),max(1,h>>level)
                    need=(((mw+3)//4)*((mh+3)//4)*(8 if dfmt==0x31545844 else 16)
                          if dfmt>255 else mw*mh*(4 if dfmt in (21,22) else 2))
                    if size!=need or pos+size>len(raw):break
                    chain.append(bytes(raw[pos:pos+size]))
                    pos+=size
            yield Texture(name,w,h,dfmt,bits,has_alpha,flags,tuple(chain))
        break

class Library:
    def __init__(self,game=GAME):
        self.game=Path(game)
        self.files={}
        self.assets={}
        self.names=[]
        self.files["ps2btns"]=self.game/"models/pcbtns.txd"
        # A TXD on disk does not imply a resident R5-1 dictionary. These are the
        # named banks available to this clean debug profile in addition to LD_*.
        self.files["pcbtns"]=self.game/"models/pcbtns.txd"  # internal font icons only
        for f in sorted((self.game/'models/txd').glob('*.txd')):
            if f.stem.lower() not in ('loadscs','outro'):self.files[f.stem.lower()]=f
        for key in ('hud','fonts','particle'):self.files[key]=self.game/'models'/(key+'.txd')
        self.files['samaps']=self.game/'SAMP/samaps.txd'
    def load(self,bank):
        bank=bank.lower()
        f=self.files.get(bank)
        if not f:return
        if bank in self.assets:return
        self.assets[bank]={}
        for t in txd(f.read_bytes()):
            if bank=='particle' and t.name.lower()=='white':continue
            self.assets[bank][t.name.lower()]=t
            if bank!='pcbtns':self.names.append((bank if bank=='ps2btns' else f.stem)+':'+t.name)
    def get(self,name):
        bank,sep,key=name.lower().partition(':')
        if not sep or '\\' in name or '/' in name or len(name.encode('cp1251','replace'))>=64: return None
        self.load(bank)
        return self.assets.get(bank,{}).get(key)
    def catalog(self):
        for bank in self.files:self.load(bank)
        return sorted(set(self.names),key=str.lower)

class Device:
    def __init__(self,game=GAME):
        self.game=game
        self.library=Library(game)
        self.gpu={}
        self.alpha={0:False}
        dll=self.dll=C.CDLL(str(BASE/'native'/'raster.dll'))
        p,u,s=C.c_void_p,C.c_uint,C.c_char_p
        for name,restype,args in [('makeEngine',p,[]),('errorMessage',s,[]),('adapterName',s,[p]),
            ('beginModel',C.c_int,[p]),('uploadMips',C.c_int,[p,u,u,u,s,u,u]),
            ('upload',C.c_int,[p,u,u,u,s,u]),('beginFrame',C.c_int,[p,u,u,u,u,u,u,u]),
            ('drawBatch',C.c_int,[p,u,u,s,u,s,u,u,u]),('endFrame',C.c_int,[p,p,C.c_size_t]),
            ('releaseTexture',None,[p,u]),('dispose',None,[p])]:
            fn=getattr(dll,name)
            fn.argtypes=args
            fn.restype=restype
        self.dev=self.check(dll.makeEngine())
        self.name=dll.adapterName(self.dev).decode('mbcs','replace')
        self.cull=1
        self.alpha_ref=0
        self.address=3
    def check(self,value):
        if not value: raise SceneError(self.dll.errorMessage().decode('mbcs','replace'))
        return value
    def close(self):
        if self.dev:
            self.dll.dispose(self.dev)
            self.dev=None
    def texture(self,key):
        if key in self.gpu:return self.gpu[key]
        tex=self.library.get(key)
        if not tex:return None
        return self.set_texture(key,tex)
    def forget(self,key):
        if key in self.gpu:
            slot=self.gpu.pop(key)
            self.dll.releaseTexture(self.dev,slot)
            self.alpha.pop(slot,None)
    def set_texture(self,key,tex):
        self.forget(key)
        if tex.mips:
            raw=b''.join((tex.bits,*tex.mips))
            tid=self.check(self.dll.uploadMips(self.dev,tex.w,tex.h,tex.fmt,raw,len(raw),1+len(tex.mips)))
        else:
            tid=self.check(self.dll.upload(self.dev,tex.w,tex.h,tex.fmt,tex.bits,len(tex.bits)))
        self.gpu[key]=tid
        self.alpha[tid]=tex.alpha
        return tid
    def raster(self,batches,scene,transparent=False):
        w,h=scene['width'],scene['height']
        r,g,b,a=rgba(scene['clear'])
        bg=0 if transparent else (255<<24)|(r<<16)|(g<<8)|b
        dll,dev=self.dll,self.dev
        missing=[]
        ids=[]
        for batch in batches:
            tex=self.texture(batch.texture) if batch.texture else 0
            if tex is None:missing.append(batch.texture)
            ids.append(tex)
        self.check(dll.beginFrame(dev,w,h,bg,self.cull,self.alpha_ref,transparent,self.address))
        for t,batch in zip(ids,batches):
            if t is None: continue
            self.check(dll.drawBatch(dev,t,batch.kind,batch.vertices,len(batch.vertices)//28,
                        batch.indices,len(batch.indices)//2,batch.blend or self.alpha[t],batch.filtering))
        raw=C.create_string_buffer(w*h*4)
        self.check(dll.endFrame(dev,raw,len(raw)))
        if transparent:
            im=Image.frombytes('RGBA',(w,h),raw.raw,'raw','BGRA')
            im=Image.frombytes('RGBa',(w,h),im.tobytes()).convert('RGBA')
        else:im=Image.frombytes('RGB',(w,h),raw.raw,'raw','BGRX')
        return im,sorted(set(missing))

class Renderer:
    def __init__(self,game=GAME,font_txd=None,font_dat=None,model_mips=False):
        self.model_mips=bool(model_mips)
        self.game=Path(game)
        self.fonts=describe(font_txd or self.game/'models/fonts.txd',font_dat or self.game/'data/fonts.dat')
        self.cpu=RenderCPU(self.game,font_dat=Path(self.fonts['dat']))
        self.gpu=Device(self.game)
        self.gpu.library.files['fonts']=Path(self.fonts['txd'])
        try:
            if not all(self.gpu.library.get('fonts:'+key) for key in ('font1','font2')):
                raise SceneError('В словаре TXD не найдены font1 и font2')
        except BaseException:
            self.gpu.close()
            raise
        self.batches=[]
        self.cpu.has_texture=lambda key:not key.startswith("pcbtns:") and (key in self.gpu.gpu or self.gpu.library.get(key) is not None)
        self.models=None

    def render(self,scene,transparent=False,near=0.29999998211860657,*,capture=None):
        s=normalized(scene)
        t=perf_counter()
        previews={model_key(d):d for d in s['layers'] if d['font']==5 and d['visible']}
        warnings=[]
        if previews:
            if self.models is None:
                from .preview import Preview
                self.models=Preview(self.game,self.gpu,self.model_mips)
            old=[k for k in self.gpu.gpu if k.startswith('@model/') and k not in previews]
            for k in old[:max(0,len(old)+len(previews)-256)]:
                self.gpu.forget(k)
                self.models.notes.pop(k,None)
                self.models.details.pop(k,None)
            for key,d in previews.items():
                if key not in self.gpu.gpu or capture is not None:
                    tex=self.models.draw(d,key)
                    self.gpu.set_texture(key,tex)
                    if capture is not None:capture[key]=tex.bits
                else:self.gpu.gpu[key]=self.gpu.gpu.pop(key)
                warnings.extend(self.models.notes.get(key,()))
        self.batches,info=self.cpu.render(s,near)
        if previews:
            for row in info['layers']:
                layer=s['layers'][row['id']]
                if layer['font']==5:
                    row['preview']=self.models.details[model_key(layer)].copy()
        im,missing=self.gpu.raster(self.batches,s,transparent)
        info["fonts"]=self.fonts
        info.update(adapter=self.gpu.name,batches=len(self.batches),
                    quads=sum(len(b.vertices)//112 for b in self.batches),missing=sorted(set(info['missing']+missing)),
                    previewWarnings=sorted(set(warnings)),totalMs=round((perf_counter()-t)*1000,2))
        return im,info
    def close(self):
        self.gpu.close()
