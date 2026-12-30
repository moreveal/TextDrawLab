import unittest

from engine.pawn import dumps, loads
from engine.scene import SceneError, normalized, transmit


class PawnTests(unittest.TestCase):
    def test_creation_defaults_from_openmp(self):
        scene, warnings = loads('new Text:A = TextDrawCreate(12.0, -30.5, "ok");')
        self.assertEqual(warnings, [])
        d, = scene["layers"]
        self.assertEqual((d["name"], d["x"], d["y"]), ("A", 12, -30.5))
        self.assertEqual((d["letter"], d["size"]), ([.48, 1.12], [1280, 1280]))
        self.assertEqual((d["color"], d["boxColor"], d["background"]),
                         ("E1E1E1FF", "80808080", "000000FF"))
        self.assertEqual((d["font"], d["align"], d["shadow"], d["model"]), (1, 0, 2, 0))

    def test_mixed_handles_literals_and_comments(self):
        scene, warnings = loads(r'''
            #define INK (0x003366AA)
            // TD = TextDrawCreate(0,0,"comment");
            new Text:HUD[3], PlayerText:Slot[MAX_PLAYERS][2];
            HUD [ 2 ] =
                TextDrawCreate(0.0, 40.1, "hi, ); // /* \"A\" \\"); /* discard */
            TextDrawColor(HUD[2], INK); TextDrawBoxColor(HUD[2], -16776961);
            TextDrawBackgroundColor(HUD[2], -1);
            TextDrawLetterSize(HUD[2], -.25, + 2.75);
            TextDrawTextSize(HUD[2], -64.0, 3.1e1);
            TextDrawAlignment(HUD[2], TEXT_DRAW_ALIGN_CENTRE);
            TextDrawUseBox(HUD[2], true); TextDrawSetProportional(HUD[2], false);
            Slot[playerid][0] = CreatePlayerTextDraw(playerid, 100, -23.5, " ");
            PlayerTextDrawSetString(playerid, Slot [playerid] [ 0 ], "Тест ~r~\nстроки");
            PlayerTextDrawSetPos(playerid, Slot[playerid][0], 5.5, 6);
            PlayerTextDrawFont(playerid, Slot[playerid][0], TEXT_DRAW_FONT_MODEL_PREVIEW);
            PlayerTextDrawSetPreviewModel(playerid, Slot[playerid][0], 411);
            PlayerTextDrawSetPreviewRot(playerid, Slot[playerid][0], -2.0, 4.0, 87.0);
            PlayerTextDrawSetPreviewVehicleColours(playerid, Slot[playerid][0], -1, 34);
            PlayerTextDrawSetSelectable(playerid, Slot[playerid][0], 1);
            PlayerTextDrawHide(playerid, Slot[playerid][0]);
        ''')
        self.assertEqual(warnings, [])
        a, b = scene["layers"]
        self.assertEqual((a["name"], a["text"]), ("HUD[2]", 'hi, ); // /* "A" \\'))
        self.assertEqual((a["color"], a["boxColor"], a["background"]),
                         ("003366AA", "FF0000FF", "FFFFFFFF"))
        self.assertEqual((a["letter"], a["size"]), ([-.25, 2.75], [-64, 31]))
        self.assertEqual((a["align"], a["box"], a["prop"]), (2, True, False))
        self.assertEqual((b["x"], b["y"], b["text"]), (5.5, 6, "Тест ~r~\nстроки"))
        self.assertEqual((b["font"], b["model"], b["vehicle"]), (5, 411, [-1, 34]))
        self.assertEqual((b["rotation"], b["zoom"]), ([-2, 4, 87], 1))
        self.assertTrue(b["selectable"])
        self.assertFalse(b["visible"])

    def test_unsupported_calls_never_execute_or_overwrite(self):
        scene, warnings = loads('''A = TextDrawCreate(0, 1, "safe");
TextDrawSetPos(A, GetX(a, b), 42.0);
TextDrawSetShadow(A, 256);
TextDrawFont(B, 3);
TextDrawSomething(A, 1);
TextDrawSetString(A, "oops %d", missingValue);
TextDrawSetOutline(A, 4);''')
        self.assertEqual(len(warnings), 5)
        for number, warning in enumerate(warnings, 2):
            self.assertIn(f"Строка {number} ", warning)
        d, = scene["layers"]
        self.assertEqual((d["x"], d["y"], d["shadow"], d["outline"], d["text"]),
                         (0, 1, 2, 4, "safe"))
        with self.assertRaises(SceneError):
            loads('print("A = TextDrawCreate(5, 6, data)");')
        with self.assertRaises(SceneError):
            loads('A = TextDrawCreate(x, 6, "X");')

    def test_pawn_operator_precedence_cells_and_defines(self):
        scene, warnings = loads('''
            #define WIDTH 640.0
            #define HALF (WIDTH / 2)
            #define SHIFT 2 + 3
            #define ID (1 + 1)
            #define TITLE ("A" ... "B")
            HUD[ID] = TextDrawCreate((HALF - 20) / 2 + 0.5, 2 * SHIFT, TITLE);
            TextDrawLetterSize(HUD[2], -5 / 2, -(5.0 / 2));
            TextDrawTextSize(HUD[(3 - 1)], 16777216.0 + 1.0 - 16777216.0, (0.1 + 0.2) * 10);
            TextDrawColor(HUD[2], 0x7FFFFFFF + 1);
            TextDrawBoxColor(HUD[2], 0xFFFFFFFF + 2);
            TextDrawSetPreviewRot(HUD[2], 10.0 - 2 * 3, 10 / 2 / 2, 1 / 3.0, Float:0x3F800000);
            #undef ID
            #define ID 3
            HUD[ID] = TextDrawCreate(16777217 + 0.0 - 16777216.0, +(-5) * -2, "B");
        ''')
        self.assertEqual(warnings, [])
        a, b = scene["layers"]
        self.assertEqual((a["name"], a["text"], a["x"], a["y"]), ("HUD[2]", "AB", 150.5, 7))
        self.assertEqual(a["letter"], [-3, -2.5])
        self.assertEqual(a["size"], [0, 3])
        self.assertEqual((a["color"], a["boxColor"]), ("80000000", "00000001"))
        self.assertEqual(a["rotation"], [4, 2, 0.3333333432674408])
        self.assertEqual(a["zoom"], 1.0)
        self.assertEqual((b["name"], b["x"], b["y"]), ("HUD[3]", 0, 10))

    def test_reject_unsafe_unbounded_or_dynamic_expressions(self):
        for expression in ("GetX(1)", "X", "5 / 0", "1.0 / -0.0", "1e90", "0x100000000",
                           "1 +", "2 * * 3", "3 4", "1++1", "3 % 2", "A", "B",
                           "(" * 36 + "2" + ")" * 36, "1+" * 150 + "1"):
            with self.subTest(expression=expression):
                scene, warnings = loads('''#define A B
#define B A
TD = TextDrawCreate(5.0, 2.0, "safe");
TextDrawSetPos(TD, ''' + expression + ''', 40.0);
TextDrawFont(TD, 3);''')
                self.assertEqual(len(warnings), 1)
                self.assertIn("Строка 4", warnings[0])
                d, = scene["layers"]
                self.assertEqual((d["x"], d["y"], d["font"]), (5, 2, 3))

    def test_warn_about_control_flow_and_dynamic_indices(self):
        scene, warnings = loads('''A[0] = TextDrawCreate(0, 1, "A");
if (ready) { TextDrawFont(A[0], 3); }
for (new i = 0; i < 10; ++i) TextDrawSetShadow(A[i], 4);
TextDrawSetOutline(A[0], 1);''')
        self.assertEqual(len(warnings), 2)
        self.assertIn("внутри if", warnings[0])
        self.assertIn("«i»", warnings[1])
        self.assertEqual(scene["layers"][0]["outline"], 1)

    def test_pool_order_scope_and_independent_limits(self):
        players = ''.join(f'T[{i}]=CreatePlayerTextDraw(playerid,0,1,"p{i}");\n' for i in range(256))
        globals_ = ''.join(f'T[{i}]=TextDrawCreate(0,1,"g{i}");\n' for i in range(2048))
        scene, warnings = loads(players + globals_ + 'PlayerTextDrawFont(playerid, T[0], 4);')
        self.assertEqual(warnings, [])
        layers = scene["layers"]
        self.assertEqual(len(layers), 2304)
        self.assertEqual([(layers[i]["scope"], layers[i]["text"]) for i in (0, 2047, 2048, 2303)],
                         [("global", "g0"), ("global", "g2047"), ("player", "p0"), ("player", "p255")])
        self.assertEqual((layers[0]["font"], layers[2048]["font"]), (1, 4))
        with self.assertRaisesRegex(SceneError, "256"):
            loads(players + 'T[256]=CreatePlayerTextDraw(playerid,0,1,"extra");')
        with self.assertRaisesRegex(SceneError, "2048"):
            loads(globals_ + 'T[2048]=TextDrawCreate(0,1,"extra");')

    def test_roundtrip_client_data_and_lifecycle(self):
        scene = normalized(dict(layers=[
            dict(x=-1e-6, letter=[.37, -2.875], size=[-1.0, 0], align=0,
                 text='№1, // "100%"\\~n~\tA', color="00000000", box=True,
                 boxColor="01020304", background="FFFF0000", prop=False, outline=3, shadow=2),
            dict(font=4, text="LD_SPAC:white", visible=False, size=[-.22, .1]),
            dict(font=5, model=451, rotation=[-10, 0, 270], zoom=1.35,
                 vehicle=[-1, 65535], selectable=True),
        ]))
        for player in (False, True):
            with self.subTest(player=player):
                src = dumps(scene, player=player)
                self.assertIn("CreatePlayerTextDraw(playerid," if player else "TextDrawCreate(", src)
                self.assertIn("PlayerTextDrawShow(playerid," if player else "TextDrawShowForPlayer(", src)
                self.assertIn("PlayerTextDrawDestroy(" if player else "TextDrawDestroy(", src)
                self.assertIn("-0.000001", src)
                result, warnings = loads(src)
                self.assertEqual(warnings, [])
                self.assertEqual(len(result["layers"]), 3)
                for before, after in zip(scene["layers"], result["layers"]):
                    self.assertEqual(after["scope"], "player" if player else "global")
                    self.assertEqual(transmit(before), transmit(after))
                    self.assertEqual(before["text"], after["text"])
                    self.assertEqual(before["visible"], after["visible"])

    def test_export_limits_and_line_breaks(self):
        result, warnings = loads(dumps({"layers": [{"text": "Я" * 796 + "\r\n"}]}))
        self.assertEqual(warnings, [])
        self.assertEqual(result["layers"][0]["text"], "Я" * 796 + "~n~")
        for obj in ({"layers": []}, {"layers": [{"text": "z" * 800}]},
                    {"layers": [{"text": "Я" * 400}], "encoding": "utf-8"},
                    {"layers": [{"text": "Я"}], "encoding": "cp1252"}):
            with self.assertRaises(SceneError):
                dumps(obj)
        with self.assertRaises(SceneError):
            dumps({"layers": [{}] * 257}, player=True)
        with self.assertRaises(SceneError):
            dumps({"layers": [{}] * 2049})


if __name__ == "__main__":
    unittest.main()
