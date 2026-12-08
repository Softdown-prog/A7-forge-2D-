import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'diagnostics'))
from compare_south_layers import scope_violations


def row(kind, action, changed=1):
    return {'id':kind,'action':action,'index':0,'changedRgbaPixels':changed}


def test_local_fx_scope():
    assert scope_violations([row('mire-hydra','attack'), row('dune-rat','attack'),
                             row('sand-goblin','attack'), row('desert-orc','attack'),
                             row('sand-beetle','idle',0)]) == []
    assert scope_violations([row('mire-hydra','walk'),row('sand-beetle','attack')]) == [
        {'id':'mire-hydra','action':'walk','index':0},
        {'id':'sand-beetle','action':'attack','index':0}]
