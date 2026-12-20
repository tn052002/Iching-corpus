from jsonschema import ValidationError
import json
import os
import tempfile
import unittest
from pathlib import Path
from scripts import round_v2 as queue


class RoundTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(work.name)
        Path("workflow/vi-v2.0/review-log").mkdir(parents=True)
        Path("sources/original").mkdir(parents=True)
        queue.STATE.write_text(json.dumps(dict(enabled=False, hexagrams=[
            dict(number=n,status="pending") for n in range(1,65)])))
        Path("sources/64-reflection-questions.md").write_text("".join(
            f"| **{i:02} · Test** | Q? |\n" for i in range(1,65)))
        for n in range(1,65):
            doc = self.doc(n,"original")
            Path(f"sources/original/{n:02}-test.json").write_text(json.dumps(doc))

    def doc(self,n,d):
        return dict(number=n,name="Test",shortName="T",chineseName="T",domain=d,locale="vi",
                    editorial=dict(title=d+"T",coreMeaning=d,shadow=d+"S",distilledWisdom=d+"W"),
                    lineReadings=[dict(position=i,title=d+"L"+str(i),interpretation=d+str(i)) for i in range(1,7)],
                    source=dict(file=f"{n:02}-test.json",reflectionQuestionId=n,editorialVersion="2.0"))

    def output(self,n):
        Path(f"workflow/vi-v2.0/review-log/{n:02}.md").write_text("".join(f"G{i} PASS\n" for i in range(1,11))+"PASS")
        for d in queue.DOMAINS:
            path=Path(f"corpus/vi-v2.0/{d}/{n:02}-test.json")
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps(self.doc(n,d)))

    def test_gate(self):
        Path("sources/64-reflection-questions.md").write_text("")
        self.assertEqual(queue.run("signal"),"TOKA_V2_WAIT paused")
        self.assertRaises(ValueError,queue.run,"start")
        Path("sources/original/01-test.json").unlink()
        self.assertRaises(ValueError,queue.run,"start")

    def test_order(self):
        self.assertEqual(queue.run("start"),"TOKA_V2_EDITORIAL_NEXT hex=01")
        self.assertRaises(ValueError,queue.run,"claim",2)
        queue.run("claim",1)
        self.assertRaises(ValueError,queue.run,"claim",1)
        self.assertEqual(queue.run("signal"),"TOKA_V2_WAIT hex=01")
        self.output(1)
        queue.run("finish",1)
        self.assertEqual(queue.run("signal"),"TOKA_V2_EDITORIAL_NEXT hex=02")
        self.assertRaises(ValueError,queue.run,"claim",1)

    def test_invalid(self):
        queue.run("start")
        queue.run("claim",1)
        self.output(1)
        file=Path("corpus/vi-v2.0/tinh-duyen/01-test.json")
        file.unlink()
        self.assertRaises(FileNotFoundError,queue.run,"finish",1)
        doc=self.doc(1,"tinh-duyen")
        doc["lineReadings"].reverse()
        file.write_text(json.dumps(doc))
        self.assertRaises(ValueError,queue.run,"finish",1)

    def fail_round(self, retry):
        Path("workflow/vi-v2.0/review-log/01.md").write_text(f"Review failed: missing domain\nFAIL attempt={retry}")
        return queue.run("fail",1)

    def test_budget(self):
        queue.run("start")
        for retry in range(4):
            queue.run("claim",1)
            self.assertRaises(ValueError,queue.run,"block",1)
            expected = (f"TOKA_V2_EDITORIAL_REWORK hex=01 retry={retry+1}" if retry < 3
                        else "TOKA_V2_EDITORIAL_BLOCKED hex=01")
            self.assertEqual(self.fail_round(retry),expected)
            self.assertEqual(queue.run("signal"),expected)
            self.assertRaises(ValueError,queue.run,"fail",1)
            self.assertRaises(ValueError,queue.run,"claim",2)
        self.assertRaises(ValueError,queue.run,"claim",1)
        self.assertEqual(queue.run("reset",1),"TOKA_V2_EDITORIAL_NEXT hex=01")

    def test_success_on_last_retry(self):
        queue.run("start")
        for retry in range(3):
            queue.run("claim",1)
            self.fail_round(retry)
        queue.run("claim",1)
        self.output(1)
        queue.run("finish",1)
        self.assertEqual(queue.run("signal"),"TOKA_V2_EDITORIAL_NEXT hex=02")
        self.assertEqual(json.loads(queue.STATE.read_text())["hexagrams"][1].get("reworks",0),0)

    def test_recovery(self):
        queue.run("start")
        queue.run("claim",1)
        expected=self.fail_round(0)
        self.assertEqual(queue.run("pause"),"TOKA_V2_WAIT paused")
        self.assertEqual(queue.run("start"),expected)
        queue.run("claim",1)
        self.assertRaises(ValueError,queue.run,"fail",1)
        self.assertEqual(queue.run("reset",1),expected)

    def test_pilot_pause(self):
        data=json.loads(queue.STATE.read_text())
        data["pauseAfter"]=1
        queue.STATE.write_text(json.dumps(data))
        queue.run("start")
        queue.run("claim",1)
        self.output(1)
        queue.run("finish",1)
        self.assertEqual(queue.run("signal"),"TOKA_V2_WAIT paused")
        self.assertRaises(ValueError,queue.run,"claim",2)
        self.assertEqual(queue.run("start"),"TOKA_V2_EDITORIAL_NEXT hex=02")

    def test_v20(self):
        self.output(4)
        files=queue.sources()
        queue.verify(4,files)
        path=Path("corpus/vi-v2.0/suc-khoe/04-test.json")
        doc=json.loads(path.read_text())
        doc["source"]["editorialVersion"]="1.0"
        path.write_text(json.dumps(doc))
        self.assertRaises(ValidationError,queue.verify,4,files)
        self.output(4)
        log=Path("workflow/vi-v2.0/review-log/04.md")
        log.write_text(log.read_text()+"\nFAIL attempt=0\nPASS")
        self.assertRaises(ValueError,queue.verify,4,files)

    def test_domains(self):
        self.assertEqual(len(queue.DOMAINS),8)
        self.assertEqual(len(set(queue.DOMAINS)),8)
        self.output(1)
        files=queue.sources()
        queue.verify(1,files)
        log=Path("workflow/vi-v2.0/review-log/01.md")
        log.write_text(log.read_text().replace("G10 PASS",""))
        self.assertRaises(ValueError,queue.verify,1,files)
        self.output(1)
        path=Path("corpus/vi-v2.0/xuat-hanh/01-test.json")
        doc=json.loads(path.read_text())
        doc["editorial"]["coreMeaning"]="muu-su"
        path.write_text(json.dumps(doc))
        self.assertRaises(ValueError,queue.verify,1,files)

    def test_end(self):
        data=json.loads(queue.STATE.read_text())
        data["enabled"]=True
        for row in data["hexagrams"]:
            self.output(row["number"])
            row["status"]="completed"
        data["hexagrams"][-1]["status"]="in_progress"
        queue.STATE.write_text(json.dumps(data))
        queue.run("finish",64)
        self.assertEqual(queue.run("signal"),"TOKA_V2_DOMAIN_CORPUS_DONE total=64")
