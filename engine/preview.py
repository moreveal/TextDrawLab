"""Static 256x256 SA-MP model previews from PC IMG/IDE/COL/DFF/TXD data.
Camera convention: look down -Y, local Z up. No runtime game state.
"""
from __future__ import annotations

import ctypes as C
from math import sin, cos, radians
from functools import lru_cache

import numpy as np
from .archive import Archive
from .dff import parse
from .scene import SceneError, rgba
from .raster import Texture, txd

REMAP = {570:538, 569:537, 1373:18631, 3118:18631, 3552:18631, 3553:18631}
VERTEX = np.dtype([('pos','<f4',(4,)), ('color','u1',(4,)), ('uv','<f4',(2,))])
assert VERTEX.itemsize==28

# Scene light added by R4, plus a fixed daylight approximation for the game
# world. The direction is GTA SA's -135 degree azimuth at 45 degrees elevation.
SUN=np.array((-.5,-.5,2**-.5),dtype='f4')
HALF=SUN+np.array((0,1,0),dtype='f4')
HALF/=np.linalg.norm(HALF)
PAINT={(60,255,0):0,(255,0,175):1,(0,255,255):2,(255,0,255):3}
CLEAN='vehiclegrunge256'



def matrix(angles):
    x,y,z = map(radians,angles)
    rx = np.array(((1,0,0),(0,cos(x),-sin(x)),(0,sin(x),cos(x))))
    ry = np.array(((cos(y),0,sin(y)),(0,1,0),(-sin(y),0,cos(y))))
    rz = np.array(((cos(z),-sin(z),0),(sin(z),cos(z),0),(0,0,1)))
    return (rx@ry@rz).T.astype('f4')


def position(model_id,kind,sphere,zoom):
    cx,_,cz,r=sphere
    if kind=='ped':
        return (0,-2.25*zoom,.15 if model_id==162 else .05)
    if kind=='vehicle':
        return (0,-5.5-2.5*r if model_id in (449,537,538) else -(1+2*r)*zoom,0)
    return (-cx,-(.1+2.25*r)*zoom,-cz)


class Preview:
    def __init__(self,game,gpu,model_mips=False):
        self.model_mips=bool(model_mips)
        self.game=game
        self.archive=Archive(game)
        self.gpu=gpu
        self.notes={}
        self.details={}
        self.load=lru_cache(12)(self._load)

    def _load(self,model_id):
        if model_id==0:
            from .player import load_player
            meshes,textures=load_player(self.game)
            return 'ped',(0,0,0,1),meshes,textures
        entry=self.archive.model(model_id)
        meshes=parse(entry.dff,entry.wheel_scale,
                     ped_ifp=self.game/'anim'/'ped.ifp' if entry.kind=='ped' else None)
        if not meshes:raise SceneError(f'В модели {model_id} нет геометрии')
        sphere=entry.sphere
        if not sphere or sphere[3]<=0:
            all_v=np.vstack([m.vertices for m in meshes])
            center=(all_v.max(0)+all_v.min(0))/2
            sphere=(*center,np.linalg.norm(all_v-center,axis=1).max())
        names={p.name for p in meshes if p.name}
        textures={}
        for buf in entry.txds:
            for t in txd(buf,levels=self.model_mips):
                key=t.name.strip().lower()
                if key in names:textures.setdefault(key,t)
                # rose.dff's material keeps the old model name; the PC
                # dictionary contains the same skin under its new name.
                if model_id==290 and key=='rose' and 'rosenberg' in names:
                    textures.setdefault('rosenberg',t)
        return entry.kind,sphere,meshes,textures

    def _colors(self,p,kind,palette,rotation):
        """Diffuse BGRA for the fixed function device. Keep material and
        vertex alpha independent of the preview sprite's final tint.
        """
        rgb=p.color[:3]
        lights=kind=='vehicle' and p.name.startswith('vehiclelights')
        channel=PAINT.get(rgb) if kind=='vehicle' and not lights else None
        if channel is not None:
            rgb=self.archive.color(palette[channel])
        elif lights or not (p.flags & 0x40):
            rgb=(255,255,255)
        base=np.asarray(rgb,dtype='f4')
        n=len(p.vertices)
        lambert=np.zeros(n,dtype='f4')
        lit=bool(p.flags & 0x20)
        if lit and p.flags & 0x10:
            normals=p.normals @ rotation
            lambert=np.maximum(0,normals @ SUN)
        if kind=='vehicle':
            # The stock vehicle pipe renders clean paint for a newly
            # instantiated preview. Unpainted trim keeps its RW material.
            painted=channel is not None and (p.reflection>0 or p.name==CLEAN)
            if lights:
                factor=np.ones(n,dtype='f4')
            elif painted:
                factor=1.+(60./255.)*p.diffuse*lambert
            elif p.frame.startswith('wheel_'):
                # Metal rims reflect more ambient light than the rubber tyre.
                factor=1.15*p.ambient+1.5*p.reflection+.08*p.diffuse*lambert
            else:
                factor=1.25*p.ambient+.15*p.diffuse*lambert
            colors=base*factor[:,None]
            if lit and (p.flags & 0x10) and p.specular>0 and p.reflection>0:
                # The material provides the intensity of the white highlight.
                # Approximate the environment with a fixed parallel viewer.
                shine=np.maximum(0,normals @ HALF)**16
                shine*=np.minimum(1.,p.specular)*170.*(lambert>0)
                colors+=shine[:,None]
        else:
            factor=(p.ambient*1.12+.25*p.diffuse*lambert) if lit else np.zeros(n,dtype='f4')
            colors=base*factor[:,None]
        if p.prelit is not None:
            colors+=base*(p.prelit[:,:3].astype('f4')/255.)
        elif not lit and kind!='vehicle':
            colors[:]=base
        result=np.empty((n,4),dtype='u1')
        result[:,:3]=np.clip(colors[:,::-1]+.5,0,255).astype('u1')
        result[:,3]=p.color[3]
        if p.prelit is not None:
            result[:,3]=(p.prelit[:,3].astype('u2')*p.color[3]+127)//255
        return result

    def draw(self,d,key):
        model=REMAP.get(d['model'],d['model'])
        zoom=d['zoom']
        if not .001<=zoom<=100:raise SceneError('Для 3D нужен масштаб 0.001…100')
        kind,sphere,meshes,textures=self.load(model)
        rotation=matrix([0,0,180] if model==18631 else d['rotation'])
        origin=np.asarray(position(model,kind,sphere,zoom),dtype='f4')
        unknown=sorted({m.name for m in meshes if m.name and m.name not in textures})
        self.notes[key]=[f'Модель {model} · не найдены текстуры '+', '.join(unknown)] if unknown else []
        palette=self.archive.vehicle_colors(model,d['vehicle']) if kind=='vehicle' else None
        if palette and any(v in (-1,65535) for v in d['vehicle']):
            self.notes[key].append(f'Модель {model} · автоматический цвет воспроизведён по первой комбинации carcols.dat.')
        if palette and any(v not in (-1,65535) and v>255 for v in d['vehicle']):
            self.notes[key].append(f'Модель {model} · цвет вне палитры 0…255, проверьте параметры.')
        r,g,b,a=rgba(d['background'])
        clear=(a<<24)|(r<<16)|(g<<8)|b
        gpu=self.gpu
        dll,dev=gpu.dll,gpu.dev
        materials={}
        try:
            for name,tex in textures.items():
                if kind=='vehicle' and name==CLEAN:continue
                materials[name]=gpu.set_texture('@mesh/'+name,tex)
            gpu.check(dll.beginFrame(dev,256,256,clear,1,0,0,1))
            gpu.check(dll.beginModel(dev))
            for p in sorted(meshes,key=lambda m:m.color[3]<255):
                world=p.vertices @ rotation+origin
                # In left-handed camera coordinates X points right and Z is depth.
                # Project and clip the complete triangle in D3D, even across Z=0.
                triangles=p.triangles
                if not len(triangles):continue
                vertices=np.empty(len(world),dtype=VERTEX)
                vertices['pos'][:,0]=-world[:,0]
                vertices['pos'][:,1]=world[:,2]
                vertices['pos'][:,2]=-world[:,1]
                vertices['pos'][:,3]=1.
                vertices['color']=self._colors(p,kind,palette,rotation)
                vertices['uv']=p.uv
                tex=materials.get(p.name,0)
                sampler=textures[p.name].sampler if tex else 0x1102
                # Stock car TXDs often declare point filtering. GTA promotes
                # these to linear when loading the texture dictionary.
                if (sampler&255)==1:sampler+=1
                blend=gpu.alpha[tex] or p.color[3]!=255 or (p.prelit is not None and np.any(p.prelit[:,3]!=255))
                # Remap each material split to local 16-bit indices.
                for start in range(0,len(triangles),21000):
                    indices=triangles[start:start+21000]
                    if len(vertices)>65536:
                        unique,indices=np.unique(indices,return_inverse=True)
                        verts=vertices[unique]
                    else:verts=vertices
                    gpu.check(dll.drawBatch(dev,tex,3,verts.tobytes(),len(verts),
                        indices.astype('<u2').tobytes(),indices.size,int(blend),sampler))
            raw=C.create_string_buffer(256*256*4)
            gpu.check(dll.endFrame(dev,raw,len(raw)))
            pixels=raw.raw
            mask=np.frombuffer(pixels,dtype='<u4').reshape(256,256)!=clear
            ys,xs=np.where(mask)
            bounds=None
            if len(xs):
                bounds=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
            else:
                self.notes[key].append(f'Модель {model} · нет пикселей, отличных от фона. Проверьте угол и zoom.')
            self.details[key]=dict(model=model,kind=kind,origin=origin.tolist(),
                sphere=[float(v) for v in sphere],colors=palette,
                materials=len(meshes),triangles=sum(len(m.triangles) for m in meshes),
                missing=unknown,bounds=bounds,resolution=256,
                mipmaps=self.model_mips,levels=max((1+len(t.mips) for t in textures.values()),default=0),
                touchesEdge=bool(bounds and (0 in bounds[:2] or 256 in bounds[2:])),
                changedPixels=int(mask.sum()))
            return Texture(key,256,256,21,pixels)
        finally:
            for name in materials:gpu.forget('@mesh/'+name)
