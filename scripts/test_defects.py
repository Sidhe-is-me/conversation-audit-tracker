import unittest
import json
from unittest.mock import patch, Mock
import defects as d

REPO = next(iter(d.REPOS))
NOW = "2026-12-23T00:00:00Z"
EARLIER = "2026-12-22T00:00:00Z"


def raw(n, state="closed"):
    return dict(title="macOS / Windows screen reader accessibility regression for person@example.com",
                body="VoiceOver and a focus trap secret text", state=state,
                state_reason="not_planned",repository_url="https://api.github.com/repos/"+REPO,
                updated_at=EARLIER, closed_at=EARLIER, created_at=EARLIER, number=n)


class Defects(unittest.TestCase):
    def setUp(self):
        self.row = d.candidate(REPO, raw(1))
        self.closed = dict(event="closed",actor={"type":"User"})
        self.bot = dict(event="closed",actor={"type":"Bot"})

    def test_closure(self):
        cases = [
            ([self.closed], "UNRESOLVED_CLOSED"),
            ([self.bot],"UNKNOWN"),
            ([dict(event="commented",user=self.bot["actor"],body="stale"), self.bot],"BOT_SWEPT"),
            ([dict(event="cross-referenced",source={"issue":{"pull_request":{"merged_at":NOW}}}),self.closed],"UNKNOWN"),
            ([dict(self.closed,commit_id="fake")],"FIX_CLAIMED"),
            ([self.closed,dict(event="reopened")],"UNKNOWN"),
            ([], "UNKNOWN"),
        ]
        for events, expected in cases:
            record = d.classify(self.row,events)
            self.assertEqual(record["state"],expected)
            self.assertEqual(record["audit_state"],"UNREVIEWED")

    def test_duplicate(self):
        a=dict(self.row,state="DUPLICATE",parent=2)
        b=dict(a,number=2,parent=1)
        index={d.key(i):i for i in (a,b)}
        self.assertEqual(d.duplicate_root(a,index),"cycle")
        b["state"]="OPEN"
        self.assertEqual(d.duplicate_root(a,index),"OPEN")

    def test_scope_and_minimization(self):
        self.assertIsNone(d.candidate(REPO,dict(raw(1),pull_request={})))
        self.assertIsNone(d.candidate(REPO,dict(raw(1),repository_url="https://example.org")))
        state=d.bundle(NOW,{}, {d.key(self.row):self.row}, {r:{} for r in d.REPOS},{})
        self.assertEqual(self.row["platforms"],["macOS","Windows"])
        self.assertEqual(self.row["criteria"],["2.1.2"])
        self.assertEqual(len(state["issues"]),1)
        self.assertNotIn("person@example.com",json.dumps(state)+d.render(state))
        self.assertNotIn("secret text",json.dumps(state)+d.render(state))
        self.assertEqual(d.change([self.row],[dict(self.row,state="OPEN")])["reopened"], [self.row["url"]])

    def test_pages(self):
        calls=[]
        def fetch(_,**kwargs):
            calls.append(kwargs)
            return dict(total_count=2,items=[raw(kwargs["page"])])
        rows, next_page=d.search(REPO,"ui",d.EARLIEST,NOW,2,1,fetch)
        self.assertEqual([i["number"] for i in rows],[1,2])
        self.assertIsNone(next_page)
        _, cursor=d.scan(REPO,"ui",{},NOW,1,fetch)
        self.assertEqual(cursor["before"],EARLIER)
        _, cursor=d.scan(REPO,"ui",{"through":EARLIER},NOW,1,fetch)
        self.assertIn("2026-12-21T23:00:00Z",calls[-1]["q"])
        self.assertEqual(cursor["through"],EARLIER)

    def test_rate_limit(self):
        with patch("defects.subprocess.run",return_value=Mock(returncode=1,stderr=b"HTTP 429")):
            with self.assertRaises(d.Unavailable):
                d.run({})
            self.assertEqual(d.inspect(self.row)["timeline"],"unavailable")

    def test_two_day_replay(self):
        cursors={r:{name:{"through":EARLIER} for name in d.QUERIES} for r in d.REPOS}
        day1=dict(self.row,state="OPEN",closed_at=None)
        first=d.bundle(EARLIER,{}, {d.key(day1):day1},cursors,{})
        day2=d.classify(self.row,[dict(event="commented",user=self.bot["actor"],body="stale"),self.bot])
        before=json.dumps(first)
        second=d.bundle(NOW,first,{d.key(day2):day2},cursors,{REPO:["ui"]})
        self.assertEqual(second["issues"][0]["state"],"BOT_SWEPT")
        self.assertEqual(second["delta"]["newly_closed"],[day2["url"]])
        self.assertEqual(second["sources"][0]["status"],"partial")
        self.assertEqual(before,json.dumps(first))
        replay=d.bundle(NOW,second,{d.key(day2):day2},cursors,{})
        self.assertFalse(replay["delta"]["newly_closed"])
        self.assertEqual(replay["issues"],second["issues"])
