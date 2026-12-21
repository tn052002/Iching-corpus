import json
import os
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from jsonschema import ValidationError
from scripts import round_v3 as q


class TestV3(unittest.TestCase):
    def setUp(self):
        path=q.source_path(1)
        self.src=q.read(path)
        self.doc=q.read(q.OUT/path.name)

    def test_preserves_original(self):
        q.validate(self.src,self.doc)
        self.doc["lineReadings"][0]["title"]="X"
        self.assertRaises(ValueError,q.validate,self.src,self.doc)

    def test_original_special(self):
        del self.doc["specialReading"]
        self.assertRaises(ValueError,q.validate,self.src,self.doc)

    def test_wrong_shape(self):
        views=self.doc["editorial"]["lifeAreas"]
        views["gia-dao"]["shadow"]="X"
        self.assertRaises(ValidationError,q.validate,self.src,self.doc)
        del views["gia-dao"]
        self.assertRaises(ValidationError,q.validate,self.src,self.doc)

    def test_repeated(self):
        views=self.doc["editorial"]["lifeAreas"]
        views["muu-su"]=views["xuat-hanh"]
        self.assertRaises(ValueError,q.validate,self.src,self.doc)

    def test_64_and_retry(self):
        work=tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.addCleanup(os.chdir,os.getcwd())
        os.chdir(work.name)
        for d in (q.SOURCE,q.OUT,q.QUEUE/"review-log"):
            d.mkdir(parents=True)
        rows=[dict(number=n,status="pending",reworks=0) for n in range(1,65)]
        q.STATE.write_text(json.dumps(dict(enabled=True,hexagrams=rows,version="3.0")))
        for n in range(1,65):
            for d,obj in [(q.SOURCE,self.src),(q.OUT,self.doc)]:
                (d/f"{n:02}-test.json").write_text(json.dumps(dict(obj,number=n)))
            (q.QUEUE/"review-log"/f"{n:02}.md").write_text(" ".join(q.KEYS)+"\nPASS")
        for r in range(4):
            q.run("claim",1)
            self.assertRaises(ValueError,q.run,"claim",1)
            (q.QUEUE/"review-log/01.md").write_text(f"review\nFAIL attempt={r}")
            q.run("fail",1)
        self.assertIn("BLOCKED",q.run("signal"))
        q.run("reset",1)
        (q.QUEUE/"review-log/01.md").write_text(" ".join(q.KEYS)+"\nPASS")
        q.run("claim",1)
        q.run("finish",1)
        self.assertEqual(q.run("signal"),"TOKA_V3_NEXT hex=02")
        for row in rows:
            row["status"]="completed"
        q.STATE.write_text(json.dumps(dict(enabled=True,hexagrams=rows,version="3.0")))
        self.assertEqual(q.run("signal"),"TOKA_V3_DONE total=64")
