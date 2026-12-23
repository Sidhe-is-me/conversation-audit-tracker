"""Build public tables from reviewed claims and public issue metadata only."""
import json
import re
from collections import Counter
from pathlib import Path
from observations import reviewed, comparison, pairs, GROUPS
from coverage_status import snapshot
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REPOS = {"anthropics/claude-code":"Claude Code","openai/codex":"OpenAI Codex",
         "google-gemini/gemini-cli":"Gemini CLI"}
STATES = {"OPEN", "BOT_SWEPT", "UNRESOLVED_CLOSED", "DUPLICATE", "UNKNOWN", "FIX_CLAIMED"}
HOSTS = set("openai.com trust.openai.com trust.anthropic.com trust.perplexity.ai services.google.com accessibility.google aka.ms x.ai www.gsa.gov www.microsoft.com www.w3.org chatgpt.com help.openai.com support.claude.com support.google.com support.microsoft.com www.perplexity.ai doi.org www.nist.gov www.oecd.org www.iso.org nvlpubs.nist.gov cela-aat-acr-landing-prod-afd-cndxcghsfzcrfbfe.b01.azurefd.net".split())


def check(ok):
    if not ok:
        raise ValueError("Public evidence validation failed")


def cell(value):
    text = str(value)
    check(not re.search(r'[<>@\r\n\x00]|(?:https?://)|\]\(', text))
    return text.replace("|", "&#124;").replace("[","&#91;").replace("]","&#93;")


def link(label, url):
    u = urlsplit(url)
    check(u.scheme == "https" and u.netloc in HOSTS and not re.search(r'[\s<>()@]|token=|signature=',url,re.I))
    return f"[{cell(label)}]({url})"


def table(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"] +
                     ["| " + " | ".join(row) + " |" for row in rows])


def project(issue):
    repo, number = issue["repo"],issue["number"]
    check(repo in REPOS and type(number) is int and number>0 and issue["state"] in STATES)
    url = f"https://github.com/{repo}/issues/{number}"
    check(issue["url"] == url and issue["product"] == REPOS[repo])
    check(set(issue["platforms"]) <= {"macOS","Windows","Linux","iOS","Android","Unknown"})
    check(set(issue["surfaces"]) <= {"CLI","Desktop","Mobile","Web","IDE","Unknown"})
    check(all(re.fullmatch(r"[1-5]\.\d+(?:\.\d+)?|50[0-9](?:\.\d+){1,2}", c) for c in issue["criteria"]))
    return {k:issue[k] for k in ("repo","number","product","url","state","platforms","surfaces","criteria")}


def compare(report, issues, criterion):
    # Unversioned public observations can only be candidates, never contrary findings.
    candidates = [i for i in issues if i["product"] == report["product"]
                  and i["surfaces"] == [report["surface"]] and criterion in i["criteria"]
                  and i["state"] not in ("DUPLICATE","FIX_CLAIMED")]
    return "Review scope and version" if candidates else "No matched evidence"


def tests_page(data):
    content = ["# Independent tests and public records",
               "Only approved reproductions using synthetic inputs appear here. A published observation can stand on its own without a vendor ticket. A matched test covers its named task only.",
               "[How to interpret the results](METHOD.md) · [Vendor ratings](VPAT_GAP_TRACKER.md)"]
    for field, heading in [("config", "Default and configured setup"), ("edition", "Commercial and government editions")]:
        matched = pairs(data["observations"], field)
        content += ["## "+heading, table(["Product","Task","First test","Second test"], [
            [cell(a["product"]),cell(a["task"]),cell(a["id"]+" · "+a["result"]),cell(b["id"]+" · "+b["result"])]
            for a,b in matched]) if matched else "Untested. No comparable pair is available."]
    names = ["Task tests", "Report links", "Release and retest history", "Component evidence",
             "Comparable task benchmarks", "Public purchases and distribution"]
    for group, title in zip(GROUPS, names):
        content.append("## "+title)
        if not data[group]:
            content.append("No approved records in this group.")
        for row in data[group]:
            content.append("### "+cell(row["id"]))
            content.append(table(["Field","Evidence"],[
                [cell(k),cell(v) if k!="source" else "[Public record]("+v+")"]
                for k,v in row.items() if k!="id"]))
    return "\n\n".join(content)


def build(root=ROOT, failures=()):
    def read(name):
        return json.loads((root/name).read_text())
    seed, acr, state = map(read, ["seed.json","public-acr.json","a11y_audit_state.json"])
    issues = [project(i) for i in state["issues"]]
    check(len({i["url"] for i in issues}) == len(issues))
    reports = acr["reports"]
    independent = reviewed(root)
    prior = read("collection.json") if (root / "collection.json").is_file() else []
    sources = snapshot(acr,state,prior,failures)
    by_platform = {x["name"]:x for x in sources}
    check(reports and issues)
    stamp=cell(state["checked_at"])
    index, sections,claims=[],[],[]
    for r in reports:
        title = cell(r["product"])
        rows=r["rows"]
        source=link(title,r["url"]) if r.get("url") else title
        index.append([source,cell(r["edition"]),cell(r.get("dated") or "Unknown"),cell(r["status"]),str(len(rows)),cell(r["note"])])
        if not rows:
            continue
        checks=[]
        for code,v in rows.items():
            rule=seed["criteria"].get(code)
            name=link(code+" "+rule["name"],rule["source"]) if rule else cell(code)
            outcome = comparison(r,issues,code,independent)
            verdict = "Linked test for review" if outcome["comparisons"] else compare(r,issues,code)
            reason = outcome["reason"]
            if outcome["comparisons"]:
                reason += " · " + ", ".join(outcome["comparisons"])
            checks.append([name,cell(v["rating"]),cell(v["locator"]),cell(v["remarks"]),cell(reason)])
            claims.append(dict(product=r["product"],edition=r["edition"],criterion=code,rating=v["rating"],
                               status=verdict,source=r["url"],surface=r["surface"],standard=r["standard"],
                               locator=v["locator"],dated=r["dated"],build=r["build"],sha256=r["sha256"],
                               name=rule["name"] if rule else code,platform=r["platform"],
                               sourceStatus=by_platform.get(r["platform"],{}).get("status","unknown"),**outcome))
        sections.extend(["## "+title,table(["Check","Vendor rating","Location","Remarks","What we can compare"],checks)])
    reasons = Counter(c["reason"] for c in claims)
    report=["# What vendors say and what we can verify",
        "An Accessibility Conformance Report (ACR) lists the vendor’s assessment of named requirements. A criterion is one requirement. For example, Keyboard (2.1.1) asks whether functionality can be operated with a keyboard, with limited exceptions. One row is one rating, even when it says a requirement does not apply.",
        "A gap here means we lack comparable evidence. It does not mean a product failed a test. Gemini CLI and Gemini in Workspace are different products. Issues for one cannot prove a problem in the other.",
        table(["Reason or review step","Vendor rows"], [[cell(k),str(v)] for k,v in reasons.items()]),
        "[Independent tests and timelines](OBSERVATIONS.md) · [Source history](collection.json)",
        "The table separates commercial and government coverage. A listing establishes availability only. A checked report may cover one interface or edition. Dates refer to reports where known.",
        "## Last discovery attempts",
        "These checks describe the current retrieval attempt. Reviewed claims below stay pinned until a human reviews any replacement. An inaccessible source says nothing about whether a report exists.",
        "The Rows column counts reviewed vendor ratings or indexed tickets retained for that source. A successful search can still leave older tickets pending. Last success refers to retrieval, not a human review.",
        table(["Source","Last attempt UTC","Result","Last success UTC","Last outage UTC","Recovered UTC","Rows"],
              [[cell(x[k] or "Unknown") for k in ("name","attempt","status","lastGood","lastFailure","recovered")]+[str(x["rows"])] for x in sources]),
        "## Coverage",table(["Product and source","Edition","Report date","Evidence status","Mapped rows","Scope and limitations"],index),
        "## Comparison limits",
        "A matching vendor name is insufficient. CLI evidence cannot establish a web or government finding. No matched evidence means the comparison lacks a matching observation. It does not establish accessibility. Ratings below come from reviewed vendor reports. There is no independent score.",
        "[Review the issue sample and source links](A11Y_TRACKER.md) · [Inspect source checks and pinned hashes](public-acr.json)"]+sections
    catalog=["# Reported barriers and possible harms",
             "Each product starts with a warning or a documented example. Wording and placement may vary. These entries describe risks. They do not establish that an individual experienced harm."]
    for product in dict.fromkeys(i["platform"] for i in seed["items"]):
        items=[x for x in seed["items"] if x["platform"]==product]
        check(items[0]["kind"]=="disclaimer")
        catalog += ["## "+cell(product),table(["Vendor disclosure","Possible impact","Source","Reviewed"],[
            [cell(i["label"]),cell(i["impact"]),link(i["source"],i["url"]),cell(i["reviewed"])] for i in items])]
    catalog += ["## Other AI governance risks","These are general scenarios for review. The source describes the risk class.",
                table(["Observation","Possible impact","Reference"],[
                    [cell(i["label"]),cell(i["impact"]),link(i["source"]+" · "+i["locator"],i["url"])] for i in seed["harms"]])]
    summary=[]
    for repo,product in REPOS.items():
        counts=Counter(i["state"] for i in issues if i["repo"]==repo)
        summary.append([product,str(sum(counts.values())) if counts else "No sample",*[str(counts[s]) if counts else "—" for s in ["OPEN","BOT_SWEPT","UNRESOLVED_CLOSED","UNKNOWN"]]])
    linked = sum(bool(c["comparisons"]) for c in claims)
    home=["# Conversation Audit · Public evidence",
          "## What can we check today?",
          table(["Evidence","Count","What it tells us"],[
              ["Vendor ratings",str(len(claims)),"One product assessed against one accessibility requirement per row"],
              ["Government ratings",str(sum(c["edition"]=="government" for c in claims)),"Government edition rows within the ratings above"],
              ["Issue leads",str(len(issues)),"Public tickets that may need investigation"],
              ["Tickets without a candidate check",str(sum(not i["criteria"] for i in issues)),"We cannot yet tell which requirement to investigate"],
              ["Independent task tests",str(len(independent["observations"])),"Approved reproductions with synthetic inputs"],
              ["Ratings linked to tests",str(linked),"Exact report rows with an approved test for review"],
              ["Sources with collection failures",str(sum(x["failed"] for x in sources)),"Inspect coverage before relying on older evidence"]]),
          "The missing piece is a test of the same task, product, edition, interface and release as a vendor rating. A ticket on a coding tool cannot confirm what happens on a different web app." if not linked else "Read each linked test within its recorded limits.",
          "[Read the independent tests, release history and public records](OBSERVATIONS.md)",
          "Use this index to check vendor statements, public issue histories and known limitations. **Keep personal information, transcripts and private receipts out of GitHub.**",
          "## What the sources cover",
          f"The catalog contains {len(claims)} vendor criterion rows across {len(sections)//2} mapped reports. The issue index contains {len(issues)} public GitHub records. One issue may describe several barriers. Counts measure sampled tickets, not people or verified failures.",
          "- [Commercial and government reports, coverage gaps and vendor claims](VPAT_GAP_TRACKER.md)\n- [Accessibility issues, source links and closure history](A11Y_TRACKER.md)\n- [Vendor disclosures and possible harms](HARMS.md)\n- [Machine-readable catalog](catalog.json) · [Daily workflow](.github/workflows/daily.yml) · [Method and recovery](METHOD.md)",
          "## Public issue sample",
          "Collection time in UTC · "+stamp,
          table(["Project","Indexed","Open","Bot closures","Unresolved manual closures","Unknown"],summary),
          "The index also retains duplicates and claimed fixes separately. A closed ticket does not establish remediation. Check the source table for sampling limits and date coverage. Only the designated auditor verifies a fix."]
    out={"schema":1,"checked_at":stamp,"items":seed["items"],"harms":seed["harms"],"claims":claims,"issues":issues,"sources":sources,"independent":independent}
    files={"catalog.json":json.dumps(out,indent=2,ensure_ascii=False),"README.md":"\n\n".join(home),
           "VPAT_GAP_TRACKER.md":"\n\n".join(report),"HARMS.md":"\n\n".join(catalog)}
    files["collection.json"]=json.dumps(sources,indent=2,ensure_ascii=False)
    files["OBSERVATIONS.md"]=tests_page(independent)
    for path,data in files.items():
        check(len(data.encode())<=4900000 and not re.search(r'(?i)\b(?:ghp_|github_pat_|bearer )|#status/|[\w.+-]+@[\w.-]+\.[a-z]+',data))
        (root/path).write_text(data+"\n")


if __name__=="__main__":
    failed = set(sys.argv[1:])
    check(failed <= {"reports","tickets"})
    build(failures=failed)
