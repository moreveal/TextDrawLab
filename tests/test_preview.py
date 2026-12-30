"""Offline checks for the model rasterizer. No screenshots needed."""
from pathlib import Path
import os
import unittest
import numpy as np
from engine.dff import Mesh
from engine.preview import Preview, matrix
from engine.raster import Device, Renderer, txd
from engine.scene import GAME, normalized
from engine.core import model_key

INSTALL=Path(os.environ.get('TDLAB_GAME') or GAME)
HAS_GAME=(INSTALL/'samp.dll').is_file() and (INSTALL/'models/gta3.img').is_file()


def scene(*layers):
    return normalized(dict(width=640,height=448,clear='172330',layers=list(layers)))


def model(mid, **overrides):
    args=dict(x=80,y=50,font=5,model=mid,text='_',size=[256,256],
              background='00000000',rotation=[-12,0,-36],vehicle=[6,1])
    return {**args,**overrides}


class ProjectionTests(unittest.TestCase):
    def test_orientation(self):
        np.testing.assert_allclose(np.array([1,0,0])@matrix([0,0,90]),[0,1,0],atol=1.e-6)
        np.testing.assert_allclose(matrix([25,34,-91])@matrix([25,34,-91]).T,np.eye(3),atol=1.e-6)

    def test_texture_identity(self):
        layers=scene(model(411),model(411,selected=True,x=100,size=[-300,200]),
                     model(411,vehicle=[127,1]),model(411,zoom=.9),model(411,background='FF770010'))['layers']
        keys=list(map(model_key,layers))
        self.assertEqual(keys[0],keys[1])
        self.assertEqual(len(set(keys)),4)

    def test_intersecting_triangle_is_clipped(self):
        # The third vertex sits behind the eye. A per-vertex rejection would
        # wrongly drop the entire polygon. This test uses no external models.
        gpu=Device()
        self.addCleanup(gpu.close)
        points=np.array([[.045,-.1,-.06],[-.045,-.1,-.06],[0,.25,.06]],dtype='f4')
        mesh=Mesh('test','',(255,255,255,255),points,np.zeros_like(points),np.zeros((3,2),'f4'),
                  np.array([[0,1,2]],'i4'),(0,0,0,.04))
        preview=object.__new__(Preview)
        preview.gpu=gpu
        preview.notes={}
        preview.details={}
        preview.model_mips=False
        preview.load=lambda _:('object',mesh.sphere,[mesh],{})
        params=scene(model(1274,rotation=[0,0,0]))['layers'][0]
        preview.draw(params,'probe')
        details=preview.details['probe']
        self.assertGreater(details['changedPixels'],0)
        self.assertTrue(details['touchesEdge'])
        mesh.vertices[:,1]=1.
        preview.draw(params,'away')
        self.assertEqual(preview.details['away']['changedPixels'],0)
        self.assertIsNone(preview.details['away']['bounds'])


@unittest.skipUnless(HAS_GAME,'local GTA SA and R4 assets required')
class PreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.renderer=Renderer(INSTALL)
        cls.addClassCleanup(cls.renderer.close)

    def test_palette_and_default(self):
        layers=[model(411,vehicle=[color,0]) for color in (6,127,255,-1)]
        images=[]
        for layer in layers:
            im,report=self.renderer.render(scene(layer))
            data=report['layers'][0]['preview']
            self.assertEqual(data['kind'],'vehicle')
            self.assertEqual(data['missing'],[])
            self.assertFalse(data['touchesEdge'])
            self.assertGreater(data['changedPixels'],100)
            images.append(im.tobytes())
        self.assertEqual(len(set(images)),4)
        self.assertEqual(data['colors'][:2],(12,0))
        self.assertTrue(any('carcols.dat' in msg for msg in report['previewWarnings']))

    def test_model_cases_and_2d_recovery(self):
        flat=scene(dict(text='LD_SPAC:white',font=4,x=5,y=6,size=[75,80]))
        before,_=self.renderer.render(flat)
        for mid in (0,7,162,290,452,522,594,1274,356,19142,19830):
            with self.subTest(mid=mid):
                image,info=self.renderer.render(scene(model(mid)))
                preview=info['layers'][0]['preview']
                self.assertGreater(preview['changedPixels'],0)
                self.assertFalse(preview['missing'])
                self.assertFalse(preview['mipmaps'])
                self.assertEqual(preview['resolution'],256)
        after,_=self.renderer.render(flat)
        self.assertEqual(before.tobytes(),after.tobytes())

    def test_mips(self):
        renderer=Renderer(INSTALL,model_mips=True)
        self.addCleanup(renderer.close)
        _,info=renderer.render(scene(model(1274)))
        preview=info['layers'][0]['preview']
        self.assertTrue(preview['mipmaps'])
        self.assertGreater(preview['levels'],1)
        self.assertGreater(preview['changedPixels'],0)

    def test_auto_and_explicit_reordered(self):
        a,b=model(411,vehicle=[-1,-1]),model(411,vehicle=[12,1])
        ia,_=self.renderer.render(scene(a))
        self.renderer.render(scene(model(411,vehicle=[255,0])))
        ib,_=self.renderer.render(scene(b))
        self.assertEqual(ia.tobytes(),ib.tobytes())


if __name__=='__main__':unittest.main()
