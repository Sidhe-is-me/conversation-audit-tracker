"""Public synthetic reproductions only. Verify detached approval before rendering."""
from datetime import date
import json
import re
import subprocess
from urllib.parse import urlsplit

GROUPS = {
    "observations": ("product edition surface build standard criterion config flags task environment "
                     "technology method independence steps expected observed control exclusions contrary "
                     "firstBlock enabledBy fallback seconds privacy independent result"),
    "links": "observation sha256 locator scope",
    "events": "observation action release evidence",
    "dependencies": "observation component version attribution comparison evidence",
    "benchmarks": "left right dataset scoring constraints alternatives",
    "decisions": "buyer seller role product scope action source locator",
}
ACTIONS = {"published","sent","delivered","acknowledged","disputed","changed","released","deployed",
           "retested","partial","blocked","verified","recurred","corrected","ticket closed"}
UNKNOWN = {"unknown", "unspecified", "continuous release", "n/a", "latest", "unavailable", "unverified", "none", "pending"}


def require(ok):
    if not ok:
        raise ValueError("Unapproved or invalid evidence")


def known(s):
    return isinstance(s, str) and s.strip().casefold() not in UNKNOWN and bool(s.strip())


def validate(batch):
    require(set(batch) == set(GROUPS) and all(type(v) is list for v in batch.values()))
    ids = set()
    for group, fields in GROUPS.items():
        for row in batch[group]:
            require(set(row) == {"id", "date", *fields.split()})
            require(all(type(v) is str and 0 < len(v) <= 600 and v == v.strip() and
                        not re.search(r'[<>@|\x00-\x1f\[\]\\`]|#status/|\b(ghp_|github_pat_|bearer )|CA-[A-F0-9]{8}',v,re.I)
                        for v in row.values()))
            require(re.fullmatch(r"[a-z][a-z0-9-]{1,48}", row["id"]) and row["id"] not in ids)
            ids.add(row["id"])
            date.fromisoformat(row["date"])
            for k, v in row.items():
                if k != "source":
                    require("://" not in v)
                else:
                    u = urlsplit(v)
                    require(u.scheme == "https" and u.hostname and u.netloc == u.hostname
                            and u.hostname.endswith((".gov", ".mil", ".edu"))
                            and re.fullmatch(r"/[\w./%-]+", u.path) and not u.query and not u.fragment)
    obs = {r["id"]:r for r in batch["observations"]}
    for o in obs.values():
        require(o["config"] in {"default","configured"})
        require(o["result"] in {"pass","fail","blocked","inconclusive"})
        require(o["seconds"].isdigit() or o["seconds"] == "unknown")
        require(o["independent"] in {"yes","no","unknown"})
        require(re.fullmatch(r"[1-5]\.\d+\.\d+", o["criterion"]))
    for group in ["events","links","dependencies"]:
        for r in batch[group]:
            require(r["observation"] in obs and r["date"] >= obs[r["observation"]]["date"])
    for r in batch["links"]:
        require(re.fullmatch(r"[a-f0-9]{64}",r["sha256"]) and known(r["scope"]))
    for r in batch["dependencies"]:
        require(r["attribution"] in {"suspected","demonstrated use","confirmed","refuted","unknown"})
        if r["attribution"] in {"confirmed","refuted"}:
            require(all(known(r[k]) for k in ("version","comparison","evidence")))
    previous = {}
    for e in batch["events"]:
        o = obs[e["observation"]]
        require(e["action"] in ACTIONS and known(e["evidence"]))
        key = tuple(o[k] for k in ("product","edition","surface","task","criterion","config","standard"))
        history = previous.setdefault(key, [])
        require(not history or history[-1]["date"] <= e["date"])
        if e["action"] in {"verified","recurred"}:
            require(known(e["release"]) and o["build"] == e["release"] and known(o["control"]))
            if e["action"] == "verified":
                require(o["result"] == "pass" and any(h["action"] == "retested" and
                        h["observation"] == o["id"] and h["release"] == o["build"] for h in history))
            else:
                require(o["result"] == "fail" and any(h["action"] == "verified" and
                        h["date"] <= o["date"] for h in history))
        history.append(e)
    for b in batch["benchmarks"]:
        require(b["left"] in obs and b["right"] in obs)
        a, c = obs[b["left"]], obs[b["right"]]
        require(a["product"] != c["product"] and all(known(b[k]) for k in ("dataset","scoring")))
        require(all(known(a[k]) and a[k] == c[k] for k in
                    ("task","standard","criterion","method","environment","technology","config","surface")))
        require(known(a["build"]) and known(c["build"]) and b["date"] >= max(a["date"],c["date"]))
    for r in batch["decisions"]:
        require(r["action"] in {"listing","order","deployment","acceptance","correction","distribution"})
        require(all(known(r[k]) for k in ("buyer","seller","role","product","scope","locator")))
    return batch


def reviewed(root):
    path = root / "approved.json"
    if not path.exists():
        require(not (root / "approved.sig").exists())
        return {group: [] for group in GROUPS}
    # Validate exactly the same bytes that were signed. No user case or vendor ticket is needed.
    data = path.read_bytes()
    subprocess.run(["node", "-e", """
      const fs = require('node:fs'), crypto = require('node:crypto');
      const pem = fs.readFileSync('reviewer.pub', 'utf8');
      if (!pem.startsWith('-----BEGIN PUBLIC KEY-----')) process.exit(1);
      const key = crypto.createPublicKey(pem);
      if (key.asymmetricKeyType !== 'ed25519' || !crypto.verify(null, fs.readFileSync(0),
          key, Buffer.from(fs.readFileSync('approved.sig','utf8').trim(), 'base64'))) process.exit(1);
    """], input=data, cwd=root, check=True, timeout=10)
    return validate(json.loads(data))


def comparison(report, issues, code, batch):
    """Only an explicit signed link can match a reviewed claim. Never infer a contradiction."""
    def result(reason, matches=()):
        return dict(reason=reason, comparisons=list(matches))

    if report.get("status") != "published":
        return result("Report withdrawn or outside the current review")
    candidates = [i for i in issues if i["product"] == report["product"]
                  and i["state"] not in {"DUPLICATE","FIX_CLAIMED"}]
    rows = [o for o in batch["observations"] if o["product"] == report["product"]]
    if not rows and not candidates:
        return result("No tests or issue coverage for this product")
    candidates = [i for i in candidates if [s.casefold() for s in i["surfaces"]] == [report["surface"].casefold()]]
    rows = [o for o in rows if known(o["surface"]) and o["surface"] == report["surface"]]
    if not rows and not candidates:
        return result("Different or uncertain interface")
    candidates = [i for i in candidates if code in i["criteria"]]
    rows = [o for o in rows if o["criterion"] == code]
    if not rows and not candidates:
        return result("No evidence for this specific check")
    if not rows:
        return result("Issue lead only, no independent test")
    rows = [o for o in rows if all(known(o[k]) and o[k] == report.get(k) for k in ("edition","standard"))]
    if not rows:
        return result("Different edition or standard")
    if not known(report.get("build")) or not any(known(o["build"]) for o in rows):
        return result("Exact release unknown")
    rows = [o for o in rows if o["build"] == report["build"]]
    if not rows:
        return result("Different release")
    links = {x["observation"] for x in batch["links"] if x["sha256"] == report.get("sha256")
             and x["locator"] == report["rows"][code].get("locator") and known(x["locator"])}
    scoped = [o for o in rows if o["id"] in links and o["result"] in {"pass","fail"}
              and all(known(o[k]) for k in ("control","environment","method","task","flags","independence"))
              and (not report.get("flags") or report["flags"] == o["flags"])
              and (not report.get("environment") or report["environment"] == o["environment"])]
    if not scoped:
        return result("No approved test for this exact report row and configuration")
    return result("Review the linked tests and their limits", sorted(o["id"] for o in scoped))


def pairs(observations, field):
    """Show only comparable runs. Distinct configurations can involve distinct flags."""
    keys = ["product","surface","standard","criterion","task","environment","technology","method","build",
            "config","edition","flags"]
    keys.remove(field)
    if field == "config":
        keys.remove("flags")
    left, right = ("default","configured") if field == "config" else ("commercial","government")
    return [(a,b) for a in observations if a[field] == left
            for b in observations if b[field] == right and
            all(known(a[k]) and a[k] == b[k] for k in keys)]
