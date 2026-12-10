import unittest
from io import BytesIO
from PIL import Image
from archive_review import metrics, compare, load_entries, HERE, FLAGS

def png(opaque=False):
    im=Image.new("RGBA",(32,32),(0,0,0,255 if opaque else 0))
    if not opaque:
        im.paste((90,120,45,255),(4,8,28,24))
    b=BytesIO()
    im.save(b,format="PNG")
    return b.getvalue()

class ArchiveReviewTests(unittest.TestCase):
    def test_catalog(self):
        rows=load_entries(HERE)
        self.assertEqual(len(rows),535)
        self.assertEqual(len({r["gitBlobSha1"] for r in rows}),521)
        self.assertEqual(len(load_entries(HERE,["nature/rocks"])),20)
        with self.assertRaises(ValueError):
            load_entries(HERE,["unknown"])

    def test_measurement(self):
        m=metrics(png())
        self.assertEqual(m["boundsXYXYExclusive"],[4,8,28,24])
        self.assertEqual(m["alpha"]["foreground"],384)
        self.assertEqual(m["bboxFill"],1)
        self.assertEqual(m["perimeter4Pixels"],80)
        self.assertEqual(m["meanRgb"],[90,120,45])
        self.assertEqual(m["alpha"]["touchingCanvasEdgePixels"],0)
        self.assertEqual(m["maskRleRows"][0],[8,[[4,28]]])

    def test_compare_does_not_approve(self):
        reference={"contract":"A7_TERRANIA_ARCHIVE_PIXEL_EVIDENCE_V1",
                   "projectId":"terrania",**FLAGS,**metrics(png())}
        r=compare(reference,png(),"a"*40)
        self.assertEqual(r["softOccupancyIoU24"],1)
        self.assertEqual(r["meanRgbDelta"],[0,0,0])
        self.assertFalse(r["artApproved"])
        self.assertIsNone(compare(reference,png(True),"a"*40)["softOccupancyIoU24"])
        with self.assertRaises(ValueError):
            compare(reference,png(),"unknown")

if __name__=="__main__":
    unittest.main()
