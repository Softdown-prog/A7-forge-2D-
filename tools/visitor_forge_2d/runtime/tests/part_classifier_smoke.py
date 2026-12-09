import unittest
from copy import deepcopy
from hashlib import sha256
from io import BytesIO

from PIL import Image, ImageDraw
from visitor_forge_2d import source_semantic_parts as parts, semantic_knowledge as sem
from a7_runtime import part_classifier as c


def png(image):
    stream=BytesIO()
    image.save(stream,format="PNG")
    return stream.getvalue()


def fixture():
    entries,inputs=[],{}
    for i,split in enumerate(("train","train","validation","test")):
        for role in ("blade","plank"):
            im=Image.new("RGBA",(96,96),(100+i,50,80 if role=="blade" else 90,255))
            mask=Image.new("L",(96,96))
            draw=ImageDraw.Draw(mask)
            if role=="blade":
                draw.rectangle((35,5,46+i*8,88),fill=255)
            else:
                draw.rectangle((5,30,88,40+i*8),fill=255)
            raw=png(im)
            form={"contract":parts.FORM,"projectId":"terrania","sourceSha256":sha256(raw).hexdigest(),
                  "sourceSize":[96,96],"box":[0,0,96,96],"partId":role,"category":"objects","role":role}
            data=(form,raw,png(mask))
            receipt,_=parts.prepare(*data)
            key=f"{role}-{i}"
            inputs[key]=data
            entries.append({"family":f"family-{i}","split":split,"form":key,"source":key,
                            "annotation":key,"acceptedReceiptSha256":sem.digest(receipt)})
    corpus=parts.build({"contract":parts.MANIFEST,"projectId":"terrania","examples":entries},
                       lambda row:inputs[row["source"]])
    context={"contract":c.CONTEXT,"corpusSha256":corpus["corpusSha256"],
             "entries":[{"reviewSha256":r["reviewSha256"],"parentBox":[0,0,96,96]} for r in corpus["examples"]]}
    context["contextSha256"]=sem.digest(context)
    return corpus,context


class ClassifierTests(unittest.TestCase):
    def test_supervised_and_context(self):
        corpus,context=fixture()
        sha=corpus["corpusSha256"]
        ctx=context["contextSha256"]
        model=c.train(corpus,sha,80,context,ctx,backend="python")
        self.assertEqual(set(model["weights"]),{"shape","context"})
        self.assertNotIn("test",model)
        result=c.evaluate(corpus,sha,model,model["modelSha256"],"test",context,ctx)
        self.assertEqual(set(result["methods"]),{"nearest","prototype","supervised_shape","supervised_context"})
        for m in result["methods"].values():
            self.assertEqual(m["correct"]+m["wrong"]+m["abstained"],2)
        self.assertFalse(result["runtimePromotion"])
        self.assertEqual(c.train(corpus,sha,80,context,ctx,backend="python"),model)

    def test_family_gate_and_artifact_identity(self):
        corpus,context=fixture()
        sha=corpus["corpusSha256"]
        model=c.train(corpus,sha,10,backend="python")
        with self.assertRaises(ValueError):
            c.evaluate(corpus,sha,model,"0"*64)
        bad=deepcopy(context)
        bad["entries"][0]["parentBox"]=[0,0,10,10]
        bad["contextSha256"]=sem.digest({k:v for k,v in bad.items() if k!="contextSha256"})
        with self.assertRaisesRegex(ValueError,"outside"):
            c.train(corpus,sha,10,bad,bad["contextSha256"],backend="python")
        changed=deepcopy(corpus)
        changed["examples"]=[r for r in changed["examples"] if not (
            r["split"]=="train" and r["family"]=="family-1")]
        changed["corpusSha256"]=sem.digest({k:v for k,v in changed.items() if k!="corpusSha256"})
        with self.assertRaisesRegex(ValueError,"families"):
            c.train(changed,changed["corpusSha256"],10,backend="python")

    def test_context_relative_to_parent_not_sheet(self):
        vector=[1.]+[0.]*35
        self.assertEqual(c.features(vector,[10,10,20,30],[100,100],[0,0,50,50]),
                         c.features(vector,[60,60,70,80],[200,200],[50,50,100,100]))

    def test_test_rows_not_used_for_fit(self):
        corpus,_=fixture()
        _,splits,labels=c.prepare(corpus,corpus["corpusSha256"])
        model=c.fit_weights(splits["train"],labels,36,10,"python")
        splits["test"].clear()
        self.assertEqual(c.fit_weights(splits["train"],labels,36,10,"python"),model)

    def test_gradient_reduces_loss(self):
        x=[1.]+[0.]*35
        weights=[[0.]*37,[0.]*37]
        updated=c.python_step(weights,[(x,0)])
        self.assertGreater(c.probabilities(updated,x)[0],.5)

if __name__=="__main__":
    unittest.main()
