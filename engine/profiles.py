"""Read-only selection of paired font assets. No client installation changes."""
from pathlib import Path
from hashlib import sha256
import os
from .localize import STOCK_SHA256
from .scene import SceneError

SAN_TXD='c61d5c746afc7cce85ef19853d252177707efc7e67e49363f372635dc94ccd48'
SAN_DAT='f915a17b3673023c4c69fddb85d24709365bcdecee8615e5d882ac48721fd538'


def _hash(path):
    if not path.is_file():
        raise SceneError(f'Нет файла {path}')
    return sha256(path.read_bytes()).hexdigest()


def describe(font_txd,font_dat):
    txd,dat=Path(font_txd).resolve(),Path(font_dat).resolve()
    txdh,dath=_hash(txd),_hash(dat)
    return dict(txd=str(txd),dat=str(dat),txdSHA256=txdh,datSHA256=dath,
                stock=txdh==STOCK_SHA256,sanltd=txdh==SAN_TXD and dath==SAN_DAT,
                unpaired=(txdh==SAN_TXD)!=(dath==SAN_DAT))


def resolve_fonts(game,profile='auto',txd=None,dat=None):
    original=Path(game)/'models/fonts.txd'
    metrics=Path(game)/'data/fonts.dat'
    external=Path(os.environ.get('TDLAB_SANLTD') or Path(__file__).resolve().parents[2]/'SanLtd')
    if txd or dat:
        if profile=='game':
            raise SceneError('--font-profile game несовместим с внешним TXD/DAT')
        # A separate TXD may have its metrics next to it or in a mirrored game directory.
        if txd and not dat:
            same=Path(txd).with_suffix('.dat')
            paired=Path(txd).parent.parent/'data/fonts.dat'
            if same.is_file():dat=same
            elif Path(txd).parent.name.lower()=='models' and paired.is_file():dat=paired
        return Path(txd or original).resolve(),Path(dat or metrics).resolve()
    if profile=='game':
        return original,metrics
    installed=_hash(original)
    if installed==SAN_TXD and _hash(metrics)==SAN_DAT:return original,metrics
    if profile=='sanltd' or (installed==STOCK_SHA256 and (external/'models/fonts.txd').is_file()):
        txd,dat=external/'models/fonts.txd',external/'data/fonts.dat'
        if not txd.is_file() or not dat.is_file():
            raise SceneError('Нужны models/fonts.txd и data/fonts.dat русификатора. Задайте TDLAB_SANLTD или --font-txd и --font-dat.')
        return txd.resolve(),dat.resolve()
    return original,metrics
