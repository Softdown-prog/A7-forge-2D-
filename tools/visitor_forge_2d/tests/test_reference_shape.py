import json
from pathlib import Path
import pytest
from visitor_forge_2d.reference_shape import analyze, decode, describe, encode, thin


def test_line_and_empty():
    points = {(x,12) for x in range(4,20)}
    sig = encode(points)
    assert decode(sig) == points
    d = describe(sig)
    assert decode(d['boundary24Hex']) == points
    assert decode(d['skeleton24Hex']) == points
    assert d['endpoints'] == [[4,12],[19,12]]
    assert not d['junctionCandidates']
    assert describe(encode(set()))['centroid'] is None


def test_thinning_preserves_subset_and_is_idempotent():
    pixels = {(x,y) for x in range(4,20) for y in range(10,15)}
    skeleton = thin(pixels)
    assert 0 < len(skeleton) < len(pixels)
    assert skeleton <= pixels
    assert thin(skeleton) == skeleton
    assert len(pixels) == 80


def test_report_requires_all_signatures():
    frame = {'action':'idle','index':0,'mask24Hex':encode({(3,4)})}
    report = {'contract':'A7_REFERENCE_SUMMARY_V1','sourceSha256':'a'*64,'frames':[frame]}
    assert analyze(report)['frames'][0]['occupiedCells'] == 1
    assert not analyze(report)['rigInferred']
    with pytest.raises(ValueError,match='Missing signature'):
        analyze({**report,'frames':[{'action':'idle','index':0}]})
    with pytest.raises(ValueError,match='duplicate'):
        analyze({**report,'frames':[frame,frame]})
    with pytest.raises(ValueError):
        decode('g'*144)


def test_hydra_all_frames_are_self_contained():
    path = Path(__file__).resolve().parents[1] / 'projects/terrania/hydra/reference.summary.json'
    report = json.loads(path.read_text())
    result = analyze(report)
    assert len(result['frames']) == 32
    assert all(frame['occupiedCells'] > 0 for frame in result['frames'])
    assert result['frames'][0]['occupiedCells'] == 202
    assert result['frames'][-1]['occupiedCells'] == 129
