# What vendors say and what we can verify

An Accessibility Conformance Report (ACR) lists the vendor’s assessment of named requirements. A criterion is one requirement. For example, Keyboard (2.1.1) asks whether functionality can be operated with a keyboard, with limited exceptions. One row is one rating, even when it says a requirement does not apply.

A gap here means we lack comparable evidence. It does not mean a product failed a test. Gemini CLI and Gemini in Workspace are different products. Issues for one cannot prove a problem in the other.

| Reason or review step | Vendor rows |
| --- | --- |
| No tests or issue coverage for this product | 137 |

[Independent tests and timelines](OBSERVATIONS.md) · [Source history](collection.json)

The table separates commercial and government coverage. A listing establishes availability only. A checked report may cover one interface or edition. Dates refer to reports where known.

## Last discovery attempts

These checks describe the current retrieval attempt. Reviewed claims below stay pinned until a human reviews any replacement. An inaccessible source says nothing about whether a report exists.

The Rows column counts reviewed vendor ratings or indexed tickets retained for that source. A successful search can still leave older tickets pending. Last success refers to retrieval, not a human review.

| Source | Last attempt UTC | Result | Last success UTC | Last outage UTC | Recovered UTC | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| ChatGPT | 2026-12-23T18:13:43+00:00 | unavailable | Unknown | 2026-12-23T18:13:43+00:00 | Unknown | 0 |
| Claude | 2026-12-23T18:13:43+00:00 | unavailable | Unknown | 2026-12-23T18:13:43+00:00 | Unknown | 0 |
| Gemini | 2026-12-23T18:13:43+00:00 | checked | 2026-12-23T18:13:43+00:00 | Unknown | Unknown | 50 |
| Grok | 2026-12-23T18:13:43+00:00 | unavailable | Unknown | 2026-12-23T18:13:43+00:00 | Unknown | 0 |
| Microsoft Copilot | 2026-12-23T18:13:43+00:00 | checked | 2026-12-23T18:13:43+00:00 | Unknown | Unknown | 87 |
| Perplexity | 2026-12-23T18:13:43+00:00 | unavailable | Unknown | 2026-12-23T18:13:43+00:00 | Unknown | 0 |
| anthropics/claude-code | 2026-12-23T18:13:45Z | searches completed · older issues pending | 2026-12-23T18:13:45Z | Unknown | Unknown | 311 |
| openai/codex | 2026-12-23T18:13:45Z | searches completed · older issues pending | 2026-12-23T18:13:45Z | Unknown | Unknown | 262 |
| google-gemini/gemini-cli | 2026-12-23T18:13:45Z | searched | 2026-12-23T18:13:45Z | Unknown | Unknown | 63 |

## Coverage

| Product and source | Edition | Report date | Evidence status | Mapped rows | Scope and limitations |
| --- | --- | --- | --- | --- | --- |
| [ChatGPT Enterprise and Edu · web and mobile](https://trust.openai.com/) | commercial | Unknown | request | 0 | OpenAI lists an evaluation for ChatGPT web and mobile. Request the report for the relevant client, plan and version. No public ratings confirmed. |
| [ChatGPT Gov](https://openai.com/global-affairs/introducing-chatgpt-gov/) | government | Unknown | unavailable | 0 | No public Gov-specific report located. Obtain the ACR for the agency deployment from the vendor or contracting office. |
| [Claude.ai Enterprise (web)](https://trust.anthropic.com/resources) | commercial | Unknown | listed | 0 | April 2026. Replaces the December 2025 report. Published in the Trust Center. Criterion ratings await source review. |
| [Claude Enterprise Desktop app](https://trust.anthropic.com/resources) | commercial | Unknown | listed | 0 | Assessed November 2026. WCAG 2.2 A and AA. Published in the Trust Center. Criterion ratings await source review. |
| [Claude Enterprise Android app](https://trust.anthropic.com/resources) | commercial | Unknown | listed | 0 | May 2026. Android only. Published in the Trust Center. Criterion ratings await source review. |
| [Claude Enterprise iOS app](https://trust.anthropic.com/resources) | commercial | Unknown | listed | 0 | May 2026. iOS only. Published in the Trust Center. Criterion ratings await source review. |
| [Claude Code CLI](https://trust.anthropic.com/resources) | commercial | Unknown | listed | 0 | October 2026. Command line only. WCAG 2.2 A and AA. Published in the Trust Center. Criterion ratings await source review. |
| [Claude for Government Desktop app](https://trust.anthropic.com/resources) | government | Unknown | listed | 0 | Assessed November 2026. International Edition covering WCAG 2.2 A and AA and Revised Section 508. Published in the Trust Center. Criterion ratings await source review. |
| [Claude for Government Admin Console](https://trust.anthropic.com/resources) | government | Unknown | listed | 0 | Assessed November 2026. International Edition covering WCAG 2.2 A and AA and Revised Section 508. Published in the Trust Center. Criterion ratings await source review. |
| [Claude for Government web chat](https://trust.anthropic.com/resources) | government | Unknown | unavailable | 0 | No separate government web chat ACR identified. Confirm coverage before applying a desktop, administration or commercial web report. |
| [Perplexity Enterprise Pro](https://trust.perplexity.ai/resources) | commercial | Unknown | unavailable | 0 | No matching ACR found in the public resource list. Ask for an edition-specific report. Security assessments do not establish accessibility conformance. |
| [Perplexity Enterprise Pro for Government](https://trust.perplexity.ai/resources) | government | Unknown | unavailable | 0 | No matching ACR found in the public resource list. Ask for an edition-specific report. Security assessments do not establish accessibility conformance. |
| [Gemini in Workspace · web](https://services.google.com/fh/files/misc/google_gemini_in_workspace_vpat.pdf) | commercial | 2025-10-08 | published | 50 | Workspace integration only. Confirm the tested feature and host app. Exclude standalone Gemini, Education and government deployments. WCAG 2.1 A and AA. AAA was not evaluated. |
| [Standalone Gemini · web](https://accessibility.google/accessibility-conformance-reports/) | commercial | Unknown | request | 0 | No matching standalone commercial ACR confirmed. Ask Google for the precise product and release. |
| [Gemini · government deployment](https://accessibility.google/accessibility-conformance-reports/) | government | Unknown | request | 0 | No separate government ACR verified. Ask Google to confirm coverage for the purchased service. |
| [Microsoft Copilot · web](https://cela-aat-acr-landing-prod-afd-cndxcghsfzcrfbfe.b01.azurefd.net/api/file/d/p/334f8d65-a1a3-443c-8968-e144882fe1cb/a/f3f548ff-fb20-4a10-bc29-01e07f432561/f/Microsoft%20Copilot.Web.WCAG_22.docx) | commercial | 2026-10-06 | published | 87 | Continuous web release. Confirm tenant, date and workflow. No government-specific coverage assumed. AAA rows are marked as reported. |
| [Copilot · US government cloud](https://aka.ms/AccessibilityReports) | government | Unknown | request | 0 | No deployment-specific ACR confirmed for GCC, GCC High or DoD. Ask Microsoft’s enterprise Disability Answer Desk for tenant and release coverage. |
| [Grok · commercial](https://x.ai/news/grok-business) | commercial | Unknown | unavailable | 0 | This product announcement supplies context only. Request a product-specific ACR from the vendor. |
| [Grok · US federal deployment](https://www.gsa.gov/about-gsa/newsroom/news-releases/gsa-xai-partner-to-accelerate-federal-ai-adoption-09252025) | government | Unknown | unavailable | 0 | The GSA agreement documents procurement only. Obtain an ACR for the purchased configuration. |

## Comparison limits

A matching vendor name is insufficient. CLI evidence cannot establish a web or government finding. No matched evidence means the comparison lacks a matching observation. It does not establish accessibility. Ratings below come from reviewed vendor reports. There is no independent score.

[Review the issue sample and source links](A11Y_TRACKER.md) · [Inspect source checks and pinned hashes](public-acr.json)

## Gemini in Workspace · web

| Check | Vendor rating | Location | Remarks | What we can compare |
| --- | --- | --- | --- | --- |
| [1.1.1 Non-text Content](https://www.w3.org/TR/WCAG22/#non-text-content) | Partially Supports | p. 7 | Workspace web, p. 7. | No tests or issue coverage for this product |
| [1.2.1 Audio-only and Video-only (Prerecorded)](https://www.w3.org/TR/WCAG22/#audio-only-and-video-only-prerecorded) | Not Applicable | p. 8 | Workspace web, p. 8. | No tests or issue coverage for this product |
| [1.2.2 Captions (Prerecorded)](https://www.w3.org/TR/WCAG22/#captions-prerecorded) | Not Applicable | p. 8 | Workspace web, p. 8. | No tests or issue coverage for this product |
| [1.2.3 Audio Description or Media Alternative (Prerecorded)](https://www.w3.org/TR/WCAG22/#audio-description-or-media-alternative-prerecorded) | Not Applicable | p. 9 | Workspace web, p. 9. | No tests or issue coverage for this product |
| [1.3.1 Info and Relationships](https://www.w3.org/TR/WCAG22/#info-and-relationships) | Partially Supports | p. 9 | Workspace web, p. 9. | No tests or issue coverage for this product |
| [1.3.2 Meaningful Sequence](https://www.w3.org/TR/WCAG22/#meaningful-sequence) | Partially Supports | p. 12 | Workspace web, p. 12. | No tests or issue coverage for this product |
| [1.3.3 Sensory Characteristics](https://www.w3.org/TR/WCAG22/#sensory-characteristics) | Supports | p. 13 | Workspace web, p. 13. | No tests or issue coverage for this product |
| [1.4.1 Use of Color](https://www.w3.org/TR/WCAG22/#use-of-color) | Partially Supports | p. 14 | Workspace web, p. 14. | No tests or issue coverage for this product |
| [1.4.2 Audio Control](https://www.w3.org/TR/WCAG22/#audio-control) | Supports | p. 14 | Workspace web, p. 14. | No tests or issue coverage for this product |
| [2.1.1 Keyboard](https://www.w3.org/TR/WCAG22/#keyboard) | Partially Supports | p. 15 | Workspace web, p. 15. | No tests or issue coverage for this product |
| [2.1.2 No Keyboard Trap](https://www.w3.org/TR/WCAG22/#no-keyboard-trap) | Supports | p. 16 | Workspace web, p. 16. | No tests or issue coverage for this product |
| [2.1.4 Character Key Shortcuts](https://www.w3.org/TR/WCAG22/#character-key-shortcuts) | Supports | p. 16 | Workspace web, p. 16. | No tests or issue coverage for this product |
| [2.2.1 Timing Adjustable](https://www.w3.org/TR/WCAG22/#timing-adjustable) | Partially Supports | p. 17 | Workspace web, p. 17. | No tests or issue coverage for this product |
| [2.2.2 Pause, Stop, Hide](https://www.w3.org/TR/WCAG22/#pause-stop-hide) | Supports | p. 17 | Workspace web, p. 17. | No tests or issue coverage for this product |
| [2.3.1 Three Flashes or Below Threshold](https://www.w3.org/TR/WCAG22/#three-flashes-or-below-threshold) | Not Applicable | p. 18 | Workspace web, p. 18. | No tests or issue coverage for this product |
| [2.4.1 Bypass Blocks](https://www.w3.org/TR/WCAG22/#bypass-blocks) | Supports | p. 19 | Workspace web, p. 19. | No tests or issue coverage for this product |
| [2.4.2 Page Titled](https://www.w3.org/TR/WCAG22/#page-titled) | Supports | p. 19 | Workspace web, p. 19. | No tests or issue coverage for this product |
| [2.4.3 Focus Order](https://www.w3.org/TR/WCAG22/#focus-order) | Partially Supports | p. 20 | Workspace web, p. 20. | No tests or issue coverage for this product |
| [2.4.4 Link Purpose (In Context)](https://www.w3.org/TR/WCAG22/#link-purpose-in-context) | Supports | p. 22 | Workspace web, p. 22. | No tests or issue coverage for this product |
| [2.5.1 Pointer Gestures](https://www.w3.org/TR/WCAG22/#pointer-gestures) | Supports | p. 22 | Workspace web, p. 22. | No tests or issue coverage for this product |
| [2.5.2 Pointer Cancellation](https://www.w3.org/TR/WCAG22/#pointer-cancellation) | Supports | p. 23 | Workspace web, p. 23. | No tests or issue coverage for this product |
| [2.5.3 Label in Name](https://www.w3.org/TR/WCAG22/#label-in-name) | Partially Supports | p. 23 | Workspace web, p. 23. | No tests or issue coverage for this product |
| [2.5.4 Motion Actuation](https://www.w3.org/TR/WCAG22/#motion-actuation) | Supports | p. 24 | Workspace web, p. 24. | No tests or issue coverage for this product |
| [3.1.1 Language of Page](https://www.w3.org/TR/WCAG22/#language-of-page) | Supports | p. 24 | Workspace web, p. 24. | No tests or issue coverage for this product |
| [3.2.1 On Focus](https://www.w3.org/TR/WCAG22/#on-focus) | Supports | p. 25 | Workspace web, p. 25. | No tests or issue coverage for this product |
| [3.2.2 On Input](https://www.w3.org/TR/WCAG22/#on-input) | Partially Supports | p. 26 | Workspace web, p. 26. | No tests or issue coverage for this product |
| [3.3.1 Error Identification](https://www.w3.org/TR/WCAG22/#error-identification) | Partially Supports | p. 26 | Workspace web, p. 26. Some error messages fail to identify the affected field or associate it programmatically. | No tests or issue coverage for this product |
| [3.3.2 Labels or Instructions](https://www.w3.org/TR/WCAG22/#labels-or-instructions) | Partially Supports | p. 28 | Workspace web, p. 28. | No tests or issue coverage for this product |
| [4.1.1 Parsing (Obsolete and removed)](https://www.w3.org/TR/WCAG22/#parsing) | Supports | p. 29 | Workspace web, p. 29. | No tests or issue coverage for this product |
| [4.1.2 Name, Role, Value](https://www.w3.org/TR/WCAG22/#name-role-value) | Partially Supports | p. 29 | Workspace web, p. 29. | No tests or issue coverage for this product |
| [1.2.4 Captions (Live)](https://www.w3.org/TR/WCAG22/#captions-live) | Not Applicable | p. 37 | Workspace web, p. 37. | No tests or issue coverage for this product |
| [1.2.5 Audio Description (Prerecorded)](https://www.w3.org/TR/WCAG22/#audio-description-prerecorded) | Not Applicable | p. 37 | Workspace web, p. 37. | No tests or issue coverage for this product |
| [1.3.4 Orientation](https://www.w3.org/TR/WCAG22/#orientation) | Supports | p. 38 | Workspace web, p. 38. | No tests or issue coverage for this product |
| [1.3.5 Identify Input Purpose](https://www.w3.org/TR/WCAG22/#identify-input-purpose) | Supports | p. 38 | Workspace web, p. 38. | No tests or issue coverage for this product |
| [1.4.3 Contrast (Minimum)](https://www.w3.org/TR/WCAG22/#contrast-minimum) | Partially Supports | p. 39 | Workspace web, p. 39. | No tests or issue coverage for this product |
| [1.4.4 Resize Text](https://www.w3.org/TR/WCAG22/#resize-text) | Partially Supports | p. 40 | Workspace web, p. 40. | No tests or issue coverage for this product |
| [1.4.5 Images of Text](https://www.w3.org/TR/WCAG22/#images-of-text) | Supports | p. 41 | Workspace web, p. 41. | No tests or issue coverage for this product |
| [1.4.10 Reflow](https://www.w3.org/TR/WCAG22/#reflow) | Does Not Support | p. 41 | Workspace web, p. 41. | No tests or issue coverage for this product |
| [1.4.11 Non-text Contrast](https://www.w3.org/TR/WCAG22/#non-text-contrast) | Partially Supports | p. 43 | Workspace web, p. 43. | No tests or issue coverage for this product |
| [1.4.12 Text Spacing](https://www.w3.org/TR/WCAG22/#text-spacing) | Partially Supports | p. 45 | Workspace web, p. 45. | No tests or issue coverage for this product |
| [1.4.13 Content on Hover or Focus](https://www.w3.org/TR/WCAG22/#content-on-hover-or-focus) | Partially Supports | p. 45 | Workspace web, p. 45. | No tests or issue coverage for this product |
| [2.4.5 Multiple Ways](https://www.w3.org/TR/WCAG22/#multiple-ways) | Supports | p. 46 | Workspace web, p. 46. | No tests or issue coverage for this product |
| [2.4.6 Headings and Labels](https://www.w3.org/TR/WCAG22/#headings-and-labels) | Partially Supports | p. 47 | Workspace web, p. 47. | No tests or issue coverage for this product |
| [2.4.7 Focus Visible](https://www.w3.org/TR/WCAG22/#focus-visible) | Partially Supports | p. 48 | Workspace web, p. 48. | No tests or issue coverage for this product |
| [3.1.2 Language of Parts](https://www.w3.org/TR/WCAG22/#language-of-parts) | Partially Supports | p. 49 | Workspace web, p. 49. | No tests or issue coverage for this product |
| [3.2.3 Consistent Navigation](https://www.w3.org/TR/WCAG22/#consistent-navigation) | Supports | p. 50 | Workspace web, p. 50. | No tests or issue coverage for this product |
| [3.2.4 Consistent Identification](https://www.w3.org/TR/WCAG22/#consistent-identification) | Supports | p. 50 | Workspace web, p. 50. | No tests or issue coverage for this product |
| [3.3.3 Error Suggestion](https://www.w3.org/TR/WCAG22/#error-suggestion) | Partially Supports | p. 51 | Workspace web, p. 51. Some Chat fields omit instructions for correcting errors. | No tests or issue coverage for this product |
| [3.3.4 Error Prevention (Legal, Financial, Data)](https://www.w3.org/TR/WCAG22/#error-prevention-legal-financial-data) | Supports | p. 51 | Workspace web, p. 51. The report describes reversibility, checks or confirmation for covered transactions. | No tests or issue coverage for this product |
| [4.1.3 Status Messages](https://www.w3.org/TR/WCAG22/#status-messages) | Partially Supports | p. 52 | Workspace web, p. 52. Screen readers can miss status updates in Docs, Chat, Gmail and Drive. | No tests or issue coverage for this product |

## Microsoft Copilot · web

| Check | Vendor rating | Location | Remarks | What we can compare |
| --- | --- | --- | --- | --- |
| [1.1.1 Non-text Content](https://www.w3.org/TR/WCAG22/#non-text-content) | Supports | Table 2 row 2 |  | No tests or issue coverage for this product |
| [1.2.1 Audio-only and Video-only (Prerecorded)](https://www.w3.org/TR/WCAG22/#audio-only-and-video-only-prerecorded) | Not Applicable | Table 2 row 3 |  | No tests or issue coverage for this product |
| [1.2.2 Captions (Prerecorded)](https://www.w3.org/TR/WCAG22/#captions-prerecorded) | Not Applicable | Table 2 row 4 |  | No tests or issue coverage for this product |
| [1.2.3 Audio Description or Media Alternative (Prerecorded)](https://www.w3.org/TR/WCAG22/#audio-description-or-media-alternative-prerecorded) | Not Applicable | Table 2 row 5 |  | No tests or issue coverage for this product |
| [1.3.1 Info and Relationships](https://www.w3.org/TR/WCAG22/#info-and-relationships) | Partially Supports | Table 2 row 6 | Cowork screen readers may miss instructions, text formatting or Word preview content. | No tests or issue coverage for this product |
| [1.3.2 Meaningful Sequence](https://www.w3.org/TR/WCAG22/#meaningful-sequence) | Supports | Table 2 row 7 |  | No tests or issue coverage for this product |
| [1.3.3 Sensory Characteristics](https://www.w3.org/TR/WCAG22/#sensory-characteristics) | Partially Supports | Table 2 row 8 | Left navigation uses inconsistent visual selection cues. | No tests or issue coverage for this product |
| [1.4.1 Use of Color](https://www.w3.org/TR/WCAG22/#use-of-color) | Supports | Table 2 row 9 |  | No tests or issue coverage for this product |
| [1.4.2 Audio Control](https://www.w3.org/TR/WCAG22/#audio-control) | Not Applicable | Table 2 row 10 |  | No tests or issue coverage for this product |
| [2.1.1 Keyboard](https://www.w3.org/TR/WCAG22/#keyboard) | Partially Supports | Table 2 row 11 | Keyboard users may have difficulty leaving side-by-side Office documents. | No tests or issue coverage for this product |
| [2.1.2 No Keyboard Trap](https://www.w3.org/TR/WCAG22/#no-keyboard-trap) | Supports | Table 2 row 12 |  | No tests or issue coverage for this product |
| [2.1.4 Character Key Shortcuts](https://www.w3.org/TR/WCAG22/#character-key-shortcuts) | Not Applicable | Table 2 row 13 |  | No tests or issue coverage for this product |
| [2.2.1 Timing Adjustable](https://www.w3.org/TR/WCAG22/#timing-adjustable) | Supports | Table 2 row 14 |  | No tests or issue coverage for this product |
| [2.2.2 Pause, Stop, Hide](https://www.w3.org/TR/WCAG22/#pause-stop-hide) | Supports | Table 2 row 15 |  | No tests or issue coverage for this product |
| [2.3.1 Three Flashes or Below Threshold](https://www.w3.org/TR/WCAG22/#three-flashes-or-below-threshold) | Supports | Table 2 row 16 |  | No tests or issue coverage for this product |
| [2.4.1 Bypass Blocks](https://www.w3.org/TR/WCAG22/#bypass-blocks) | Supports | Table 2 row 17 |  | No tests or issue coverage for this product |
| [2.4.2 Page Titled](https://www.w3.org/TR/WCAG22/#page-titled) | Supports | Table 2 row 18 |  | No tests or issue coverage for this product |
| [2.4.3 Focus Order](https://www.w3.org/TR/WCAG22/#focus-order) | Supports | Table 2 row 19 |  | No tests or issue coverage for this product |
| [2.4.4 Link Purpose (In Context)](https://www.w3.org/TR/WCAG22/#link-purpose-in-context) | Supports | Table 2 row 20 |  | No tests or issue coverage for this product |
| [2.5.1 Pointer Gestures](https://www.w3.org/TR/WCAG22/#pointer-gestures) | Supports | Table 2 row 21 |  | No tests or issue coverage for this product |
| [2.5.2 Pointer Cancellation](https://www.w3.org/TR/WCAG22/#pointer-cancellation) | Supports | Table 2 row 22 |  | No tests or issue coverage for this product |
| [2.5.3 Label in Name](https://www.w3.org/TR/WCAG22/#label-in-name) | Supports | Table 2 row 23 |  | No tests or issue coverage for this product |
| [2.5.4 Motion Actuation](https://www.w3.org/TR/WCAG22/#motion-actuation) | Not Applicable | Table 2 row 24 |  | No tests or issue coverage for this product |
| [3.1.1 Language of Page](https://www.w3.org/TR/WCAG22/#language-of-page) | Supports | Table 2 row 25 |  | No tests or issue coverage for this product |
| [3.2.1 On Focus](https://www.w3.org/TR/WCAG22/#on-focus) | Supports | Table 2 row 26 |  | No tests or issue coverage for this product |
| [3.2.2 On Input](https://www.w3.org/TR/WCAG22/#on-input) | Supports | Table 2 row 27 |  | No tests or issue coverage for this product |
| [3.2.6 Consistent Help](https://www.w3.org/TR/WCAG22/#consistent-help) | Supports | Table 2 row 28 |  | No tests or issue coverage for this product |
| [3.3.1 Error Identification](https://www.w3.org/TR/WCAG22/#error-identification) | Supports | Table 2 row 29 |  | No tests or issue coverage for this product |
| [3.3.2 Labels or Instructions](https://www.w3.org/TR/WCAG22/#labels-or-instructions) | Supports | Table 2 row 30 |  | No tests or issue coverage for this product |
| [3.3.7 Redundant Entry](https://www.w3.org/TR/WCAG22/#redundant-entry) | Supports | Table 2 row 31 |  | No tests or issue coverage for this product |
| [4.1.1 Parsing (Obsolete and removed)](https://www.w3.org/TR/WCAG22/#parsing) | Not Applicable | Table 2 row 32 |  | No tests or issue coverage for this product |
| [4.1.2 Name, Role, Value](https://www.w3.org/TR/WCAG22/#name-role-value) | Partially Supports | Table 2 row 33 | Nested controls may disrupt screen reader output in slide content. | No tests or issue coverage for this product |
| [1.2.4 Captions (Live)](https://www.w3.org/TR/WCAG22/#captions-live) | Not Applicable | Table 3 row 2 |  | No tests or issue coverage for this product |
| [1.2.5 Audio Description (Prerecorded)](https://www.w3.org/TR/WCAG22/#audio-description-prerecorded) | Not Applicable | Table 3 row 3 |  | No tests or issue coverage for this product |
| [1.3.4 Orientation](https://www.w3.org/TR/WCAG22/#orientation) | Supports | Table 3 row 4 |  | No tests or issue coverage for this product |
| [1.3.5 Identify Input Purpose](https://www.w3.org/TR/WCAG22/#identify-input-purpose) | Supports | Table 3 row 5 |  | No tests or issue coverage for this product |
| [1.4.3 Contrast (Minimum)](https://www.w3.org/TR/WCAG22/#contrast-minimum) | Partially Supports | Table 3 row 6 | Some count text may have insufficient contrast in Cowork or Word previews. | No tests or issue coverage for this product |
| [1.4.4 Resize Text](https://www.w3.org/TR/WCAG22/#resize-text) | Supports | Table 3 row 7 |  | No tests or issue coverage for this product |
| [1.4.5 Images of Text](https://www.w3.org/TR/WCAG22/#images-of-text) | Supports | Table 3 row 8 |  | No tests or issue coverage for this product |
| [1.4.10 Reflow](https://www.w3.org/TR/WCAG22/#reflow) | Supports | Table 3 row 9 |  | No tests or issue coverage for this product |
| [1.4.11 Non-text Contrast](https://www.w3.org/TR/WCAG22/#non-text-contrast) | Supports | Table 3 row 10 |  | No tests or issue coverage for this product |
| [1.4.12 Text Spacing](https://www.w3.org/TR/WCAG22/#text-spacing) | Supports | Table 3 row 11 |  | No tests or issue coverage for this product |
| [1.4.13 Content on Hover or Focus](https://www.w3.org/TR/WCAG22/#content-on-hover-or-focus) | Supports | Table 3 row 12 |  | No tests or issue coverage for this product |
| [2.4.5 Multiple Ways](https://www.w3.org/TR/WCAG22/#multiple-ways) | Supports | Table 3 row 13 |  | No tests or issue coverage for this product |
| [2.4.6 Headings and Labels](https://www.w3.org/TR/WCAG22/#headings-and-labels) | Supports | Table 3 row 14 |  | No tests or issue coverage for this product |
| [2.4.7 Focus Visible](https://www.w3.org/TR/WCAG22/#focus-visible) | Supports | Table 3 row 15 |  | No tests or issue coverage for this product |
| [2.4.11 Focus Not Obscured (Minimum)](https://www.w3.org/TR/WCAG22/#focus-not-obscured-minimum) | Supports | Table 3 row 16 |  | No tests or issue coverage for this product |
| [2.5.7 Dragging Movements](https://www.w3.org/TR/WCAG22/#dragging-movements) | Supports | Table 3 row 17 |  | No tests or issue coverage for this product |
| [2.5.8 Target Size (Minimum)](https://www.w3.org/TR/WCAG22/#target-size-minimum) | Supports | Table 3 row 18 |  | No tests or issue coverage for this product |
| [3.1.2 Language of Parts](https://www.w3.org/TR/WCAG22/#language-of-parts) | Not Applicable | Table 3 row 19 |  | No tests or issue coverage for this product |
| [3.2.3 Consistent Navigation](https://www.w3.org/TR/WCAG22/#consistent-navigation) | Supports | Table 3 row 20 |  | No tests or issue coverage for this product |
| [3.2.4 Consistent Identification](https://www.w3.org/TR/WCAG22/#consistent-identification) | Supports | Table 3 row 21 |  | No tests or issue coverage for this product |
| [3.3.3 Error Suggestion](https://www.w3.org/TR/WCAG22/#error-suggestion) | Supports | Table 3 row 22 |  | No tests or issue coverage for this product |
| [3.3.4 Error Prevention (Legal, Financial, Data)](https://www.w3.org/TR/WCAG22/#error-prevention-legal-financial-data) | Supports | Table 3 row 23 |  | No tests or issue coverage for this product |
| [3.3.8 Accessible Authentication (Minimum)](https://www.w3.org/TR/WCAG22/#accessible-authentication-minimum) | Supports | Table 3 row 24 |  | No tests or issue coverage for this product |
| [4.1.3 Status Messages](https://www.w3.org/TR/WCAG22/#status-messages) | Supports | Table 3 row 25 |  | No tests or issue coverage for this product |
| [1.2.6 Sign Language (Prerecorded)](https://www.w3.org/TR/WCAG22/#sign-language-prerecorded) | Not Evaluated | Table 4 row 2 |  | No tests or issue coverage for this product |
| [1.2.7 Extended Audio Description (Prerecorded)](https://www.w3.org/TR/WCAG22/#extended-audio-description-prerecorded) | Not Evaluated | Table 4 row 3 |  | No tests or issue coverage for this product |
| [1.2.8 Media Alternative (Prerecorded)](https://www.w3.org/TR/WCAG22/#media-alternative-prerecorded) | Not Evaluated | Table 4 row 4 |  | No tests or issue coverage for this product |
| [1.2.9 Audio-only (Live)](https://www.w3.org/TR/WCAG22/#audio-only-live) | Not Evaluated | Table 4 row 5 |  | No tests or issue coverage for this product |
| [1.3.6 Identify Purpose](https://www.w3.org/TR/WCAG22/#identify-purpose) | Not Evaluated | Table 4 row 6 |  | No tests or issue coverage for this product |
| [1.4.6 Contrast (Enhanced)](https://www.w3.org/TR/WCAG22/#contrast-enhanced) | Not Evaluated | Table 4 row 7 |  | No tests or issue coverage for this product |
| [1.4.7 Low or No Background Audio](https://www.w3.org/TR/WCAG22/#low-or-no-background-audio) | Not Evaluated | Table 4 row 8 |  | No tests or issue coverage for this product |
| [1.4.8 Visual Presentation](https://www.w3.org/TR/WCAG22/#visual-presentation) | Not Evaluated | Table 4 row 9 |  | No tests or issue coverage for this product |
| [1.4.9 Images of Text (No Exception)](https://www.w3.org/TR/WCAG22/#images-of-text-no-exception) | Not Evaluated | Table 4 row 10 |  | No tests or issue coverage for this product |
| [2.1.3 Keyboard (No Exception)](https://www.w3.org/TR/WCAG22/#keyboard-no-exception) | Not Evaluated | Table 4 row 11 |  | No tests or issue coverage for this product |
| [2.2.3 No Timing](https://www.w3.org/TR/WCAG22/#no-timing) | Not Evaluated | Table 4 row 12 |  | No tests or issue coverage for this product |
| [2.2.4 Interruptions](https://www.w3.org/TR/WCAG22/#interruptions) | Not Evaluated | Table 4 row 13 |  | No tests or issue coverage for this product |
| [2.2.5 Re-authenticating](https://www.w3.org/TR/WCAG22/#re-authenticating) | Not Evaluated | Table 4 row 14 |  | No tests or issue coverage for this product |
| [2.2.6 Timeouts](https://www.w3.org/TR/WCAG22/#timeouts) | Not Evaluated | Table 4 row 15 |  | No tests or issue coverage for this product |
| [2.3.2 Three Flashes](https://www.w3.org/TR/WCAG22/#three-flashes) | Not Evaluated | Table 4 row 16 |  | No tests or issue coverage for this product |
| [2.3.3 Animation from Interactions](https://www.w3.org/TR/WCAG22/#animation-from-interactions) | Not Evaluated | Table 4 row 17 |  | No tests or issue coverage for this product |
| [2.4.8 Location](https://www.w3.org/TR/WCAG22/#location) | Not Evaluated | Table 4 row 18 |  | No tests or issue coverage for this product |
| [2.4.9 Link Purpose (Link Only)](https://www.w3.org/TR/WCAG22/#link-purpose-link-only) | Not Evaluated | Table 4 row 19 |  | No tests or issue coverage for this product |
| [2.4.10 Section Headings](https://www.w3.org/TR/WCAG22/#section-headings) | Not Evaluated | Table 4 row 20 |  | No tests or issue coverage for this product |
| [2.4.12 Focus Not Obscured (Enhanced)](https://www.w3.org/TR/WCAG22/#focus-not-obscured-enhanced) | Not Evaluated | Table 4 row 21 |  | No tests or issue coverage for this product |
| [2.4.13 Focus Appearance](https://www.w3.org/TR/WCAG22/#focus-appearance) | Not Evaluated | Table 4 row 22 |  | No tests or issue coverage for this product |
| [2.5.5 Target Size (Enhanced)](https://www.w3.org/TR/WCAG22/#target-size-enhanced) | Not Evaluated | Table 4 row 23 |  | No tests or issue coverage for this product |
| [2.5.6 Concurrent Input Mechanisms](https://www.w3.org/TR/WCAG22/#concurrent-input-mechanisms) | Not Evaluated | Table 4 row 24 |  | No tests or issue coverage for this product |
| [3.1.3 Unusual Words](https://www.w3.org/TR/WCAG22/#unusual-words) | Not Evaluated | Table 4 row 25 |  | No tests or issue coverage for this product |
| [3.1.4 Abbreviations](https://www.w3.org/TR/WCAG22/#abbreviations) | Not Evaluated | Table 4 row 26 |  | No tests or issue coverage for this product |
| [3.1.5 Reading Level](https://www.w3.org/TR/WCAG22/#reading-level) | Not Evaluated | Table 4 row 27 |  | No tests or issue coverage for this product |
| [3.1.6 Pronunciation](https://www.w3.org/TR/WCAG22/#pronunciation) | Not Evaluated | Table 4 row 28 |  | No tests or issue coverage for this product |
| [3.2.5 Change on Request](https://www.w3.org/TR/WCAG22/#change-on-request) | Not Evaluated | Table 4 row 29 |  | No tests or issue coverage for this product |
| [3.3.5 Help](https://www.w3.org/TR/WCAG22/#help) | Not Evaluated | Table 4 row 30 |  | No tests or issue coverage for this product |
| [3.3.6 Error Prevention (All)](https://www.w3.org/TR/WCAG22/#error-prevention-all) | Not Evaluated | Table 4 row 31 |  | No tests or issue coverage for this product |
| [3.3.9 Accessible Authentication (Enhanced)](https://www.w3.org/TR/WCAG22/#accessible-authentication-enhanced) | Not Evaluated | Table 4 row 32 |  | No tests or issue coverage for this product |
