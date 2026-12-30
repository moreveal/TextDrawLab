"""Black box Windows CLI tests. Override TDLAB_GAME to choose an installation."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from engine.scene import GAME

ROOT=Path(__file__).resolve().parents[1]
EXE=ROOT/'TextDrawLab.exe'
INSTALL=Path(os.environ.get('TDLAB_GAME') or GAME)
HUD=ROOT/'examples/hud.pwn'
MIRROR=ROOT/'examples/mirror.pwn'


@unittest.skipUnless(EXE.exists() and (INSTALL/'samp.dll').exists(),'local installation required')
class CLITests(unittest.TestCase):
    def setUp(self):
        folder=TemporaryDirectory(prefix='td lab ')
        self.addCleanup(folder.cleanup)
        self.cwd=Path(folder.name)

    def cli(self,*args,raw=b'',code=0):
        p=subprocess.run([EXE,'--game',INSTALL,*args],input=raw,cwd=self.cwd,
                         capture_output=True,timeout=60)
        self.assertEqual(p.returncode,code,p.stdout[-300:]+p.stderr[-300:])
        return [json.loads(row) for row in p.stdout.splitlines()]

    def test_pawn_file_and_stdin(self):
        result,=self.cli(HUD,'--strict','-o','тест кадра.png','--trace','trace.json')
        self.assertEqual(result['counts'],dict(total=7,visible=7,globalTD=4,playerTD=3,textures=4))
        info=json.loads(Path(result['report']).read_text('utf-8'))
        fill=info['layers'][5]
        self.assertEqual(fill['scope'],'player')
        self.assertGreater(fill['rect'][0],fill['rect'][2])
        self.assertTrue(json.loads(Path(result['trace']).read_text('utf-8'))['batches'])
        ref=result['png']
        same,=self.cli('-','--compare',ref,raw=HUD.read_bytes())
        self.assertTrue(same['comparison']['equal'])
        diff,=self.cli('-','--compare',ref,'--clear','000000',raw=HUD.read_bytes(),code=2)
        self.assertGreater(diff['comparison']['different'],0)
        self.assertTrue(Path(diff['comparison']['diff']).is_file())

    def test_repeated_renders_and_recovery(self):
        reqs=[
            {'id':0,'op':'sprites'},
            {'id':1,'file':str(MIRROR),'clear':'0A1F28','out':'first.png'},
            {'id':2,'pawn':'bad'},
            {'id':3,'file':'06-garage','out':'3d.png'},
            {'id':4,'file':str(MIRROR),'out':'second.png','compare':'first.png','clear':'0A1F28'},
            {'id':5,'pawn':'A=TextDrawCreate(90.0,40.5,"OK");TextDrawColor(A,variable);',
             'out':'alpha.png','size':'800x600','transparent':True,'strict':True},
            {'id':6,'scene':{'layers':[dict(x=12,y=10,font=5,model=0,size=[40,80])]},'out':'zero.png'},
            {'id':7,'op':'quit'}]
        out=self.cli('--stdio',raw=b''.join((json.dumps(x)+'\n').encode() for x in reqs))
        self.assertEqual([x['id'] for x in out],list(range(8)))
        self.assertEqual([x['ok'] for x in out],[True,True,False,True,True,False,True,True])
        self.assertIn('ld_spac:white',[x.lower() for x in out[0]['sprites']])
        self.assertTrue(out[4]['comparison']['equal'])
        self.assertTrue(out[5]['warnings'])
        with Image.open(out[5]['png']) as result:
            self.assertEqual((result.mode,result.size),('RGBA',(800,600)))
            self.assertEqual(result.getpixel((0,0))[3],0)

    def test_model_tiles(self):
        item=dict(font=5,model=411,text='_',background='00000000',vehicle=[6,0],x=20,y=20,size=[160,160])
        scene=dict(layers=[item,{**item,'x':360,'size':[-160,160]}, {**item,'visible':False}])
        reqs=[dict(id='first',scene=scene,out='a.png'),
              dict(id='tiles',scene=scene,out='b.png',previewDir='tiles',compare='a.png'),
              dict(id='again',scene=scene,out='c.png'),dict(id='quit',op='quit')]
        _,info,after,_=self.cli('--stdio',raw=b''.join((json.dumps(q)+'\n').encode() for q in reqs))
        self.assertTrue(info['ok'] and info['comparison']['equal'])
        self.assertEqual(len(info['previews']),2)
        paths=[Path(v) for v in info['previews']]
        self.assertNotEqual(*paths)
        self.assertEqual(paths[0].read_bytes(),paths[1].read_bytes())
        with Image.open(paths[0]) as tile:
            self.assertEqual(tile.size,(256,256))
            self.assertEqual(tile.mode,'RGBA')
            self.assertEqual(tile.getpixel((0,0))[3],0)
        report=json.loads(Path(after['report']).read_text('utf-8'))
        self.assertNotIn('png',report['layers'][0]['preview'])
        self.cli('--preview-dir',INSTALL,'--render','06-garage',code=1)

    def test_errors(self):
        p=self.cwd/'invalid.pwn'
        p.write_text('foo()',encoding='utf-8')
        result,=self.cli(p,code=1)
        self.assertIn('error',result)
        self.assertFalse(p.with_suffix('.png').exists())
        body='A = TextDrawCreate(14.5, 23.0, "Тест");'.encode('cp1251')
        result,=self.cli('-',raw=body)
        self.assertEqual(json.loads(Path(result['report']).read_text('utf-8'))['scene']['layers'][0]['text'],'Тест')
        err,=self.cli('-','--out','fake.png','--trace','fake.report.json',raw=body,code=1)
        self.assertFalse(err['ok'])


    def test_per_viewer_json_lines(self):
        viewer=ROOT/'examples/viewer.pwn'
        jobs=[dict(id=str(n),file=str(viewer),playerId=pid,pawnMode='replay',
                   hoverTarget=hover,out=f'viewer-{n}.png') for n,(pid,hover)
              in enumerate([(7,None),(8,None),(7,'Fare'),(7,None)])]
        rows=self.cli('--stdio','--strict',raw=''.join(json.dumps(j)+'\n' for j in jobs).encode())
        self.assertEqual(len(rows),4)
        scenes=[]
        for row in rows:
            self.assertTrue(row['ok'],row['warnings'])
            self.assertEqual(row['pawn']['queries'][0]['outputs']['globalText'],'NO FARE')
            scenes.append(json.loads(Path(row['report']).read_text('utf8'))['scene']['layers'][0])
        self.assertEqual([s['text'] for s in scenes],['FARE 07   $1280','FARE 08   $3888','FARE 07   $1280','FARE 07   $1280'])
        self.assertEqual([s['selected'] for s in scenes],[False,False,True,False])
        self.assertEqual(rows[0]['pixelSHA256'],rows[-1]['pixelSHA256'])
        self.assertEqual(len({r['pixelSHA256'] for r in rows}),3)

    def test_export_profiles(self):
        for scope in ('global','player'):
            for api in ('openmp','samp'):
                out=self.cwd/f'{api}-{scope}.inc'
                row,=self.cli(HUD,'--export-pawn',scope,'--api',api,'-o',out,'--strict')
                self.assertEqual((row['api'],row['scope'],row['warnings']),(api,scope,[]))
                source=out.read_text('utf8')
                self.assertIn('TextDrawColour(' if api=='openmp' else 'TextDrawColor(',source)
                self.assertIn('CreatePlayerTextDraw(' if scope=='player' else 'TextDrawCreate(',source)

if __name__=='__main__':unittest.main()
