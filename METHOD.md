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

## What a comparison needs

A public issue is a lead. A vendor rating records what a supplier says about one requirement. An observation records a task someone tested. These three counts have different denominators. To reproduce a comparison, follow the report digest and locator in [catalog.json](catalog.json), then check the exact edition, interface, standard, release and test configuration. The same brand is insufficient. A continuous release with no build ID remains unmatched. A changed or missing document stays in history for review. Only a reviewed withdrawal changes the pinned status to withdrawn.

The [coverage table](VPAT_GAP_TRACKER.md) shows each retrieval attempt and the last successful retrieval where known. Failed searches retain prior records. One source can recover while another remains unavailable. Backfill describes older issues still to collect. The [collection ledger](collection.json) carries the previous outage and recovery date forward. Use Git history for older snapshots. Times describe retrieval, never the original testing date.

## Publishing a scoped observation

Only the designated auditor can approve a public observation or verify remediation. No vendor ticket or acknowledgement is required. Publishing remains disabled without an auditor-controlled verification key and a signed release. Use synthetic data and authorized test environments. Never copy a private case, transcript, receipt, contact detail, contract text or credential into this repository, including drafts, forks or pull requests. Automated checks cannot identify all sensitive text. Review the entire release before any upload.

1. Prepare an independent, public-safe JSON release offline using the [schema](scripts/observations.py) and the [fictional fixture](scripts/test_observations.py). Keep every collection, including empty lists. Use stable lowercase record IDs and ISO dates. Preserve earlier rows when appending new ones. Make corrections as dated records with a reference to the earlier record. Remove unsafe disclosures through the repository privacy response process.
2. Record each task in observations. Include who performed setup, the first blocked step, fallback, time, independence, privacy and successful control. Describe test independence, method version, exclusions and conflicting evidence. Use unknown for missing outcomes. Never import individual outcomes. Keep default and configured tests separate. Compare editions only after confirming task and release identity. The renderer displays all comparable pairs without selecting a winner.
3. Use links only where the auditor has verified the exact report digest, locator and task scope. An unlinked test remains publishable. Events preserve release, deployment, retest, verified correction and recurrence separately. A verification must refer to a passing retest on the named build. A ticket closure has no authority to verify a repair.
4. Record suspected dependencies separately from demonstrated use. Confirm or refute causation only after a versioned controlled comparison. Benchmark equivalent tasks under the same environmental conditions, data and scoring. Include integration, security, authorization, license, migration and support constraints. A better test result alone does not establish a substitute.
5. For decisions, cite a public government, military or education record and its locator. Record buyer, seller, role, date, scope and the specific action shown. An offer or listing cannot establish an order, deployment or acceptance. No private documents or analysis are accepted.
6. The auditor signs the exact UTF-8 bytes of approved.json offline using a dedicated Ed25519 signing key. Supply the detached signature as base64 in approved.sig and the public SPKI PEM in reviewer.pub. Keep the private key outside the checkout. Confirm the public key fingerprint with the auditor independently. Protect changes to the key, validator and release branch through owner review. A valid signature authenticates bytes relative to that key. It cannot prove identity without trusted key custody.
7. Run the renderer and tests locally with Python and Node.js 20 or newer. Inspect [the rendered tests](OBSERVATIONS.md) and the catalog before publishing. The daily job only reads these approvals. It cannot issue approvals.

Use the [repository issue form](../../issues/new) for public-safe corrections. Include the record ID, date, disputed field and public counterevidence. Keep each dated response and any correction linked. Do not include personal experiences or private evidence in an issue.
