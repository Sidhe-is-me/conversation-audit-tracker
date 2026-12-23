from publish import cell,compare,project,link
import unittest


class TestPublication(unittest.TestCase):
    def setUp(self):
        self.i=dict(repo="openai/codex",number=1,product="OpenAI Codex",url="https://github.com/openai/codex/issues/1",state="OPEN",platforms=["Linux"],surfaces=["CLI"],criteria=["2.1.1"])

    def test_projection(self):
        self.assertNotIn("secret",str(project(dict(self.i,body="secret"))))
        for change in [dict(url="https://example.net"),dict(number=-1),dict(criteria=["private"]),dict(state="resolved")]:
            with self.assertRaises(ValueError):
                project(dict(self.i,**change))

    def test_scope(self):
        r=dict(product="OpenAI Codex",surface="Web")
        self.assertEqual(compare(r,[self.i],"2.1.1"),"No matched evidence")
        self.assertEqual(compare(dict(r,surface="CLI"),[self.i],"2.1.1"),"Review scope and version")

    def test_injection(self):
        for text in ["name@example.org","<img>","[link](file)","\n"]:
            with self.assertRaises(ValueError):
                cell(text)
        with self.assertRaises(ValueError):
            link("bad","https://example.org")

    def test_fixture_release(self):
        import tempfile, shutil, json
        from publish import ROOT,build
        from pathlib import Path
        with tempfile.TemporaryDirectory() as p:
            d=Path(p)
            for f in ['seed.json','public-acr.json']:
                shutil.copy(ROOT/f,d)
            (d/'a11y_audit_state.json').write_text(json.dumps(dict(checked_at='now',issues=[self.i])))
            build(d)
            first=(d/'catalog.json').read_bytes()
            build(d)
            self.assertEqual(first,(d/'catalog.json').read_bytes())
            self.assertTrue(json.loads(first)['claims'])
