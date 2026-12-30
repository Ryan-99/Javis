import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import javis as j

class TestJavis(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.file = root/"proof.csv"
        self.file.write_text("a_ms,b_ms,equal\n10,5,true\n6,3,true\n")
        env = patch.multiple(j, PROJECT=root, LOG=root/".javis"/"decisions.jsonl")
        env.start()
        self.addCleanup(env.stop)

    def test_structure(self):
        self.assertEqual(j.check()["modules"],9)
    def test_chat(self):
        self.assertEqual(j.route("你好，Javis"),[])
    def test_choice(self):
        self.assertEqual(j.route("对比方案"),["design-principles","arena"])
    def test_measure(self):
        self.assertEqual(j.route("实测性能优化"),["project-goals","empirical-research","benchmark-checklist"])
    def test_delegation(self):
        self.assertEqual(j.route("多代理架构评审交接"),["architect","interrogate","swarm","show-me-your-work"])
    def test_explicit(self):
        for name in j.ROUTES:
            self.assertIn(name,j.route("/"+name))
    def test_bench(self):
        out=j.bench(self.file)
        self.assertEqual(out["paired_a_over_b"],2)
        self.assertTrue(out["exploratory"])
    def test_invalid(self):
        for s in ["","1,1,false","nan,1,true","1,0,true","3,2,","1,inf,true"]:
            self.file.write_text("a_ms,b_ms,equal\n"+s)
            with self.assertRaises(ValueError): j.bench(self.file)
    def test_resume(self):
        j.log("P3","verify",self.file.name,"next")
        self.assertEqual(j.resume()["evidence"],"unchanged")
        self.file.write_text("x")
        self.assertEqual(j.resume()["evidence"],"changed")
        self.file.unlink()
        self.assertEqual(j.resume()["evidence"],"missing")
    def test_reject(self):
        for k,c,p in [("P1","token=oops","proof.csv"),("unknown","test","proof.csv"),("P2","test","../outside")]:
            with self.assertRaises(ValueError): j.log(k,c,p,"next")
        self.assertFalse(j.LOG.exists())
    def test_append(self):
        for c in ["one","two"]: j.log("P2",c,self.file.name,"next")
        self.assertEqual(len(j.LOG.read_text().splitlines()),2)
        self.assertEqual(j.resume()["choice"],"two")
