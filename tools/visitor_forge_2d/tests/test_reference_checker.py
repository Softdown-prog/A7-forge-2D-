import hashlib
import pytest
from PIL import Image, ImageDraw
from visitor_forge_2d.reference_checker import analyze, model


def fixture(tmp_path):
    image=Image.new('RGB',(96,64)); pix=image.load()
    for y in range(64):
        for x in range(96):
            # The second half reverses phase without changing the tile colors.
            c=80 if ((x//8+y//8+(x>=48))%2) else 4
            pix[x,y]=(c,c,c)
    pix[3,35]=(40,40,40)
    pix[4,35]=(20,50,70)
    pix[0,32]=(40,40,40)  # boundary: must remain unresolved
    source=tmp_path/'sheet.png';image.save(source)
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    layout={'contract':'A7_STATIC_REFERENCE_LAYOUT_V1','sourceSha256':digest,'size':[96,64],
            'background':'opaque-chroma-review','parts':[{'id':'prop','polygon':[[0,32],[31,32],[31,63],[0,63]]}]}
    policy={'contract':'A7_CHECKER_POLICY_V1','sourceSha256':digest,'period':[8,8],'origin':[0,0],
            'boundaryMargin':1,'calibrationBoxes':[[0,0,32,32]],'validationBoxes':[[64,0,96,32]]}
    return source,layout,policy


def test_phase_inversion_and_neutral_details(tmp_path):
    source,layout,policy=fixture(tmp_path); before=source.read_bytes()
    result=analyze(source,layout,policy,tmp_path/'review.png'); row=result['parts'][0]
    assert result['validationAgreement']==[1,1] and result['phaseAgreement']==[0,0]
    assert row['chromaticPixels']==1 and row['additionalNeutralCandidates']==1
    assert row['regionPixels']==sum(row[k] for k in ('chromaticPixels','additionalNeutralCandidates','checkerCompatiblePixels','unresolvedBoundaryPixels'))
    assert not result['alphaRestored'] and source.read_bytes()==before
    assert result==analyze(source,layout,policy)


def test_noisy_validation_rejected(tmp_path):
    source,layout,policy=fixture(tmp_path)
    with Image.open(source) as im: image=im.copy()
    ImageDraw.Draw(image).rectangle((64,0,95,31),fill=(40,40,40))
    with pytest.raises(ValueError,match='validation failed'): model(image,policy)


def test_reject_overlaps_and_hash_mismatch(tmp_path):
    source,layout,policy=fixture(tmp_path)
    policy['validationBoxes']=policy['calibrationBoxes']
    with pytest.raises(ValueError,match='overlap'): analyze(source,layout,policy)
    source,layout,policy=fixture(tmp_path);policy['sourceSha256']='0'*64
    with pytest.raises(ValueError,match='mismatch'): analyze(source,layout,policy)


def test_calibration_cannot_cover_object(tmp_path):
    source,layout,policy=fixture(tmp_path)
    policy['validationBoxes']=[[0,32,32,64]]
    with pytest.raises(ValueError,match='Overlapping part'): analyze(source,layout,policy)
