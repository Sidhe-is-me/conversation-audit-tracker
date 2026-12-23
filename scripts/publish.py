"""Build public tables from reviewed claims and public issue metadata only."""
import json
import re
from collections import Counter
from pathlib import Path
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


def build(root=ROOT):
    def read(name):
        return json.loads((root/name).read_text())
    seed, acr, state = map(read, ["seed.json","public-acr.json","a11y_audit_state.json"])
    issues = [project(i) for i in state["issues"]]
    check(len({i["url"] for i in issues}) == len(issues))
    reports = acr["reports"]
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
            verdict=compare(r,issues,code)
            checks.append([name,cell(v["rating"]),cell(v["remarks"]),verdict])
            claims.append(dict(product=r["product"],edition=r["edition"],criterion=code,rating=v["rating"],status=verdict,source=r["url"]))
        sections.extend(["## "+title,table(["Criterion","Vendor claim","Source location or remarks","Comparison"],checks)])
    report=["# Accessibility conformance reports and evidence gaps",
        "The table separates commercial and government coverage. A listing establishes availability only. A checked report may cover one interface or edition. Dates refer to reports where known.",
        "## Last discovery attempts",
        "These checks describe the current retrieval attempt. Reviewed claims below stay pinned until a human reviews any replacement. An inaccessible source says nothing about whether a report exists.",
        table(["Vendor","Checked UTC","Source check"],[[cell(x["platform"]),cell(x["checkedAt"]),cell(x["status"])] for x in acr.get("checks",[])]),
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
    home=["# Conversation Audit · Public evidence",
          "Use this index to check vendor statements, public issue histories and known limitations. **Keep personal information, transcripts and private receipts out of GitHub.**",
          "## What the sources cover",
          f"The catalog contains {len(claims)} vendor criterion rows across {len(sections)//2} mapped reports. The issue index contains {len(issues)} public GitHub records. One issue may describe several barriers. Counts measure sampled tickets, not people or verified failures.",
          "- [Commercial and government reports, coverage gaps and vendor claims](VPAT_GAP_TRACKER.md)\n- [Accessibility issues, source links and closure history](A11Y_TRACKER.md)\n- [Vendor disclosures and possible harms](HARMS.md)\n- [Machine-readable catalog](catalog.json) · [Daily workflow](.github/workflows/daily.yml) · [Method and recovery](METHOD.md)",
          "## Public issue sample",
          "Collection time in UTC · "+stamp,
          table(["Project","Indexed","Open","Bot closures","Unresolved manual closures","Unknown"],summary),
          "The index also retains duplicates and claimed fixes separately. A closed ticket does not establish remediation. Check the source table for sampling limits and date coverage. Only the designated auditor verifies a fix."]
    out={"schema":1,"checked_at":stamp,"items":seed["items"],"harms":seed["harms"],"claims":claims,"issues":issues}
    files={"catalog.json":json.dumps(out,indent=2,ensure_ascii=False),"README.md":"\n\n".join(home),
           "VPAT_GAP_TRACKER.md":"\n\n".join(report),"HARMS.md":"\n\n".join(catalog)}
    for path,data in files.items():
        check(len(data.encode())<=4900000 and not re.search(r'(?i)\b(?:ghp_|github_pat_|bearer )|#status/|[\w.+-]+@[\w.-]+\.[a-z]+',data))
        (root/path).write_text(data+"\n")


if __name__=="__main__":
    build()
