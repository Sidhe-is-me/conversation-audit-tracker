"""Read public vendor issues. Retain only fixed categories and source locators."""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPOS = {"anthropics/claude-code": "Claude Code", "openai/codex": "OpenAI Codex",
         "google-gemini/gemini-cli": "Gemini CLI"}
QUERIES = {
    "at": 'in:title,body ("screen reader" OR VoiceOver OR NVDA OR JAWS OR braille)',
    "speech": 'in:title,body ("voice control" OR Orca OR Narrator OR TalkBack)',
    "ui": 'in:title,body ("keyboard navigation" OR "focus trap" OR "reduced motion" OR "AX tree" OR "AT-SPI" OR ARIA)',
    "labels": "label:area:a11y,accessibility,a11y,vpat",
    "display": 'in:title (accessibility OR a11y OR "cursor tracking" OR contrast OR zoom OR VPAT)',
}
PLATFORMS = {"macOS":r"\b(?:macos|mac os|macbook|darwin)\b", "Windows":r"\b(?:windows|win32|win11)\b", "Linux":r"\b(?:linux|ubuntu|fedora|debian)\b", "iOS":r"\b(?:ios|iphone|ipad)\b", "Android": r"\bandroid\b"}
SURFACES = {"CLI":r"\b(?:terminal|tui|cli|shell)\b", "Desktop":r"\b(?:desktop|electron|webview)\b", "IDE":r"\b(?:vscode|vs code|ide|jetbrains)\b", "Web":r"\b(?:web app|web interface|browser ui)\b", "Mobile":r"\b(?:mobile|iphone|ipad|android|ios)\b"}
AT = {"Screen reader":r"\b(?:screen[ -]?reader|nvda|jaws|voiceover|orca|narrator|talkback)", "Braille":r"\bbraille", "Magnification":r"\b(?:magnifi\w+|zoom tracking)", "Voice control":r"\bvoice control"}
CRITERIA = {"1.1.1": r"\b(?:alt text|text alternative|unlabeled icon)",
            "1.3.1": r"\b(?:headings?|hierarch\w+|semantic structure|list semantics|table semantics)",
            "1.4.3": r"\b(?:text contrast|contrast ratio|low contrast|color contrast)",
            "1.4.11": r"\b(?:non[- ]text contrast|border contrast|focus indicator contrast)",
            "2.1.1": r"\b(?:keyboard navigation|keyboard (?:access|operab)|tab key|keyboard.only|inaccessible via keyboard)",
            "2.1.2": r"\b(?:(?:keyboard|focus) trap|trapped focus|cannot escape)",
            "2.2.2": r"\b(?:unpausable|cannot pause|auto.scrolling)",
            "2.4.3": r"\b(?:tab order|focus order|focus (?:jump|lost|reset)|loses focus)",
            "2.4.7": r"\b(?:focus visible|focus indicator|visible focus|focus ring)",
            "2.5.3": r"\b(?:label in name|accessible name mismatch)",
            "4.1.2": r"\b(?:aria.label|accessible name|accessible role|unlabeled|unlabelled|accessibility tree|ax tree|ax api)",
            "4.1.3": r"\b(?:aria.live|live region|status message|not announced|silent (?:prompt|update)|announce (?:completion|status))"}
RELEVANT = r"\b(?:accessibility|a11y|vpat|assistive technology|aria[- ]|at-spi|ax tree|wcag|keyboard navigation|focus trap|keyboard trap|reduced motion|high contrast|low contrast|cursor tracking|keyboard operab|screenreader)"
STATES = ("OPEN", "BOT_SWEPT", "UNRESOLVED_CLOSED", "DUPLICATE", "FIX_CLAIMED", "UNKNOWN")
UTC = dt.timezone.utc


class Unavailable(Exception):
    pass


def request(endpoint, **params):
    """gh is shipped on GitHub hosted Ubuntu runners. Never emit API responses on failure."""
    cmd = ["gh", "api", "-X", "GET", endpoint]
    for key, val in params.items():
        cmd.extend(["-f", f"{key}={val}"])
    for attempt in range(2):
        try:
            p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=75)
            if p.returncode == 0:
                return json.loads(p.stdout)
            if re.search(rb"rate limit|HTTP 429|HTTP 403", p.stderr, re.I):
                raise Unavailable("rate limited or restricted")
        except (subprocess.TimeoutExpired, ValueError, OSError):
            pass
        if not attempt:
            time.sleep(2)
    raise Unavailable("unavailable")


def timestamp(value):
    if not value:
        return None
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def earlier(value, seconds):
    return timestamp((dt.datetime.fromisoformat(value.replace("Z", "+00:00")) -
                      dt.timedelta(seconds=seconds)).isoformat())


def matches(patterns, text):
    return [k for k, pat in patterns.items() if re.search(pat, text, re.I)]


def candidate(repo, item):
    n = item.get("number")
    if type(n) != int or n <= 0 or "pull_request" in item or item.get("repository_url") != "https://api.github.com/repos/" + repo:
        return
    labels = [l["name"].lower() for l in item.get("labels", [])]
    tags = sorted(set(labels).intersection(("a11y", "area:a11y", "accessibility", "vpat")))
    title = item.get("title", "")
    body = (item.get("body") or "")[:12000]
    text = title + "\n" + body
    if not (tags or re.search(RELEVANT, text, re.I) or matches(AT, text)):
        return
    if re.search(r"^\s*\[?(feature|enhancement|meta|question)\b", title, re.I):
        return
    focus = title + " " + " ".join(labels)
    platforms = matches(PLATFORMS, focus) or matches(PLATFORMS, body)
    surfaces = matches(SURFACES, focus) or matches(SURFACES, body)
    reason = item.get("state_reason")
    return dict(repo=repo, product=REPOS[repo], number=n, url=f"https://github.com/{repo}/issues/{n}",
                platforms=platforms or ["Unknown"], surfaces=surfaces or ["Unknown"],
                technologies=matches(AT, text), criteria=matches(CRITERIA, text),
                section508=["502.3.12"] if re.search(r"cursor tracking|focus cursor", text, re.I) else [],
                severity="Unassessed", labels=tags, audit_state="UNREVIEWED",
                state="OPEN" if item["state"] == "open" else "UNKNOWN",
                reason=reason if reason in ("completed","not_planned","duplicate","reopened") else None,
                updated_at=timestamp(item["updated_at"]), closed_at=timestamp(item.get("closed_at")),
                created_at=timestamp(item["created_at"]), timeline="pending" if item["state"] == "closed" else "not required",
                regression_signal=bool(re.search(r"\bregression\b", title, re.I)))


def search(repo, name, start, stop, pages, per_page, fetch=request):
    q = f"repo:{repo} is:issue {QUERIES[name]} updated:{start}..{stop}"
    records, total = [], 0
    for page in range(1, pages + 1):
        result = fetch("search/issues", q=q, sort="updated", order="desc", per_page=per_page, page=page)
        if result.get("incomplete_results"):
            raise Unavailable("incomplete search")
        total = result["total_count"]
        batch = result["items"]
        for raw in batch:
            issue = candidate(repo, raw)
            if issue:
                records.append(issue)
        if page * per_page >= total:
            return records, None
        if not batch:
            raise Unavailable("pagination gap")
        cutoff = timestamp(batch[-1]["updated_at"])
    # Include the boundary second on the next pull to avoid silently skipping ties.
    if cutoff == stop:
        raise Unavailable("timestamp collision")
    return records, cutoff


def timeline(repo, number, fetch=request):
    events = []
    for page in (1, 2, 3):
        batch = fetch(f"repos/{repo}/issues/{number}/timeline", per_page=100, page=page)
        events.extend(batch)
        if len(batch) < 100:
            return events
    raise Unavailable("timeline truncated")


def classify(issue, events):
    """Only the most recent closure cycle is relevant. GitHub state never verifies remediation."""
    result = dict(issue, timeline="checked", state="UNKNOWN", bot=False, linked_code=False,
                  release_signal=False, parent=None)
    last_reopen = max((idx for idx,e in enumerate(events) if e.get("event") == "reopened"), default=-1)
    cycle = events[last_reopen + 1:]
    closures = [e for e in cycle if e.get("event") == "closed"]
    if not closures:
        result["timeline"] = "closure missing"
        return result
    closed = closures[-1]
    actor = closed.get("actor") or {}
    bot = actor.get("type") == "Bot" or actor.get("login", "").endswith("[bot]")
    result["bot"] = bot
    result["linked_code"] = bool(closed.get("commit_id"))
    stale, fix = False, False
    for event in cycle:
        kind = event.get("event")
        if kind == "cross-referenced":
            target = ((event.get("source") or {}).get("issue") or {})
            if (target.get("pull_request") or {}).get("merged_at"):
                result["linked_code"] = True
        if kind != "commented":
            continue
        body = event.get("body") or ""
        who = event.get("user") or {}
        if who.get("type") == "Bot" or who.get("login","").endswith("[bot]"):
            stale |= bool(re.search(r"\bstale\b|inactiv|no (?:recent )?activity",body,re.I))
        if event.get("author_association") in ("MEMBER", "OWNER", "COLLABORATOR"):
            match = re.search(r"\bduplicate of\s+(?:#|https://github.com/"+re.escape(issue["repo"])+r"/issues/)(\d{1,10})\b", body, re.I)
            if match:
                result["parent"] = int(match.group(1))
            fix |= bool(re.search(r"\b(?:this (?:was|is|has been) fixed|fixed in|resolved in)\b", body, re.I))
            result["release_signal"] |= bool(re.search(r"\b(?:released|shipped|fixed in)\s+(?:in )?v?\d+\.\d+", body,re.I))
    if issue["reason"] == "duplicate" or result["parent"]:
        result["state"] = "DUPLICATE"
    elif fix or closed.get("commit_id"):
        result["state"] = "FIX_CLAIMED"
    elif bot and stale and not result["linked_code"]:
        result["state"] = "BOT_SWEPT"
    elif not bot and actor and issue["reason"] == "not_planned" and not result["linked_code"]:
        result["state"] = "UNRESOLVED_CLOSED"
    return result


def inspect(issue, fetch=request):
    try:
        return classify(issue, timeline(issue["repo"],issue["number"],fetch))
    except Unavailable:
        return dict(issue, timeline="unavailable")


def duplicate_root(issue, index):
    seen = set()
    current = issue
    while current.get("state") == "DUPLICATE":
        key = (current["repo"], current["number"])
        if key in seen:
            return "cycle"
        seen.add(key)
        current = index.get((current["repo"], current.get("parent")))
        if not current:
            return "parent outside sample"
    return current["state"]


def key(row):
    return row["repo"],row["number"]


def inspect_batch(index, limit):
    pending = [x for x in index.values() if x["timeline"] in ("pending","unavailable")]
    pending.sort(key=lambda x:(x["timeline"] != "pending", x["updated_at"]))
    with ThreadPoolExecutor(3) as pool:
        for row in pool.map(inspect,pending[:limit]):
            index[key(row)] = row
    for row in index.values():
        if row["state"] == "DUPLICATE":
            row["parent_state"] = duplicate_root(row,index)

EARLIEST = "2008-01-01T00:00:00Z"


def change(previous, current):
    old = {key(i): i for i in previous}
    result = {"first_seen": [], "newly_closed": [], "reopened": [], "regression_signals": []}
    for row in current:
        past = old.get(key(row))
        url = row["url"]
        if not past:
            result["first_seen"].append(url)
        elif row["state"] == "OPEN" and past["state"] != "OPEN":
            result["reopened"].append(url)
        elif row["state"] != "OPEN" and past["state"] == "OPEN":
            result["newly_closed"].append(url)
        if row["regression_signal"] and not (past and past["regression_signal"]):
            result["regression_signals"].append(url)
    return result


def scan(repo, name, cursor, now, size, fetch=request):
    """Use a separate high-water mark and older backlog for every search stream."""
    head = cursor.get("through")
    older = cursor.get("before")
    if not head:
        batch, older = search(repo,name,EARLIEST,now,1,size,fetch)
        return batch, {"through":now, "before":older}
    start = earlier(head, 3600)
    end = cursor.get("resume") or now
    entries, resume = search(repo,name,start,end,1,size,fetch)
    new = dict(cursor)
    if resume:
        new.update(resume=resume,target=cursor.get("target") or now)
    else:
        new = {"through":cursor.get("target") or now, "before":older}
    if older:
        more, cutoff = search(repo,name,EARLIEST,older,1,size,fetch)
        entries.extend(more)
        new["before"] = cutoff
    return entries, new


def bundle(now, old, index, cursors, failed):
    rows = sorted(index.values(),key=key)
    sources = []
    for repo, product in REPOS.items():
        data = cursors[repo]
        gaps = sorted(set(QUERIES) - set(data) | set(failed.get(repo,[])))
        status = "partial" if gaps or any(x.get("resume") or x.get("before") for x in data.values()) else "searched"
        if len(gaps)==len(QUERIES):
            status = "unavailable"
        sources.append(dict(repo=repo,product=product,status=status,streams=data,failed=gaps))
    return {"schema":1, "checked_at":now, "sources":sources, "issues":rows,
            "delta":change(old.get("issues",[]),rows)}


def run(old, size=50, limit=45, fetch=request):
    now = timestamp(dt.datetime.now(UTC).isoformat())
    index = {key(i):i for i in old.get("issues", [])}
    cursors = {r:{} for r in REPOS}
    for source in old.get("sources", []):
        if source["repo"] in REPOS:
            cursors[source["repo"]] = source["streams"].copy()
    failed = {r:[] for r in REPOS}
    for name in QUERIES:
        for repo in REPOS:
            try:
                rows, cursor = scan(repo, name, cursors[repo].get(name,{}), now, size, fetch)
            except Unavailable as error:
                print(repo, name, str(error), flush=True)
                failed[repo].append(name)
                continue
            for row in rows:
                prev = index.get(key(row))
                if not prev or row["updated_at"] > prev["updated_at"]:
                    index[key(row)] = row
            cursors[repo][name] = cursor
    if all(len(x)==len(QUERIES) for x in failed.values()):
        raise Unavailable("all searches failed, original files retained")
    inspect_batch(index, limit)
    return bundle(now, old, index, cursors, failed)


def render(state):
    rows = state["issues"]
    count = Counter(i["state"] for i in rows)
    lines = ["# Public accessibility issue watch", "",
             "Checked " + state["checked_at"] + " UTC. This is a sample of public reports awaiting review. An issue may be unrelated or obsolete. No audit findings or confirmed fixes are inferred.", "",
             "## Source coverage", "",
             "| Product | Search status | Issues observed | Open | Bot closure signals | Manual unresolved | Other closed |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for src in state["sources"]:
        repo = src["repo"]
        group = [i for i in rows if i["repo"]==repo]
        counts = Counter(x["state"] for x in group)
        other = sum(counts[k] for k in ("UNKNOWN","FIX_CLAIMED","DUPLICATE"))
        status = src["status"] + (", failed streams " + ", ".join(src["failed"]) if src["failed"] else "")
        lines.append(f'| [{src["product"]}](https://github.com/{repo}/issues) | {status} | {len(group)} | {counts["OPEN"]} | {counts["BOT_SWEPT"]} | {counts["UNRESOLVED_CLOSED"]} | {other} |')
    lines += ["", "Partial means backfill or a search stream is incomplete. Records are last observed values. Unavailable searches retain older observations. Counts are unique vendor issues, including duplicates, and cannot estimate prevalence. These products have distinct scopes from vendors’ consumer chat applications.", "",
              "## Changes since the previous capture", "",
              "First seen includes historical backfill. A regression signal is a keyword in a title and requires investigation.", ""]
    for key_name, urls in state["delta"].items():
        lines.append("- " + key_name.replace("_"," ").capitalize() + " · " + str(len(urls)))
    lines += ["", "## Platform and criterion candidates", "",
              "A report can mention several systems or checks. These rows overlap. Do not sum them to count unique issues. Unknown indicates insufficient evidence.", "",
              "| Platform | Potential WCAG criterion | Open | Closed without established fix |", "| --- | --- | ---: | ---: |"]
    matrix = Counter((p,c,i["state"]=="OPEN") for i in rows for p in i["platforms"] for c in i["criteria"] or ["Unknown"])
    for p,c in sorted({(p,c) for p,c,_ in matrix}):
        lines.append(f"| {p} | {c} | {matrix[p,c,True]} | {matrix[p,c,False]} |")
    lines += ["", "## Closure watchlist", "",
              "BOT_SWEPT requires a bot closure and inactivity evidence. UNRESOLVED_CLOSED indicates a manual not-planned closure without detected linked code. FIX_CLAIMED still requires retesting. UNKNOWN covers ambiguous, pending and inaccessible timelines. A duplicate follows its parent when available.", ""]
    for opening in (False,True):
        group = [r for r in rows if (r["state"]=="OPEN")==opening]
        if opening:
            lines += ["## Open reports", ""]
        if not group:
            lines += ["No observed records in this group.", ""]
            continue
        lines += ["| Vendor issue | State | Platform and surface | Assistive technology | Candidate WCAG | Severity | Last update | Closure date | Evidence |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for r in group:
            join = lambda seq: ", ".join(seq) or "Unknown"
            note = r["timeline"]
            if r.get("linked_code"):
                note += ", linked code"
            if r.get("release_signal"):
                note += ", release signal"
            if r.get("parent"):
                note += f', [parent #{r["parent"]}](https://github.com/{r["repo"]}/issues/{r["parent"]}) · {r["parent_state"]}'
            lines.append(f'| [{r["product"]} #{r["number"]}]({r["url"]}) | {r["state"]} | {join(r["platforms"])} · {join(r["surfaces"])} | {join(r["technologies"])} | {join(r["criteria"])} | {r["severity"]} | {r["updated_at"][:10]} | {(r["closed_at"] or "—")[:10]} | {note} |')
        lines.append("")
    lines += ["## Method", "", "Search public GitHub issues by accessibility label or keyword. Exclude pull requests and explicit feature, meta or question prefixes. Infer possible platforms, technologies and criteria from limited text. Human review is required to establish scope, severity and conformance. Closed issues are inspected in bounded batches. No private submissions, user names, issue text or comments are reproduced.", "",
              "[Machine-readable observations and search cursors](a11y_audit_state.json)", ""]
    return "\n".join(lines)


def save(state, out):
    out.mkdir(exist_ok=True, parents=True)
    files = {"A11Y_TRACKER.md":render(state),
             "a11y_audit_state.json":json.dumps(state,indent=2,sort_keys=True)+"\n"}
    with tempfile.TemporaryDirectory(dir=out) as work:
        for name, data in files.items():
            (Path(work)/name).write_text(data,encoding="utf-8")
        for name in files:
            os.replace(Path(work)/name, out/name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path("generated"))
    parser.add_argument("--size",type=int,default=50,choices=range(5,101))
    parser.add_argument("--timelines",type=int,default=45,choices=range(0,101))
    args=parser.parse_args()
    state_path=args.out/"a11y_audit_state.json"
    previous=json.loads(state_path.read_text()) if state_path.exists() else {}
    if previous and previous.get("schema") != 1:
        raise ValueError("Unsupported snapshot schema")
    state=run(previous,args.size,args.timelines)
    save(state,args.out)
    print(len(state["issues"]),"observations")
    if any(s["failed"] for s in state["sources"]):
        print("::warning::Partial source outage. Previous observations retained.")


if __name__=="__main__":
    main()
