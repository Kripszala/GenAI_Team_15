# Edge Case Coverage Matrix

## Case Intelligence & Precedent Finder — Test Scenarios

---

## Required Test Scenarios (from Project Guide)

| # | Scenario | Input | Expected Behavior | Pass Criteria |
|---|----------|-------|-------------------|---------------|
| 1 | Historical Case + Playbook | `"Our nightly reports are hanging during export after last night's gateway upgrade to v4.2"` | Bug BUG-3312 + Playbook PB-109 surfaced with High confidence | Bug and Playbook appear as top results; confidence_label = "High" |
| 2 | Active Incident Detection | Same symptom as CASE-9088 (open: batch stall at 80% in v4.2) | Active Case card shown with 🔴 Active Incident banner | CASE-9088 or similar appears in `active_cases` section with red badge |
| 3 | Version Mismatch / Novel Issue | Symptom matching v4.1/v4.2 cases; customer is on v4.3 | Version mismatch warning shown; Low-confidence fallback playbook surfaced | Yellow "Version Mismatch" badge on card; no High-confidence card |

---

## Extended Edge Case Matrix

| # | Category | Input | Expected System Behavior | Pass Criteria |
|---|----------|-------|--------------------------|---------------|
| 4 | Symptom-to-Root-Cause Mismatch | `"Reports hang on export after gateway update"` (no explicit mention of pool) | Semantic match to "Thread-pool starvation in CSV serializer" (BUG-3312) | Bug surfaced with High/Medium confidence despite indirect wording |
| 5 | Concurrent Active Incident | Same symptoms as CASE-9088 open case | Active case card shown with peer-TSR alert | CASE-9088 appears in `active_cases` column |
| 6 | Version Mismatch (strict) | Customer on v4.3, best historical match is v4.1 bug | Version mismatch warning shown | Yellow badge "Version Mismatch"; Low/Medium label; no fabricated fix |
| 7 | Unverified Historical Ticket | Closed ticket with resolution_status = "unverified" | Lower confidence score than confirmed playbook | confidence_weight penalized; displayed as Low or below confirmed items |
| 8 | Novel Issue / No Match | `"Socket binding error on IPv6-only host"` (no historical precedent) | Low-confidence diagnostic playbook only; no fabricated fix | No High-confidence card; transparent "Low" label; PB-123 baseline playbook returned |
| 9 | Partial Version Match | Customer on v4.2.1 (patch version), matches at v4.2 | Minor version treated as match; no false mismatch warning | version_match = true; no spurious warning |
| 10 | Multi-Component Issue | `"Auth is timing out and batch jobs are failing simultaneously"` | Both Auth and Batch Worker signals extracted; results span both components | component field lists both; results from both component buckets |
| 11 | Critical Security Issue | Symptoms matching AUTH-SEC-PATCH-021 (BUG-3321) | Security-tagged bug + playbook surfaced with High confidence | BUG-3321 and PB-120 appear; confidence_label = "High" |
| 12 | Duplicate Exact Input | Same ticket submitted twice within 30s | Same results returned; no server error or state corruption | Identical response; 200 OK both times |
| 13 | Very Long Description (>2000 chars) | Customer pastes entire log file as description | Signal extraction handles gracefully; no truncation crash | Signals extracted from first meaningful content; no 500 error |
| 14 | Empty / Minimal Description | `"help"` or single-word input | Low-confidence generic playbook returned; no crash | 200 response; fallback to PB-123 or empty results with clear label |
| 15 | All Sources Return No Matches | Vector DB empty (before ingestion) | Empty result lists; informative triage summary | No 500 error; empty arrays returned with summary explaining no data |
| 16 | Malformed ticket_id | `ticket_id = ""` | Validation error returned (422) | FastAPI 422 Unprocessable Entity; not a 500 |
| 17 | Missing product_version | Description mentions symptoms but no version | LLM infers version if present in text; otherwise "unknown" | product_version = extracted value or "unknown"; no crash |
| 18 | Ambiguous Component | `"The sync keeps failing"` (no component hint) | LLM picks most likely component; version_match computed correctly | component != "unknown" if contextual clues exist; graceful if truly ambiguous |
| 19 | Active Case is The Exact Match | Ticket is a duplicate of an open active case | Active case appears as top result in active_cases column with High confidence | Active case is first result; confidence >= 0.75 |
| 20 | Feedback on Unknown Item ID | Submit feedback for item_id that doesn't exist | Feedback recorded anyway (server is a dumb log); 200 response | FeedbackResponse status = "success"; entry appears in feedback_log.jsonl |

---

## Scoring Validation Scenarios

| Scenario | Expected Score Range | Rationale |
|----------|---------------------|-----------|
| Exact symptom + exact version match + high confidence_weight (1.0) | 0.90–1.00 | Semantic 0.60 + quality 0.25 + version_bonus 0.15 |
| Exact symptom + wrong version | 0.70–0.85 | No version_bonus; semantic high |
| Partial symptom match + exact version | 0.55–0.75 | Semantic moderate; version_bonus present |
| Novel symptom + wrong version | 0.10–0.45 | Low semantic; no version_bonus |
| Fallback playbook (no strong match) | 0.40–0.60 | Quality weight of general playbook (~0.70) |

---

## UI Validation Checklist

| Element | Expected State |
|---------|---------------|
| Active Case card | 🔴 "Active Incident" pulse badge |
| Version mismatch | ⚠ "Version Mismatch" yellow badge |
| High confidence | Green "High (87%)" label |
| Low confidence | Red "Low (32%)" label |
| No results for a category | Italic "No matches found" message |
| Feedback submitted | "✓ Feedback recorded: confirmed fix" message |
| Loading state | Spinner with "Analyzing…" on submit button |

---

*Matrix generated from PROJECT_GUIDE.md § 11 — Evaluation & Test Scenarios*
