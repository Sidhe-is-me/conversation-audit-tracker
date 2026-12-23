# Conversation Audit · Public evidence

## What can we check today?

| Evidence | Count | What it tells us |
| --- | --- | --- |
| Vendor ratings | 137 | One product assessed against one accessibility requirement per row |
| Government ratings | 0 | Government edition rows within the ratings above |
| Issue leads | 400 | Public tickets that may need investigation |
| Tickets without a candidate check | 265 | We cannot yet tell which requirement to investigate |
| Independent task tests | 0 | Approved reproductions with synthetic inputs |
| Ratings linked to tests | 0 | Exact report rows with an approved test for review |
| Sources with collection failures | 4 | Inspect coverage before relying on older evidence |

The missing piece is a test of the same task, product, edition, interface and release as a vendor rating. A ticket on a coding tool cannot confirm what happens on a different web app.

[Read the independent tests, release history and public records](OBSERVATIONS.md)

Use this index to check vendor statements, public issue histories and known limitations. **Keep personal information, transcripts and private receipts out of GitHub.**

## What the sources cover

The catalog contains 137 vendor criterion rows across 2 mapped reports. The issue index contains 400 public GitHub records. One issue may describe several barriers. Counts measure sampled tickets, not people or verified failures.

- [Commercial and government reports, coverage gaps and vendor claims](VPAT_GAP_TRACKER.md)
- [Accessibility issues, source links and closure history](A11Y_TRACKER.md)
- [Vendor disclosures and possible harms](HARMS.md)
- [Machine-readable catalog](catalog.json) · [Daily workflow](.github/workflows/daily.yml) · [Method and recovery](METHOD.md)

## Public issue sample

Collection time in UTC · 2026-12-23T03:44:34Z

| Project | Indexed | Open | Bot closures | Unresolved manual closures | Unknown |
| --- | --- | --- | --- | --- | --- |
| Claude Code | 163 | 63 | 0 | 0 | 100 |
| OpenAI Codex | 174 | 118 | 0 | 5 | 50 |
| Gemini CLI | 63 | 0 | 4 | 6 | 44 |

The index also retains duplicates and claimed fixes separately. A closed ticket does not establish remediation. Check the source table for sampling limits and date coverage. Only the designated auditor verifies a fix.
