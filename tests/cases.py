"""Deterministic, portable input scenes for the TextDraw renderer comparison.

Each call yields fresh editable dictionaries. The first 18 cases preserve the
original comparison inputs, including the deliberate lookup failures in names.
"""
import random


# Explicit seeds keep every resolution reproducible when adding new cases.
_SCREENS = (
    (44, 640, 448), (45, 800, 600), (46, 1024, 768), (47, 1280, 720),
    (48, 1366, 768), (49, 1920, 1080), (50, 2560, 1440), (51, 1728, 930),
    (52, 1279, 719), (53, 3440, 1440), (54, 3840, 2160), (55, 720, 1280),
    (56, 640, 480), (57, 960, 540), (58, 1280, 800), (59, 1280, 1024),
    (60, 1440, 900), (61, 1536, 864), (62, 1600, 900), (63, 1680, 1050),
    (64, 1920, 1200), (65, 2560, 1080), (66, 2560, 1600), (67, 1080, 1920),
)


def _baseline():
    yield 'alignment', dict(layers=[
        dict(x=250, y=35+70*i, align=i%3+1, text='~y~Center~n~~s~Left    Right',
             size=[330, 190], letter=[.47, 1.81], box=True, outline=i%3,
             prop=i%2 == 0, selectable=True)
        for i in range(6)
    ])
    names = (
        'LD_SPAC:white', 'ld_spac:white', 'Ld_SPAC:White', 'LD_SPAC:WHITE',
        'hud:fist', 'HUD:fist', 'LD_BEAT:circle', 'LD_BEAT:chit',
        'LD_CARD:cdback', 'samaps:map', 'invalid', 'LD_BEAT:nope', 'nope:notfound',
        'fonts:font1', 'pcbtns:left', 'LD_PLAN:blkdot', 'LD_SPAC:tvcorn',
        'LD_RACE:race19', 'hud:radardisc', 'LD_SHTr:bstar', 'HUD:radar_girlfriend',
        'loadsc1:loadsc1', 'samaps:gtasamapbit1', 'ld_grav:grav', 'LD_POKE:cdback',
    )
    yield 'names', dict(layers=[
        dict(text=name, font=4, x=10+i%6*105, y=12+i//6*90, size=[74.25, 74.75])
        for i, name in enumerate(names)
    ])
    markup = (
        '~r~Red ~g~Green ~y~Gold ~b~Blue ~p~Pink ~l~Black ~w~White',
        '~h~Hot ~h~~h~White ~s~reset ~x~x ~z~z',
        '~u~ ~d~ ~<~ ~>~ + ~U~ ~D~ ~h~ end',
        'Line one~n~Line two~n~Three',
        'Key ~k~~PED_SPRINT~ ~k~~VEHICLE_ENTER_EXIT~',
        '~w~Tilde ~r', '_Hello _there ~y~two_underscores', '*hidden',
        'Привет, мир 0123456789 Ёж', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ xyz', '~r~~g~~p~AB~n~CD',
    )
    yield 'markup', dict(layers=[
        dict(x=12, y=14+i*38, text=t, letter=[.5, 2], outline=1, font=1+i%3)
        for i, t in enumerate(markup)
    ])
    yield 'alpha', dict(layers=[
        dict(x=12+i*59, y=10+j*120, text=t, font=(4, 4, 1)[j], size=[55, 103],
             letter=[.65, 7], shadow=0, color=f'F4A55C{a:02x}', background='4090FFFE')
        for j, t in enumerate(('LD_SPAC:white', 'hud:fist', 'ABC'))
        for i, a in enumerate((0, 1, 2, 3, 4, 64, 126, 180, 254, 255))
    ])
    extremes = (
        (0, 2, 290, 50), (.7, 0, 320, -40), (-.2, -2, -50, 37),
        (.2, -.4, 0, 0), (.2, 2, -300, -200), (.4, 2, 0, 99),
        (-.4, 0, -1, -50), (0, 0, -1, -1), (-.4, 1, 290, -150),
    )
    yield 'zeros', dict(layers=[
        dict(text='IIII Mac 12', font=i%4, x=250, y=30+40*i, letter=[a, b],
             box=True, size=[c, d], outline=i%3, align=i%3+1)
        for i, (a, b, c, d) in enumerate(extremes)
    ])
    yield 'preview', dict(layers=[
        dict(text='_', font=5, model=m, x=50+180*i, y=88, size=[160, 192],
             rotation=[-12, 0, -34], vehicle=[6, 0], background='215170AD')
        for i, m in enumerate((411, 7, 1274))
    ])


def _mixed_scene(seed, width, height):
    rng = random.Random(seed)
    labels = ('ABCDEF', 'WMiiii ~y~2026', '~r~a~h~b ~g~c~n~~w~123', '_', 'Text draw',
              '1.25 -0.5', 'Go ~u~ ~d~', '~r~FOX ~b~gta ~s~3D', 'a_test~n~B', 'AZ abc: [#]')
    sprites = ('LD_SPAC:white', 'LD_BEAT:left', 'LD_BEAT:chit',
               'hud:fist', 'LD_PLAN:blkdot', 'LD_CHAT:thumbup')

    def color():
        return f'{rng.randrange(2**32):08x}'

    layers = []
    for i in range(28):
        font = (i//2)%5
        # Consume the label draw even for sprites to preserve the original sequence.
        text = rng.choice(labels)
        if font == 4:
            text = rng.choice(sprites)
        sign_x = rng.choice((1, -1, 1))
        sign_y = rng.choice((1, -1, 1))
        letter = [rng.uniform(.15, .83)*sign_x, rng.uniform(.45, 3.8)*sign_y]
        x = 50+i%4*140+rng.uniform(-36, 46)
        y = 30+58*(i//4)+rng.uniform(-20, 17)
        if font == 4 or i%3 == 1:
            size = [rng.uniform(-100, 150), rng.uniform(-80, 230)]
        else:
            size = [rng.uniform(14, 609), rng.uniform(-50, 61)]
        layers.append(dict(
            font=font, align=i%3+1, x=x, y=y, size=size, letter=letter,
            box=rng.choice((True, False)), outline=rng.choice((0, 1, 0, 2, 3)),
            shadow=rng.randrange(4), text=text, prop=i%2 == 0, selected=i%8 == 0,
            color=color(), background=color(), boxColor=color(), hover=color(),
        ))
    return dict(width=width, height=height, layers=layers, clear='172435FF')


def _typography():
    yield 'glyph_widths', dict(layers=[
        dict(text='WMWM iiiill 00:11:88  [] | {}  @#%', x=32.25, y=14+51*i,
             font=i//2, prop=bool(i%2), letter=[.54, 2.5], shadow=0, box=True,
             size=[608, 40], boxColor='31607860')
        for i in range(8)
    ])
    yield 'punctuation', dict(layers=[
        dict(text=t, x=28, y=18+100*font+40*i, font=font, letter=[.46, 2.15],
             outline=i, prop=not i)
        for font in range(4)
        for i, t in enumerate(("! \" # $ % & ' ( ) * + , - . /", r'0:9 ; < = > ? @ [ \ ] ^ _ ` { | }'))
    ])
    yield 'spacing', dict(layers=[
        dict(text=t, x=320, y=16+40*i, align=2, letter=[.55, 2], box=True,
             size=[44, 384], selectable=True)
        for i, t in enumerate(('', ' ', '     ', '_', '_____', 'A  B    C', '  A B C  ',
                               '_A_B_C_', 'A~n~~n~B', '   ~y~   '))
    ])
    yield 'newlines', dict(layers=[
        dict(text='North'+sep+'East'+sep+'South', font=i, x=70+i*145, y=110,
             size=[610, 148], letter=[.48, 2.1], box=i%2 == 0, outline=1)
        for i, sep in enumerate(('\r\n', '\n', '\r', '~n~'))
    ])
    yield 'cp1251', dict(encoding='cp1251', layers=[
        dict(text=t, x=20, y=12+104*font+42*i, font=font, letter=[.4, 2.1],
             shadow=0, outline=i, prop=not i)
        for font in range(4)
        for i, t in enumerate(('АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ',
                               'Съешь ещё этих мягких французских булок, да выпей чаю.'))
    ])
    yield 'long_lines', dict(encoding='cp1251', width=1920, height=1080, layers=[
        dict(text=t, x=28.125, y=32.75+200*i, letter=[.36, 1.65], font=1+i,
             size=[488.5, 168], box=True, boxColor='07111BC8', outline=1)
        for i, t in enumerate((
            'The quick brown fox jumps over the lazy dog. '*4+'~y~Finish ~w~12:34',
            'На следующем перекрёстке поверните направо. '*4+'~g~Осталось 2 км.',
        ))
    ])
    yield 'tag_state', dict(layers=[
        dict(text=t, x=26, y=18+53*i, font=i%4, color='926AA4CB',
             background='102030A8', letter=[.5, 2.1], outline=i%3)
        for i, t in enumerate((
            '~r~RED ~h~LIGHT ~h~LIGHTER ~s~DEFAULT', 'Plain text after reset',
            '~g~ONE~n~TWO ~b~THREE', 'Plain text after blue',
            '~y~~p~~b~A~w~B~l~C~s~D', '~u~ Up ~d~ Down ~<~ Left ~>~ Right',
            '~r~Красный ~g~Зелёный ~s~Обычный', '12345 ~h~67890',
        ))
    ])
    yield 'key_bindings', dict(layers=[
        dict(x=42, y=25+62*i, text=f'{label}  ~y~~k~~{action}~ ~s~OK',
             font=i%4, letter=[.54, 2.2], outline=1)
        for i, (label, action) in enumerate((
            ('Fire', 'PED_FIREWEAPON'), ('Jump', 'PED_JUMPING'), ('Run', 'PED_SPRINT'),
            ('Enter', 'VEHICLE_ENTER_EXIT'), ('Horn', 'VEHICLE_HORN'),
            ('Handbrake', 'VEHICLE_HANDBRAKE'),
        ))
    ])


def _geometry():
    yield 'align_modes', dict(layers=[
        dict(text='123.45~n~A B', align=align, font=row+1, x=320, y=14+51*(4*row+align),
             box=bool(row), size=[(510, 510, 52, 130)[align], 210],
             selectable=True, letter=[.5, 1.7], shadow=0)
        for row in range(2) for align in range(4)
    ])
    yield 'wrap_widths', dict(width=1366, height=768, layers=[
        dict(text='Wide  Words  I  99  Last', x=(50, 320, 590)[i], y=28+90*j,
             align=i+1, size=([50+w, 74], [74, w], [590-w, 74])[i],
             letter=[.53, 1.7], box=True, prop=True, selectable=True)
        for j, w in enumerate((102, 144.49, 144.5, 144.51, 191.75)) for i in range(3)
    ])
    yield 'signed_letters', dict(layers=[
        dict(text='ABC 128', x=135+185*col, y=64+112*font, font=font,
             letter=[sx, sy], outline=1, shadow=0, box=font%2 == 0, size=[580, 40])
        for font in range(4) for col, (sx, sy) in enumerate(((-.48, 2), (.48, -2), (-.48, -2)))
    ])
    yield 'signed_boxes', dict(layers=[
        dict(text='BOX', x=320, y=22+38*i, box=True, align=i%3+1, size=[w, h],
             letter=[.42, 1.6], selectable=True, boxColor='446CD0B0', shadow=0)
        for i, (w, h) in enumerate(((0, 0), (32, 0), (0, -20), (-36, 42), (-32, -122),
                                    (320, 0), (320.01, 44), (0, 180), (319.99, -32), (596, -1)))
    ])
    yield 'clipped_edges', dict(width=1280, height=1024, layers=[
        dict(text='Edge 99', x=x, y=y, align=a, font=i%4, letter=[.65, 3],
             box=True, size=[(600, 42, 40)[a-1], 160], outline=2)
        for i, (x, y, a) in enumerate(((-18.5, -9.25, 1), (320, -7, 2), (652, 0, 3),
                                       (-30, 200, 1), (644.5, 214, 3), (0, 432, 1),
                                       (320, 439.25, 2), (635, 434.5, 3)))
    ])
    # Keep identical TextDraw coordinates across integer, odd and high-DPI scales.
    for width, height in ((640, 448), (1279, 719), (2560, 1440)):
        yield f'fractional_{width}_{height}', dict(width=width, height=height, layers=[
            dict(text='W i 1.25', x=40+col*188+t, y=23+row*57+t,
                 font=(0, 1, 3)[col], letter=[.4375, 2.0625], size=[186+col*188+t, 46.5],
                 box=True, shadow=0, outline=col, selectable=True)
            for row, t in enumerate((0, .125, .25, .4999, .5, .5001, .875))
            for col in range(3)
        ])


def _compositing():
    yield 'shadow_outline', dict(layers=[
        dict(text=f'{shadow} / {outline} Aa', x=28+150*outline, y=25+100*shadow,
             font=1, letter=[.58, 3], shadow=shadow, outline=outline,
             color='FFDA89DF', background='88264BCC')
        for shadow in range(4) for outline in range(4)
    ])
    yield 'box_alpha', dict(clear='704125FF', layers=[
        dict(text='~y~Gold ~w~White', x=28, y=14+40*i, color=f'88CCFF{255-a:02X}',
             size=[540, 40], box=True, boxColor=f'1246C4{a:02X}',
             background=f'FF0080{a:02X}', outline=i%3, shadow=i%4)
        for i, a in enumerate((0, 1, 2, 63, 127, 128, 191, 253, 254, 255))
    ])
    yield 'selection', dict(layers=[
        dict(text=('Pick ~y~42', 'hud:fist')[font == 4], font=font,
             x=28+150*mode, y=18+79*font, size=[(130+150*mode if font < 4 else 55), 54],
             color='67B0DAD4', box=True, boxColor='01375CA0', outline=1,
             selectable=bool(mode & 1), selected=bool(mode & 2), hover='FF6437B8')
        for font in range(5) for mode in range(4)
    ])
    yield 'hover_alpha', dict(layers=[
        dict(text=t, font=font, x=38+col*196, y=16+68*row, size=[60, 54],
             letter=[.6, 2.7], color='82D8C8FE', shadow=0,
             selectable=True, selected=True, hover=f'FF6C4E{a:02X}')
        for row, a in enumerate((0, 1, 64, 127, 254, 255))
        for col, (font, t) in enumerate(((1, 'ABC'), (4, 'LD_SPAC:white'), (4, 'hud:fist')))
    ])
    for reverse in (False, True):
        stack = [
            dict(text='LD_SPAC:white', font=4, x=65.5, y=90.5, size=[430, 210], color='0370C7CA'),
            dict(text='LAYER ~y~02', font=2, x=110, y=156, size=[590, 86], letter=[1.35, 7],
                 box=True, boxColor='580E6290', color='FEFEFE9C', outline=2),
            dict(text='LD_BEAT:chit', font=4, x=270, y=72, size=[225, 225], color='F75E68BC'),
            dict(text='~w~Top', font=3, x=320, y=200, letter=[1.3, 6], align=2,
                 color='FFCC448A', shadow=3, background='040609A6'),
        ]
        yield 'overlap_reverse' if reverse else 'overlap', dict(layers=stack[::-1] if reverse else stack)
    yield 'visibility', dict(layers=[
        dict(text='Visible A', x=28, y=50, font=0),
        dict(text='Hidden', visible=False, x=28, y=50, box=True, boxColor='FF0000FF'),
        dict(text='hud:fist', x=124, y=94, font=4, size=[84, 84]),
        dict(text='LD_SPAC:white', visible=False, x=0, y=0, font=4, size=[640, 448]),
        dict(text='Visible B', x=28, y=220, font=3, selectable=True, selected=True),
    ])
    yield 'sprite_sizes', dict(width=1600, height=900, layers=[
        dict(text=t, font=4, x=88+i*150, y=50+j*80, size=[w, h],
             color='7CDEF2D4', box=bool(i%2), selectable=True)
        for j, t in enumerate(('LD_SPAC:white', 'LD_BEAT:circle', 'hud:fist',
                               'LD_SPAC:tvcorn', 'LD_CARD:cdback'))
        for i, (w, h) in enumerate(((64.75, 38.25), (-59, 48), (48, -32), (-64, -48)))
    ])
    yield 'sprite_degenerate', dict(layers=[
        dict(text=t, font=4, x=24+i*108, y=16+j*132, size=[w, h], selectable=True)
        for j, t in enumerate(('LD_SPAC:white', 'LD_BEAT:chit', 'hud:radardisc'))
        for i, (w, h) in enumerate(((0, 0), (0, 80), (80, 0), (.5, .5), (1, 1), (76, 80)))
    ])
    yield 'preview_vehicles', dict(width=1920, height=1080, layers=[
        dict(text='_', font=5, model=411, x=15.5+i*204, y=98.25, size=[188.5, 201.25],
             rotation=[-15, 0, angle], zoom=zoom, vehicle=[c1, c2], background='314982C8')
        for i, (angle, zoom, c1, c2) in enumerate(((0, 1, 1, 1), (90, 1.2, 3, 6), (-45, .9, 6, 0)))
    ])
    yield 'preview_mixed', dict(layers=[
        dict(text='LD_SPAC:white', font=4, x=70, y=60, size=[500, 300], color='53788CB0'),
        dict(text='_', font=5, model=7, x=94, y=85, size=[210, 218],
             rotation=[0, 0, 25], background='101D2760'),
        dict(text='_', font=5, model=1274, x=305, y=85, size=[210, 218],
             rotation=[-12, 0, -34], selectable=True, selected=True,
             hover='F8C971FF', background='101D2760'),
        dict(text='~y~Select ~w~reward', x=320, y=310, align=2, font=2, outline=1),
    ])


def cases():
    """Yield (ASCII slug, scene) pairs in stable replay order."""
    yield from _baseline()
    for seed, width, height in _SCREENS:
        yield f'{width}_{height}', _mixed_scene(seed, width, height)
    yield from _typography()
    yield from _geometry()
    yield from _compositing()
