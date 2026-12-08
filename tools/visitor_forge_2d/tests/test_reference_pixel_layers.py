import base64
import hashlib
import zlib

from PIL import Image
import pytest
from visitor_forge_2d.reference_pixel_layers import extract_layers, verify_layers, packed


def unpack(record):
    data = zlib.decompress(base64.b64decode(record["data"]))
    assert len(data) == record["length"]
    assert hashlib.sha256(data).hexdigest() == record["sha256"]
    return data


def test_exact_alpha_holes_and_dark_cues():
    image = Image.new("RGBA",(7,7))
    for y in range(1,6):
        for x in range(1,6):
            if (x,y) != (3,3):
                image.putpixel((x,y),(30,30,30,255) if x==1 or (x,y)==(2,1) else (200,200,200,255))
    image.putpixel((0,0),(100,90,80,1))
    layers = extract_layers(image)
    assert unpack(layers["rgba"]) == image.tobytes()
    assert unpack(layers["alphaMask"]) == image.getchannel("A").tobytes()
    assert layers["shape"]["pixelCount"] == 24
    assert layers["supportShape"]["pixelCount"] == 25
    assert layers["shape"]["holes"] == [{"pixels":1,"bounds":[3,3,4,4]}]
    assert layers["shape"]["perimeterGridUnits"] == 24
    assert layers["tonal"]["darkPixels"] == 6
    assert not layers["tonal"]["physicalShadowIdentified"]
    assert not layers["semanticPixelMasksIdentified"]
    assert not layers["rendered"]


def test_thin_and_disconnected_regions_are_not_removed():
    image = Image.new("RGBA",(8,8))
    image.putpixel((0,0),(20,20,20,255))
    image.putpixel((6,6),(20,20,20,255))
    result = extract_layers(image)
    assert len(result["shape"]["components"]) == 2
    assert result["shape"]["pixelCount"] == 2
    assert result["tonal"]["darkPixels"] == 0
    assert sum(unpack(result["silhouetteMask"])) == 510


def test_requires_rgba():
    with pytest.raises(ValueError):
        extract_layers(Image.new("RGB",(8,8)))


def test_roundtrip_and_corruption():
    import copy
    image = Image.new("RGBA",(7,7),(20,40,60,255))
    image.putpixel((3,3),(0,0,0,0))
    original = extract_layers(image)
    assert verify_layers(original)["verified"]
    altered = copy.deepcopy(original)
    altered["alphaMask"] = packed(bytes(49))
    with pytest.raises(ValueError,match="Derived mask mismatch"):
        verify_layers(altered)
    altered = copy.deepcopy(original)
    altered["shape"]["holes"] = []
    with pytest.raises(ValueError,match="Derived metadata mismatch"):
        verify_layers(altered)
    altered = copy.deepcopy(original)
    altered["rgba"]["sha256"] = "0"*64
    with pytest.raises(ValueError,match="integrity"):
        verify_layers(altered)
    altered = copy.deepcopy(original)
    altered["tonal"]["physicalShadowIdentified"] = True
    with pytest.raises(ValueError,match="Derived tonal metadata mismatch"):
        verify_layers(altered)
