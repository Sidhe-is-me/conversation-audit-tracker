"""Entirely fictional input. Neither the fixture nor its ephemeral key publishes anything."""
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import CalledProcessError, run
import json
import unittest
import copy
from observations import GROUPS, validate, comparison, pairs, reviewed
from publish import tests_page
from coverage_status import snapshot

DAY = "2026-01-02"
CODE = "2.1.1"
OBS = dict(id="login",date=DAY,product="Example app",edition="commercial",surface="web",
           build="1.2.3", standard="WCAG 2.2", criterion=CODE, config="default", flags="factory",
           task="Sign in",environment="Example OS 1",technology="Keyboard",method="Manual v1",
           independence="External test",steps="Open form and tab to submit",expected="Button focuses",
           observed="Button skipped",control="Other button focused",exclusions="Mobile",
           contrary="Mouse works",firstBlock="Submit",enabledBy="User",fallback="Staff",
           seconds="20",privacy="shared",independent="no",result="fail")
R = dict(product=OBS["product"],status="published",edition="commercial",surface="web",
         standard="WCAG 2.2",build="1.2.3",sha256="a"*64,rows={CODE:{"locator":"p. 4"}})
LINK = dict(id="link",date=DAY,observation="login",sha256=R["sha256"],locator="p. 4",scope="Login only")


def example():
    batch = {k:[] for k in GROUPS}
    batch["observations"].append(OBS.copy())
    batch["links"].append(LINK.copy())
    return batch


class TestEvidence(unittest.TestCase):
    def test_signed_independent_publication_without_issue(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "approved.json"
            path.write_text(json.dumps(example()))
            run(["node","-e","""
                const c=require('node:crypto'), fs=require('node:fs');
                const {publicKey, privateKey}=c.generateKeyPairSync('ed25519');
                fs.writeFileSync('reviewer.pub',publicKey.export({type:'spki',format:'pem'}));
                fs.writeFileSync('approved.sig',c.sign(null,fs.readFileSync('approved.json'),privateKey).toString('base64'));
            """],cwd=d,check=True)
            data = reviewed(Path(d))
            self.assertIn("Button skipped",tests_page(data))
            self.assertEqual(comparison(R, [], CODE, data)["comparisons"], ["login"])
            path.write_text(path.read_text() + " ")
            with self.assertRaises(CalledProcessError):
                reviewed(Path(d))

    def test_ambiguous_surface_duplicates_and_leads(self):
        data={k:[] for k in GROUPS}
        issue=dict(product=R["product"],state="OPEN",surfaces=["Web"],criteria=[CODE])
        for edit, reason in [({"state":"DUPLICATE"},"No tests"),({"surfaces":["Web","CLI"]},"Different"),
                             ({"criteria":[]}, "No evidence"), ({}, "Issue lead")]:
            result = comparison(R,[dict(issue,**edit)],CODE,data)
            self.assertTrue(result["reason"].startswith(reason))
            self.assertFalse(result["comparisons"])

    def test_strict_identity_withdrawal_and_unknown(self):
        for change in (dict(status="withdrawn"),dict(product="Example chat"),dict(edition="government"),
                       dict(surface="desktop"),dict(standard="WCAG 2.1"),dict(build="1.2.4"),
                       dict(build="Continuous release"),dict(build=None),dict(sha256="b"*64),
                       dict(flags="custom"),dict(environment="OS 2"),dict(rows={CODE:{"locator":"p. 5"}})):
            outcome = comparison(dict(R,**change),[],CODE,example())
            self.assertFalse(outcome["comparisons"], change)
            self.assertTrue(outcome["reason"])
        data=example()
        data["observations"][0]["result"]="blocked"
        self.assertFalse(comparison(R,[],CODE,data)["comparisons"])

    def test_pairs_and_alternative_tasks(self):
        configured=dict(OBS,id="configured",config="configured",flags="custom",enabledBy="Admin")
        gov=dict(OBS,id="gov",edition="government")
        self.assertEqual(len(pairs([OBS,configured],"config")),1)
        self.assertEqual(len(pairs([OBS,gov],"edition")),1)
        self.assertFalse(pairs([OBS,dict(gov,build="1.3")],"edition"))
        data=example()
        data["observations"].append(dict(OBS,id="alternative",product="Example B"))
        data["benchmarks"].append(dict(id="compare",date=DAY,left="login",right="alternative",
                                      dataset="Fixture 1",scoring="Complete without help",
                                      constraints="License unknown",alternatives="Unknown"))
        validate(data)
        data["observations"][1]["task"]="Print"
        with self.assertRaises(ValueError):
            validate(data)

    def test_verified_and_recurring_are_separate(self):
        data=example()
        data["observations"] += [dict(OBS,id="new",result="pass",build="2",date="2026-01-03"),
                                 dict(OBS,id="later",build="3",date="2026-02-01")]
        for i, (action,obs) in enumerate([("ticket closed",0),("released",1),("deployed",1),
                                          ("retested",1),("verified",1),("recurred",2)]):
            record = data["observations"][obs]
            data["events"].append(dict(id=f"event-{i}",date=record["date"],observation=record["id"],
                                       action=action,release=record["build"],evidence="Public log"))
        validate(data)
        for index in (3,4):
            copy_data=copy.deepcopy(data)
            copy_data["events"].pop(index)
            with self.assertRaises(ValueError):
                validate(copy_data)

    def test_dependency_and_public_decisions(self):
        data=example()
        dep = dict(id="dep",date=DAY,observation="login",component="Authentication",
                   version="1",attribution="suspected",comparison="unknown",evidence="Public log")
        data["dependencies"].append(dep)
        row = dict(id="purchase",date=DAY,buyer="Town",seller="Example B",role="Reseller",
                   product="Example",scope="One license",action="order",source="https://example.gov/order",
                   locator="p. 8")
        data["decisions"].append(row)
        validate(data)
        dep["attribution"]="confirmed"
        with self.assertRaises(ValueError):
            validate(data)
        dep["comparison"]="Control reproduced"
        validate(data)
        row["source"]="https://example.gov/order?token=123"
        with self.assertRaises(ValueError):
            validate(data)

    def test_reject_case_material(self):
        for mutation in [{"receipt":"123"}, {"task":"CA-ABC98765"}, {"task":"private@example.test"},
                         {"task":"<unsafe>"},{"task":"https://example.test"}]:
            data=example()
            data["observations"][0].update(mutation)
            with self.assertRaises(ValueError):
                validate(data)

    def test_partial_failure_recovery_and_restore(self):
        state=dict(checked_at=DAY,issues=[{"repo":"example"}],sources=[dict(repo="example",failed=[],status="searched")])
        acr=dict(reports=[dict(platform="A",rows={CODE:{}})],
                 checks=[dict(platform=name,status="checked",checkedAt=DAY) for name in ["A","B"]])
        one=snapshot(acr,state)
        acr["checks"][0].update(status="unavailable",checkedAt="2026-01-03")
        acr["checks"][1]["checkedAt"]="2026-01-03"
        state["sources"][0].update(status="partial",failed=["ui"])
        state["checked_at"]="2026-01-03"
        two=snapshot(acr,state,one)
        self.assertEqual([s["lastGood"] for s in two],[DAY,"2026-01-03",DAY])
        self.assertEqual([s["rows"] for s in two],[1,0,1])
        acr["checks"][0].update(status="checked",checkedAt="2026-01-04")
        three=snapshot(acr,state,two)
        self.assertEqual(three[0]["recovered"],"2026-01-04")
        self.assertEqual(three[0]["lastFailure"],"2026-01-03")
        four=snapshot(acr,state,three,["reports"],"2026-01-05")
        self.assertEqual(four[0]["status"],"collector failed")
        self.assertEqual(four[0]["lastGood"],"2026-01-04")
        self.assertEqual(four,snapshot(acr,state,four))
