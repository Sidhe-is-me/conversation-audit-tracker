# How to read the evidence

The daily job checks official report listings and reads public GitHub issue metadata. It does not read submissions or write to vendor repositories. It runs on main at 11:43 UTC and can be started manually under Actions. Each release is a versioned Git commit. The history of each file records previous captures.

## What the numbers mean

The unit of observation is a repository and issue number. Search labels and keywords can miss reports or admit unrelated ones. Coverage is incremental. Older issues may first enter during backfill. An issue can affect several platforms. Duplicate candidates and vendor closures remain visible. A bot closure is a timeline signal requiring review. It cannot prove a failure persisted or that a vendor intended to conceal it.

A vendor row is a transcription for the named product and edition. The product directory can contain multiple surfaces for one brand. No public row means unavailable, outside scope or awaiting review. It never means zero defects. The comparison treats missing release or platform evidence as unresolved. A search finding does not change a vendor rating. Governance examples are prompts for independent investigation.

## Operating the job

1. Inspect the [workflow runs](../../actions/workflows/daily.yml) and the source status tables. A completed run can have partial coverage. Treat an unavailable source as stale.
2. To reproduce from a checkout, use Python 3.11 or later. Run `python3 -B -m unittest discover -s scripts` and `python3 -B scripts/publish.py`. The tests use fixtures. These commands render pinned source data without live requests.
3. To refresh, run `python3 -B scripts/refresh-acr.py --public` and `python3 -B scripts/defects.py --out .` with GitHub CLI authenticated for public reads, then render again. Review the diff. Only the listed output files are staged by automation.
4. A new document digest requires a scope and locator review. Preserve the prior claim until review. For an invalid release disable the job, restore the last approved data files in a corrective commit, run tests, then manually rerun before resuming. Never use a forced push.

## Corrections

Reference the public repository, issue number, product version, report locator and conflicting evidence. Avoid personal or confidential data. A disputed entry requires human review. A change in a ticket's status cannot certify remediation. Only the designated auditor can approve scoped resolution.

A separate read-only check runs at 18:17 UTC. It fails if an inventory is missing or a collection timestamp is over 30 hours old. A timely check can still report individual vendor outages. See the Actions warnings and the source status table. The date of an attempt is distinct from the publication date of a report.
