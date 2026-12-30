"""Exercise every entry point in omp_textdraw.inc, including conditional aliases."""

from pathlib import Path
import os
import re
import unittest

from engine import pawn
from engine.scene import encoded, transmit
from engine.tdcalls import NATIVES


class OpenMpTests(unittest.TestCase):
    def parse(self, code, **options):
        meta = {}
        scene, errors = pawn.loads(code, meta=meta, **options)
        self.assertEqual(errors, [], code[-200:])
        return scene["layers"], meta

    def test_api_surface(self):
        # Use the SDK as an independent inventory when present.
        if os.getenv("TDLAB_OMP_INCLUDE"):
            inc = Path(os.environ["TDLAB_OMP_INCLUDE"]) / "omp_textdraw.inc"
            names = re.findall(r"^[ \t]*native +(?:\w+:)?(\w+)\(", inc.read_text("utf-8-sig"), re.M)
            self.assertEqual(set(names), set(NATIVES))
        self.assertEqual(len(NATIVES), 106)
        # Each setter is tested through a matching read, not only name recognition.
        covered = set()
        actions = [
            ("LetterSize", "0.5, 1.75", "GetLetterSize", [0.5, 1.75]),
            ("TextSize", "-63.5, 46.0", "GetTextSize", [-63.5, 46]),
            ("Alignment", "TEXT_DRAW_ALIGN_CENTRE", "GetAlignment", 2),
            ("Font", "TEXT_DRAW_FONT_MODEL_PREVIEW", "GetFont", 5),
            ("SetShadow", "4", "GetShadow", 4),
            ("SetOutline", "3", "GetOutline", 3),
            ("UseBox", "true", "IsBox", True),
            ("SetProportional", "false", "IsProportional", False),
            ("SetSelectable", "true", "IsSelectable", True),
            ("SetPos", "121.0, 96.0", "GetPos", [121, 96]),
            ("SetPreviewModel", "420", "GetPreviewModel", 420),
            ("SetPreviewRot", "1.5, 0.0, -90.0, 0.75", "GetPreviewRot", [1.5, 0, -90, 0.75]),
            ("SetString", '"fare %04d", 27', "GetString", ["fare 0027"]),
        ]
        for spelling in ("Color", "Colour"):
            for key in ("", "Box", "Background"):
                actions.append((key + spelling, "0xC0FFEEFF", "Get" + key + spelling, -1056968961))
        for spelling in ("VehCol", "VehicleColours", "VehicleColors"):
            actions.append(("SetPreview" + spelling, "6, 1", "GetPreview" + spelling, [6, 1]))
        for player in (False, True):
            prefix = "PlayerTextDraw" if player else "TextDraw"
            ref = "playerid, T" if player else "T"
            create = (
                'T=CreatePlayerTextDraw(playerid,10.0,20.0,"one");'
                if player
                else 'T=TextDrawCreate(10.0,20.0,"one");'
            )
            for setter, values, getter, expected in actions:
                args = ""
                if isinstance(expected, list):
                    args = "".join(", v" + str(i) for i in range(len(expected)))
                code = f"{create}{prefix}{setter}({ref},{values});{prefix}{getter}({ref}{args});"
                _, info = self.parse(code)
                result = info["queries"][0]
                got = list(result["outputs"].values()) if args else result["result"]
                self.assertEqual(expected, got, code)
                covered.update(info["calls"])
            valid = "IsValidPlayerTextDraw(playerid,T)" if player else "IsValidTextDraw(T)"
            visible = (
                "IsPlayerTextDrawVisible(playerid,T)"
                if player
                else "IsTextDrawVisibleForPlayer(playerid,T)"
            )
            show = (
                "PlayerTextDrawShow(playerid,T)" if player else "TextDrawShowForPlayer(playerid,T)"
            )
            hide = (
                "PlayerTextDrawHide(playerid,T)" if player else "TextDrawHideForPlayer(playerid,T)"
            )
            code = f"{create}{valid};{visible};{show};{visible};{hide};{visible};{prefix}Destroy({ref});{valid};"
            layers, info = self.parse(code, mode="replay")
            self.assertEqual(layers, [])
            self.assertEqual(
                [q["result"] for q in info["queries"]], [True, False, True, False, False]
            )
            covered.update(info["calls"])
        _, info = self.parse("""
            P=CreatePlayerTextDraw(playerid,0,0,"P");
            PlayerTextDrawBackgroundColor(playerid,P,0x11223344);
            PlayerTextDrawGetBackgroundCol(playerid,P);
            G=TextDrawCreate(0,0,"G");
            TextDrawShowForAll(G);
            SelectTextDraw(playerid,0x123456FF);
            TextDrawSetStringForPlayer(G,playerid,"override");
            CancelSelectTextDraw(playerid);
            TextDrawHideForAll(G);
        """)
        self.assertEqual(info["queries"][0]["result"], 0x11223344)
        self.assertIsNone(info["selection"])
        covered.update(info["calls"])
        self.assertEqual(covered, set(NATIVES))

    def test_viewer_and_server_copy(self):
        setup = """
            T=TextDrawCreate(10,12,"everyone");
            TextDrawSetSelectable(T,true);
            TextDrawShowForAll(T);
            TextDrawSetStringForPlayer(T,7,"driver %02d",7);
            TextDrawSetStringForPlayer(T,8,"other");
            TextDrawGetString(T,label,sizeof(label));
            SelectTextDraw(7,0x336699FF);
            P[7]=CreatePlayerTextDraw(7,0,0,"local");
            PlayerTextDrawShow(7,P[7]);
            TextDrawSetPos(T,23,37);
            TextDrawGetPos(T,x,y);
        """
        (t, p), info = self.parse(setup, player_id=7, mode="replay", hover_target="T")
        self.assertEqual(
            (t["text"], t["x"], t["hover"], t["selected"]), ("driver 07", 10, "336699FF", True)
        )
        self.assertTrue(p["visible"])
        self.assertEqual(
            [q["outputs"] for q in info["queries"]], [{"label": "everyone"}, {"x": 23, "y": 37}]
        )
        (other,), _ = self.parse(setup, player_id=8, mode="replay", hover_target="T")
        self.assertEqual((other["text"], other["selected"]), ("other", False))
        (t, p), _ = self.parse(setup + "TextDrawShowForPlayer(7,T);", player_id=7, mode="replay")
        self.assertEqual((t["text"], t["x"]), ("everyone", 23))
        (t, p), _ = self.parse(setup + 'TextDrawSetString(T,"new");', player_id=7, mode="replay")
        self.assertEqual((t["text"], t["x"]), ("new", 10))
        (t, p), _ = self.parse(
            setup + "CancelSelectTextDraw(7);", player_id=7, mode="replay", hover_target="T"
        )
        self.assertFalse(t["selected"])

    def test_outputs_feed_other_calls(self):
        (t, p), meta = self.parse("""
            T=TextDrawCreate(3,5,"test");
            TextDrawSetOutline(T,4);
            new slot[4];
            TextDrawGetString(T,slot,sizeof slot);
            TextDrawGetPos(T,x,y);
            new outline=TextDrawGetOutline(T);
            P=CreatePlayerTextDraw(playerid,x+10.0,y,"%s %d",slot,outline);
            PlayerTextDrawFont(playerid,P,TextDrawGetFont(T));
            PlayerTextDrawColour(playerid,P,TextDrawGetColour(T));
            PlayerTextDrawSetPreviewRot(playerid,P,12,23,34,_);
        """)
        self.assertEqual(
            (p["x"], p["y"], p["text"], p["font"], p["color"], p["zoom"]),
            (13, 5, "tes 4", t["font"], t["color"], 1),
        )
        self.assertEqual(meta["queries"][2]["assigned"], "outline")

    def test_reuse_slots(self):
        layers, _ = self.parse("""
            A=TextDrawCreate(1,2,"A"); B=TextDrawCreate(3,4,"B");
            TextDrawDestroy(A); C=TextDrawCreate(5,6,"C");
        """)
        self.assertEqual([d["name"] for d in layers], ["C", "B"])

    def test_format_and_bake(self):
        source = """
        T=TextDrawCreate(0,0,"100%");
        TextDrawSetStringForPlayer(T,playerid,"Заказ %02d - %s",4,"Такси");
        """
        baked, lines = pawn.bake(source)
        self.assertEqual(len(lines), 2)
        self.assertNotIn("Такси", baked)
        self.assertEqual(pawn.bake(baked), (baked, []))
        (t,), _ = self.parse(source)
        (b,), _ = self.parse(baked)
        self.assertEqual(t["text"], "Заказ 04 - Такси")
        self.assertEqual(encoded(t, "sanltd"), encoded(b, "sanltd"))
        (t,), _ = self.parse('T=TextDrawCreate(0,0,"%s %08x %d %.1f %%", "LS", 0xFFFF, -2, 1.5);')
        self.assertEqual(t["text"], "LS 0000FFFF -2 1.5 %")

    def test_compilable_native_fixture(self):
        src = (Path(__file__).parent / "api.pwn").read_text("utf8")
        layers, meta = self.parse(src, mode="replay")
        self.assertEqual(layers, [])
        signatures = {v for v in NATIVES.values()}
        self.assertEqual({NATIVES[name] for name in meta["calls"]}, signatures)

    def test_implicit_id_and_precision(self):
        (p,), _ = self.parse(
            """
            P[playerid]=CreatePlayerTextDraw(playerid,10,20,"ID %d  %.2f",playerid,1.239);
            PlayerTextDrawSetPreviewRot(7,P[playerid],-12.0,33.0,5.0,.zoom=1.5);
            PlayerTextDrawShow(playerid,P[7]);
        """,
            player_id=7,
            mode="replay",
        )
        self.assertEqual((p["text"], p["visible"], p["zoom"]), ("ID 7  1.23", True, 1.5))

    def test_pre_show_and_rejected_updates(self):
        src = """
        T=TextDrawCreate(1,2,"base");
        TextDrawSetStringForPlayer(T,playerid,"unseen");
        TextDrawShowForAll(T);
        TextDrawSetString(T,"%04d",unknown);
        TextDrawSetString(T,"%*d",90000,1);
        """
        state, notes = pawn.loads(src, mode="replay")
        self.assertEqual(len(notes), 2)
        self.assertEqual(state["layers"][0]["text"], "base")

    def test_profiles(self):
        src = {"layers": [{"align": 0}, {"align": 2, "font": 5, "vehicle": [6, 1]}]}
        for player in (False, True):
            modern = pawn.dumps(src, player)
            classic = pawn.dumps(src, player, api="samp")
            self.assertIn("TEXT_DRAW_FONT_MODEL_PREVIEW", modern)
            self.assertIn("TEXT_DRAW_ALIGN_CENTRE", modern)
            self.assertIn("TextDrawSetPreviewVehicleColours", modern)
            self.assertIn("TextDrawColour", modern)
            self.assertNotIn("TEXT_DRAW_", classic)
            self.assertIn("TextDrawSetPreviewVehCol(", classic)
            self.assertIn("TextDrawColor", classic)
            a, _ = self.parse(modern)
            b, _ = self.parse(classic)
            self.assertEqual(list(map(transmit, a)), list(map(transmit, b)))


if __name__ == "__main__":
    unittest.main()
