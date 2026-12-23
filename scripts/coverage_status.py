"""Keep collection attempts separate from evidence dates and cursor completeness."""
from collections import Counter
from datetime import datetime, timezone


def snapshot(acr, state, prior=(), failures=(), now=None):
    old = {r['name']: r for r in prior}
    result = []
    failed_at = now or datetime.now(timezone.utc).isoformat(timespec="seconds")

    def track(kind, name, stamp, status, count, ok, detail):
        previous = old.get(name, {})
        good = previous.get("lastGood")
        if kind in failures:
            good = stamp if ok else good
            status, stamp, ok = "collector failed", failed_at, False
        elif stamp == previous.get("capture") and previous.get("status") == "collector failed":
            # Rendering again from a restored snapshot is not another collection.
            result.append(previous)
            return
        recovered = previous.get("recovered")
        if ok:
            if previous.get("failed"):
                recovered = stamp
            good = stamp
        result.append(dict(name=name, kind=kind, status=status, attempt=stamp, lastGood=good,
                           capture=detail, rows=count, failed=not ok,
                           lastFailure=previous.get("lastFailure") if ok else stamp, recovered=recovered))

    claims = Counter()
    for r in acr["reports"]:
        claims[r["platform"]] += len(r["rows"])
    for source in acr.get("checks", []):
        name, stamp = source["platform"], source["checkedAt"]
        track("reports", name, stamp, source["status"], claims[name],
              source["status"] != "unavailable", stamp)
    tickets = Counter(i["repo"] for i in state["issues"])
    for source in state.get("sources", []):
        stamp, name = state["checked_at"], source["repo"]
        status = source["status"]
        if source["failed"]:
            status += " · failed searches " + ", ".join(source["failed"])
        elif status == "partial":
            status = "searches completed · older issues pending"
        track("tickets", name, stamp, status, tickets[name], not source["failed"], stamp)
    return result
