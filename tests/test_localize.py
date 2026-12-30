"""SanLtd character slots, preservation of Pawn bytes and external font profiles."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from engine import pawn
from engine.localize import (LETTERS, game_bytes, font_warnings, pawn_literal, source_text)
from engine.profiles import describe, resolve_fonts
from engine.scene import GAME, SceneError, encoded

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT/'TextDrawLab.exe'
INSTALL = Path(os.environ.get('TDLAB_GAME') or GAME)
RUS = Path(os.environ.get('TDLAB_SANLTD') or ROOT.parent/'SanLtd')


class EncodingTests(unittest.TestCase):
    def test_sanltd(self):
        self.assertEqual(game_bytes("Шефролл","sanltd").hex(),"8e6598706f9e9e")
        self.assertEqual(game_bytes("Ёё Йй цЪы @*~n~","sanltd"),b'Ee \x86\x9d \xa0\x90\xa8 |]~n~')
        self.assertEqual(game_bytes("~r~a\r\nШаг","translit"),b"~r~a~n~Shag")
        self.assertEqual(game_bytes("ф","cp1251"),b'\xf4')
        with self.assertRaises(UnicodeEncodeError):game_bytes("₽","sanltd")

    def test_punctuation_slots(self):
        text=r'T = TextDrawCreate(1.0,2.0,"\x2A;\x40;*@");'
        s,notes=pawn.loads(text)
        self.assertFalse(notes)
        self.assertEqual(encoded(s['layers'][0],'sanltd'),b'*@]|')
        baked,lines=pawn.bake(text)
        self.assertEqual(lines,[1])
        self.assertIn(r'"\x2A;\x40;]|"',baked)
        self.assertEqual(pawn.bake(baked),(baked,[]))

    def test_roundtrip(self):
        expected=game_bytes(LETTERS+LETTERS.lower(),'sanltd')
        literal=pawn_literal(expected)
        self.assertTrue(literal.isascii())
        scene,warnings=pawn.loads('T = TextDrawCreate(1.0,2.0,'+literal+');')
        self.assertFalse(warnings)
        self.assertEqual(encoded(scene['layers'][0],'sanltd'),expected)
        for raw in (b'\x98',b'\\x98;',b'\\152;'):
            scene,notes=pawn.loads(source_text(b'T = TextDrawCreate(1.0,2.0,"'+raw+b'A");'))
            self.assertFalse(notes)
            for enc in ['sanltd','cp1251','latin1','utf-8']:
                self.assertEqual(encoded(scene['layers'][0],enc),b'\x98A')

    def test_bake_scope(self):
        initial=('// TextDrawSetString(X, "Оставить");\r\n'
                 'T = TextDrawCreate(1.0, 2.0, "Шефролл"); /* "Мир" */\r\n'
                 'TextDrawSetString(T, text("Пицца"));\r\n'
                 'TextDrawSetString(T, /*а*/"Б");\r\n'
                 'P = CreatePlayerTextDraw(id, f(x,y), 1.0, "Шаг");\r\n'
                 'PlayerTextDrawSetString(id,P,"ф");\r\n'
                 'SendClientMessage(id,-1,"Текст");\r\n'
                 'TextDrawSetString(T, "Л" ... "Б");\r\n'
                 'TextDrawSetString(T, "\\x98;");\r\n')
        out,lines=pawn.bake(initial)
        self.assertEqual(lines,[2,4,5,6])
        self.assertIn(r'"\x8E;e\x98;po\x9E;\x9E;"',out)
        self.assertEqual(out.count('\r\n'),initial.count('\r\n'))
        for value in ('Оставить','Мир','Пицца','/*а*/','Текст','"Л" ... "Б"'):
            self.assertIn(value,out)
        self.assertEqual(pawn.bake(out),(out,[]))

    def test_diagnostics(self):
        info={'layers':[{'id':0}],'fonts':{'sanltd':True}}
        scene={'encoding':'sanltd','layers':[dict(font=0,text='ЪЫЬ')]}
        self.assertIn('ЪЫЬ',font_warnings(scene,info)[0])
        scene['layers'][0]['font']=1
        self.assertFalse(font_warnings(scene,info))
        info['fonts']={'stock':True}
        self.assertIn('GTA US',font_warnings(scene,info)[0])
        with self.assertRaises(SceneError):resolve_fonts(INSTALL,'game',txd='test')

    def test_no_external_fonts(self):
        with TemporaryDirectory() as tmp, patch.dict(os.environ,TDLAB_SANLTD=tmp):
            root=Path(tmp)/'client'
            (root/'models').mkdir(parents=True)
            (root/'models/fonts.txd').write_bytes(b'test')
            self.assertEqual(resolve_fonts(root,'auto'),resolve_fonts(root,'game'))
            with self.assertRaises(SceneError):resolve_fonts(root,'sanltd')


@unittest.skipUnless(EXE.exists(),'CLI required')
class Commands(unittest.TestCase):
    def command(self,*args,body=b'',code=0):
        proc=subprocess.run([EXE,'--game',INSTALL,*args],input=body,capture_output=True,timeout=60)
        self.assertEqual(proc.returncode,code,proc.stdout[-280:]+proc.stderr[-280:])
        return [json.loads(row) for row in proc.stdout.splitlines()]

    def test_unverified_profile(self):
        with TemporaryDirectory() as folder:
            txd,dat=Path(folder)/'fonts.txd',Path(folder)/'fonts.dat'
            txd.write_bytes(b'unknown')
            dat.write_bytes(b'unknown')
            args=['--fonts','--font-txd',txd,'--font-dat',dat]
            auto,=self.command(*args)
            self.assertFalse(auto['fonts']['sanltd'])
            err,=self.command(*args,'--font-profile','sanltd',code=1)
            self.assertIn('SanLtd',err['error'])

    def test_pawn_update(self):
        with TemporaryDirectory() as folder:
            for enc in ('cp1251','utf-8','utf-8-sig'):
                src=Path(folder)/'эскиз.inc'
                dst=src.with_suffix('.pwn')
                original='// корзина\r\nA = TextDrawCreate(1.0,2.0,"ф");\r\n'
                src.write_bytes(original.encode(enc))
                res,=self.command('--bake-pawn',src,'-o',dst)
                self.assertEqual(res['converted'],1)
                self.assertEqual(dst.read_bytes(),original.replace('ф',r'\x98;').encode(enc))
                self.command('--bake-pawn',src,'-o',src,code=1)
                self.assertEqual(src.read_bytes(),original.encode(enc))

    @unittest.skipUnless((INSTALL/'samp.dll').is_file() and (RUS/'models/fonts.txd').is_file(),'local SanLtd pair required')
    def test_stream_and_render(self):
        with TemporaryDirectory() as tmp:
            src=Path(tmp)/'menu.inc'
            src.write_bytes('T=TextDrawCreate(100.0,100.0,"~y~Шефролл"); TextDrawFont(T,1);'.encode('utf-8'))
            baked,=self.command('--bake-pawn',src)
            frame=str(Path(tmp)/'ru.png')
            reqs=[dict(op='fonts'),dict(op='encode',text='ф'),dict(file=str(src),out=frame),
                  dict(file=baked['file'],out=str(Path(tmp)/'final.png'),compare=frame),dict(op='quit')]
            result=self.command('--font-profile','sanltd','--stdio','--strict',body=b''.join(
                (json.dumps(q)+'\n').encode() for q in reqs))
            self.assertTrue(all(row['ok'] for row in result),str(result)[:450])
            self.assertTrue(result[0]['fonts']['sanltd'])
            self.assertEqual(result[1]['pawnLiteral'],r'"\x98;"')
            self.assertTrue(result[3]['comparison']['equal'])
            self.assertEqual(result[3]['fontProfile'],'sanltd')
            if describe(*resolve_fonts(INSTALL,'game'))['stock']:
                res,=self.command('--font-profile','game','--strict',src,code=2)
                self.assertIn('GTA US',res['warnings'][0])

if __name__=='__main__':unittest.main()
