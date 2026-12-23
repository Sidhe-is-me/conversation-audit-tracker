"""Collect vendor report versions without replacing auditor-reviewed baselines."""
import argparse
import concurrent.futures
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path("evidence-vendor")
MS = "https://cela-aat-acr-landing-prod-afd-cndxcghsfzcrfbfe.b01.azurefd.net"
GOOGLE = "https://accessibility.google/accessibility-conformance-reports/"
INDEXES = {
    "Claude": "https://trust.anthropic.com/resources",
    "ChatGPT": "https://trust.openai.com/",
    "Perplexity": "https://trust.perplexity.ai/resources",
    "Grok": "https://x.ai/news/grok-business",
}
RATING = r"(?:Partially Supports|Does [Nn]ot Support|Supports|Not Applicable|Not Evaluated)"
LIMIT = 20_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_json(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


class RefuseRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Source redirect requires review")


def read(url, payload=None):
    req = Request(url, data=json.dumps(payload).encode() if payload else None,
                  headers={"Content-Type": "application/json"} if payload else {})
    with build_opener(RefuseRedirect()).open(req, timeout=20) as response:
        data = response.read(LIMIT + 1)
    require(0 < len(data) <= LIMIT, "Unexpected size")
    return data


def validate_file_url(url):
    u = urlsplit(url)
    require(u.scheme == "https" and not u.query and not u.fragment and
            re.fullmatch(r"/[\w./%-]+", u.path) and ".." not in u.path, "Unsafe report URL")
    if u.netloc == "services.google.com":
        require(u.path.endswith(".pdf") and "gemini" in u.path.lower(), "Wrong PDF")
        return "Gemini"
    require(u.netloc == urlsplit(MS).netloc and u.path.startswith("/api/file/")
            and u.path.endswith(".docx") and "copilot" in u.path.lower(), "Wrong DOCX")
    return "Microsoft Copilot"


def parse_document(data, platform):
    """Extract private candidates only. Never publish arbitrary document text."""
    claims = []
    if platform == "Gemini":
        require(data.startswith(b"%PDF-"), "Invalid PDF")
        if not shutil.which("pdftotext"):
            return {"parse": "needs pdftotext", "claims": []}
        text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=data,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              check=True, timeout=40).stdout.decode()
        header = text.partition("\f")[0]
        for page, chunk in enumerate(text.split("\f"), 1):
            for line in chunk.splitlines():
                match = re.search(r"^\s*([1-4]\.\d+\.\d+)\b.*?Web:\s*(" + RATING + r")\b", line)
                if match:
                    claims.append(dict(criterion=match[1], rating=match[2],
                                       locator="p. " + str(page), remarks=line[match.end():].strip()))
    else:
        with ZipFile(io.BytesIO(data)) as archive:
            require(archive.getinfo("word/document.xml").file_size < LIMIT, "Oversized XML")
            xml = archive.read("word/document.xml")
        require(b"<!DOCTYPE" not in xml and b"<!ENTITY" not in xml, "Unexpected XML")
        root = ET.fromstring(xml)
        header = "".join(root.itertext())[:2500]
        for i, table in enumerate(root.findall(".//{*}tbl"), 1):
            for j, row in enumerate(table.findall("./{*}tr"), 1):
                cells = ["".join(c.itertext()).strip() for c in row.findall("./{*}tc")]
                if len(cells) < 3:
                    continue
                criterion = re.match(r"(\d+(?:\.\d+)+)\b", cells[0])
                rating = re.fullmatch(r"(?:Web:\s*)?(" + RATING + r")", cells[1])
                if criterion and rating:
                    claims.append(dict(criterion=criterion[1], rating=rating[1],
                                       locator=f"Table {i} row {j}", remarks=cells[2]))
    day = re.search(r"Report Date:\s*([A-Z][a-z]+ \d{1,2}, \d{4})", header)
    vpat = re.search(r"VPAT®? Version\s+([\w.]+)", header)
    return dict(parse="partial extraction for review", claims=claims,
                dated=datetime.strptime(day[1], "%B %d, %Y").date().isoformat() if day else None,
                vpat=vpat[1] if vpat else None)


def reviewed():
    js = """import {aiReports} from './lib/acr-ai.js';
    import {otherReports} from './lib/acr-other.js';
    console.log(JSON.stringify([...aiReports,...otherReports]))"""
    reports = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", js]))
    allowed = ("platform", "edition", "product", "title", "url", "dated", "status", "note", "sha256", "announced")
    output = []
    for item in reports:
        row = {key: item.get(key) for key in allowed}
        row["url"] = item["url"].split("?")[0]
        row["note"] = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]+", "Google" if row["platform"] == "Gemini" else "vendor", row["note"])
        row["surface"] = next((x for x in ("web and mobile", "web", "desktop", "android", "ios", "cli", "admin console")
                               if x in row["product"].lower()), "unspecified")
        row["standard"] = None
        row.update(reviewedOn="2026-12-22", vpat=None, build=None, environment=None, flags=None)
        row["rows"] = {}
        if item["rows"]:
            data = Path(item["path"]).read_bytes()
            require(item["status"] == "published" and digest(data) == row["sha256"], "Unverified baseline")
            source = validate_file_url(item["url"])
            require(source == row["platform"], "Source mismatch")
            extraction = parse_document(data, source)
            row["standard"] = "WCAG 2.1" if source == "Gemini" else "WCAG 2.2"
            row["vpat"] = "2.5Rev" if source == "Gemini" else "2.5"
            if source == "Gemini":
                row["environment"] = "Chrome, NVDA, Workspace web integration"
            else:
                row["build"] = "Continuous release"
            if extraction.get("dated"):
                require(extraction["dated"] == row["dated"], "Report date changed")
            for key, claim in item["rows"].items():
                require(re.fullmatch(RATING, claim["rating"]), "Unknown rating")
                matching = [c for c in extraction["claims"]
                            if c["criterion"] == key and c["rating"].casefold() == claim["rating"].casefold()]
                if extraction["claims"]:
                    require(matching, "Rating disagrees with vendor file or missing at " + key)
                row["rows"][key] = dict(rating=claim["rating"], remarks=claim["remarks"],
                                        sourceRating=matching[0]["rating"] if matching else None,
                                        locator=matching[0]["locator"] if matching else "Criterion " + key)
        output.append(row)
    return output


def microsoft():
    query = dict(searchTerm="Copilot", pageIndex=0, perPageCount=100, sortColumn="", sortDirection="",
                 onlyReturnProductSuites=False, hasACRDestinationGlobal=True,
                 hasACRDestinationFrance=False, hasACRDestinationItaly=False,
                 hasACRDestinationLinkedInGlobal=False, hasACRDestinationLinkedInFrance=False,
                 hasACRDestinationLinkedInItaly=False, platformFilters=[], productCategoryFilters=[])
    files = set()
    for page_index in range(12):
        query["pageIndex"] = page_index
        page = json.loads(read(MS + "/api/dashboard/searchProducts", query))
        for item in page["products"]:
            name = item["name"]
            if not re.fullmatch(r"Microsoft (?:365 )?Copilot(?: (?:for Government|GCC|GCC High|DoD))?", name):
                continue
            if item["platform"] != "Web":
                continue
            for report in item["reports"]:
                if report["name"] in ("EN 301 549", "WCAG 2.0/2.1", "WCAG 2.2", "Section 508"):
                    files.add(report["downloadURI"].replace(" ", "%20"))
        if (page_index + 1) * 100 >= page["totalProductCount"]:
            break
    else:
        raise ValueError("Catalog truncated")
    return files


def discover(platform):
    if platform == "Microsoft Copilot":
        return microsoft()
    if platform == "Gemini":
        html = read(GOOGLE).decode()
        return set(re.findall(r"https://services\.google\.com/[\w./%-]*gemini[\w./%-]*\.pdf", html, re.I))
    html = read(INDEXES[platform]).decode()
    markers = sorted(set(re.findall(r"(?i)\b(?:vpat|accessibility conformance report|accessibility report)\b", html)))
    return "listing requires review" if markers else "no public report detected"


def check(platform, known, pinned):
    status = {"platform": platform, "status": "unavailable", "checkedAt": now()}
    downloads = []
    try:
        result = discover(platform)
        if isinstance(result, str):
            status["status"] = result
            return status, downloads
        require(result and len(result) <= 40, "Missing or overly broad catalog")
        status["status"] = "checked"
        status["catalogCount"] = len(result)
        for url in sorted(result):
            require(validate_file_url(url) == platform, "Source mismatch")
            content = read(url)
            if platform == "Gemini":
                require(content.startswith(b"%PDF-"), "Invalid PDF")
            else:
                with ZipFile(io.BytesIO(content)) as doc:
                    require("word/document.xml" in doc.namelist(), "Invalid DOCX")
            downloads.append((url, content))
        status["matchedDocuments"] = sorted(digest(data) for _, data in downloads if digest(data) in pinned)
        if not pinned.issubset(status["matchedDocuments"]):
            status["status"] = "baseline absent or revised"
        if any((url, digest(data)) not in known for url, data in downloads):
            status["status"] = "changed or new report requires review"
    except Exception as error:
        status["status"] = "unavailable"
        status["error"] = type(error).__name__
    return status, downloads


def save(records, url, content, when, root=ROOT):
    platform = validate_file_url(url)
    sha = digest(content)
    if any(r["sha256"] == sha and r["url"] == url for r in records):
        return
    previous = [r for r in records if r["url"] == url]
    path = root / "pending" / (sha + Path(urlsplit(url).path).suffix)
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        path.write_bytes(content)
    require(digest(path.read_bytes()) == sha, "Archive conflict")
    record = dict(url=url, path=str(path), sha256=sha, retrievedAt=when, platform=platform,
                  review="Pending scope and criterion review",
                  previousAtUrl=previous[-1]["sha256"] if previous else None)
    try:
        parsed = parse_document(content, platform)
        write_json(path.with_suffix(".json"), parsed)
        record.update(dated=parsed.get("dated"), vpat=parsed.get("vpat"), parse=parsed["parse"])
    except Exception:
        record["parse"] = "manual extraction required"
    records.append(record)


def catalog_file(r):
    platform = validate_file_url(r["url"])
    details = {
        "google_gemini_desktop_vpat.pdf": ("Google Education – Gemini", "2025-12", "International", "2.5"),
        "google_gemini_in_workspace_vpat.pdf": ("Gemini in Workspace", "2025-10-08", "International", "2.5Rev"),
        "Microsoft-Copilot.Web.EN.docx": ("Microsoft Copilot", "2026-10-06", "EN 301 549", "2.5"),
        "Microsoft-Copilot.Web.REVISEDSECTION508.docx": ("Microsoft Copilot", "2026-10-06", "Revised Section 508", "2.5"),
        "Microsoft-Copilot.Web.WCAG.docx": ("Microsoft Copilot", "2026-10-06", "WCAG 2.1", "2.4Rev"),
        "Microsoft-Copilot.Web.WCAG_22.docx": ("Microsoft Copilot", "2026-10-06", "WCAG 2.2", "2.5"),
    }
    title, date, standard, vpat = details[Path(r["path"]).name]
    return dict(platform=platform, url=r["url"], sha256=r["sha256"], product=title, dated=date,
                surface="web", standard=standard, vpat=vpat, edition="education" if "Education" in title else "commercial")


def latest(records, scope):
    """Only choose within an exact reviewed scope. Never break date ties by download order."""
    subset = [r for r in records if r.get("status") == "published" and r.get("dated")
              and all(r.get(key) == scope[key] for key in ("platform", "edition", "product", "surface", "standard"))]
    if not subset:
        return None
    date = max(r["dated"] for r in subset)
    matches = {r["sha256"]: r for r in subset if r["dated"] == date}
    return next(iter(matches.values())) if len(matches) == 1 else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", action="store_true")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    path = Path("public-acr.json") if args.public else ROOT / "public-acr.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    if args.public:
        reports = old["reports"]
        files = old["documents"]
    else:
        manifest = ROOT / "manifest.json"
        records = json.loads(manifest.read_text())
        for record in records:
            require(digest(Path(record["path"]).read_bytes()) == record["sha256"], "Archive mismatch")
        reports = reviewed()
        files = [catalog_file(r) for r in records if "review" not in r]
        for row in reports:
            if row["rows"]:
                require(latest(reports, row) == row, "Ambiguous reviewed scope")
        print("Verified", len(records), "archived reports")
    known = {(r["url"], r["sha256"]) for r in files}
    checks = old.get("checks", [])
    if not args.offline:
        platforms = sorted({r["platform"] for r in reports})
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            results = list(pool.map(lambda p: check(p, known, {
                r["sha256"] for r in reports if r["rows"] and r["platform"] == p
            }), platforms))
        checks = []
        for status, downloads in results:
            checks.append(status)
            print(status["platform"], status["status"])
            if not args.public:
                for url, content in downloads:
                    save(records, url, content, status["checkedAt"])
        if not args.public:
            write_json(manifest, records)
    out = dict(schema=1, reports=reports, documents=files, checks=checks)
    write_json(path, out)
    print(len(reports), "scopes,", sum(len(r["rows"]) for r in reports), "reviewed criterion rows")


if __name__ == "__main__":
    main()
