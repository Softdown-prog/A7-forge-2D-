import pytest
from PIL import Image
from visitor_forge_2d.volume_color_depth import rgb565, indexed256


def test_rgb565_levels_and_alpha():
    image = Image.new("RGBA",(256,1))
    image.putdata([(i,i,i,i) for i in range(256)])
    converted = rgb565(image)
    assert converted.mode == "RGBA"
    assert converted.getchannel("A").tobytes() == image.getchannel("A").tobytes()
    assert [len(set(converted.getchannel(c).getdata())) for c in "RGB"] == [32,64,32]
    assert rgb565(converted).tobytes() == converted.tobytes()
    assert max(abs(a-b) for p,q in zip(image.getdata(),converted.getdata()) for a,b in zip(p,q)) <= 4
    with pytest.raises(ValueError):
        indexed256(image)


def test_indexed_png_roundtrip(tmp_path):
    image = Image.new("RGBA",(256,2))
    image.putdata([(i,(i*17)%256,(i*31)%256,255) for i in range(256)]*2)
    image.putpixel((0,0),(0,0,0,0))
    path=tmp_path/"palette.png"
    indexed256(image).save(path)
    with Image.open(path) as result:
        assert result.mode == "P"
        assert result.info["transparency"] == 255
        assert result.convert("RGBA").getchannel("A").tobytes() == image.getchannel("A").tobytes()
        assert len(set(result.getdata())) <= 256
