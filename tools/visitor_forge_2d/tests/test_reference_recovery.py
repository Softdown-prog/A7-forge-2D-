import json
from pathlib import Path

import pytest

from visitor_forge_2d.reference_landmarks import track

ROOT = Path(__file__).resolve().parents[1] / 'projects/terrania/hydra'


def pilot():
    return [json.loads((ROOT / name).read_text()) for name in (
        'reference.detail.json', 'reference.landmarks.all.json', 'reference.appearance.json')]


def test_full_sheet_recovery_and_gaps():
    detail, annotations, appearance = pilot()
    baseline = track(detail, annotations, appearance)
    recovered = track(detail, annotations, appearance, max_gap=2)
    assert recovered == track(detail, annotations, appearance, max_gap=2)
    assert len(recovered['tracks']) == 55
    assert sum(len(t['observations']) for t in recovered['tracks']) == 352
    count = lambda result, status: sum(o['status'] == status for t in result['tracks'] for o in t['observations'])
    assert count(baseline, 'matched') == 144
    assert count(recovered, 'matched') == 165
    assert count(recovered, 'reacquired') == 17
    for t in recovered['tracks']:
        observations = {o['index']: o for o in t['observations']}
        for o in observations.values():
            if o['status'] == 'reacquired':
                assert 2 <= o['index'] - o['anchorIndex'] <= 3
                assert observations[o['anchorIndex']]['status'] in ('manual', 'matched', 'reacquired')
                assert o['score'] >= .80 and o['margin'] >= .055
            if o['status'] in ('missing', 'ambiguous', 'untracked'):
                assert 'point' not in o
    assert not recovered['rigInferred']


def test_recovery_requires_appearance_and_bounded_gap():
    detail, annotations, appearance = pilot()
    for gap in (-1, 3, True, 1.5):
        with pytest.raises(ValueError, match='max_gap'):
            track(detail, annotations, appearance, max_gap=gap)
    with pytest.raises(ValueError, match='requires appearance'):
        track(detail, annotations, max_gap=1)
