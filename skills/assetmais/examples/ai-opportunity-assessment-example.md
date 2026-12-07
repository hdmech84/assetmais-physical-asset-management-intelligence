# Example: AI Opportunity Assessment with Poor Data Readiness

Shows a problem-first assessment, the 13-element template, the data-readiness gate overriding a high weighted score, pilot versus production, human oversight, cyber and privacy, and benefits as formulas rather than invented figures. Fictional organisation; the scoring and gate are reproduced by `test_example_ai_opportunity`.

## User request

"I'm the maintenance manager for a council's facilities and civil assets (buildings, pools, playgrounds, stormwater). A vendor is pitching AI predictive maintenance for our pool plant. Everyone says we should use AI. Where should we actually start?"

## Clarification Claude made (answers [FACT])
1. Systems: CMMS with about 8 years of work orders (free-text descriptions, failure codes rarely used); paper inspection forms scanned to PDF; pool plant has SCADA trends for 3 years but no recorded failure labels.
2. Pains: inspection data entry backlog; inconsistent defect descriptions; reactive work dominates.
3. Pool plant failures in the SCADA period: 6 pump or chlorination failures, identified only from work orders.

## Response (abridged)

### 1. Summary
Start with information work, not prediction. Predictive maintenance on the pool plant scores well on value but fails the data-readiness gate: 6 failures over 3 years, unlabelled in SCADA, are far too few for a supervised failure-prediction model. Two pilots are recommended: (A) AI extraction of scanned inspection forms into the CMMS with officer approval; (B) AI classification of work order text into consistent failure codes — which also builds the labelled history a future pool-plant model would need. Decision class for the vendor proposal: **C — further evidence required** (no data to validate the vendor's claims for this plant).

### 2. Prioritisation (default weights V 0.35, F 0.20, D 0.20, O 0.15, R 0.10 [ILLUSTRATIVE] — replace with the council's own) [CALC]

| Opportunity | V | F | D | O | R | Score | Classification |
|---|---|---|---|---|---|---|---|
| A. Inspection form extraction to CMMS | 4 | 4 | 4 | 4 | 4 | 4.00 | Quick win |
| B. Work order text classification | 4 | 4 | 3 | 3 | 5 | 3.75 | Quick win |
| C. Pool plant predictive maintenance (vendor) | 5 | 4 | 2 | 4 | 3 | 3.85 | **Data foundation first** (gate: D ≤ 2) |
| D. Playground defect detection from photos | 3 | 3 | 2 | 3 | 3 | 2.80 | Data foundation first (gate) |
| E. Q&A assistant over council procedures | 3 | 4 | 3 | 3 | 3 | 3.20 | Fill-in |

Scores are [JUDGEMENT] from the information given; the council should adjust them. Note C: its weighted score (3.85) is higher than B's, but the gate prevents a strong value score from compensating for unusable data.

### 3. Opportunity C (vendor predictive maintenance) — key elements

| # | Element | Assessment |
|---|---|---|
| 4 | Required data | Sensor history spanning failures, with failure mode labels per event |
| 5 | Data readiness | 2 of 5: SCADA available (3) but labels 1, context partly recorded; 6 failure events across several modes [FACT] |
| 6 | Technical feasibility | Supervised RUL not supportable; anomaly detection with engineer review is feasible [JUDGEMENT] |
| 8 | Cyber and privacy | SCADA is OT; any cloud analytics needs one-way data transfer, segregation and a supplier security assessment |
| 10 | Operational risk | False negatives on chlorination equipment could affect water quality and public health — human review mandatory |
| 13 | Success measures | Not definable until labelled events exist; ask the vendor for validated results from comparable pool plants |

Next step: start opportunity B now; after 12 months of coded failures, re-assess C (possibly as anomaly detection on SCADA with operator review as a pilot).

### 4. Opportunity A — 13-element assessment

| # | Element | Assessment |
|---|---|---|
| 1 | Business problem | Inspection results reach the CMMS weeks late; defects not raised promptly [FACT] |
| 2 | Current process | Paper forms → scan → asset officer keys data; backlog of several months [FACT]; minutes per form not yet measured [UNKNOWN] |
| 3 | Proposed AI application | Document AI extracts asset ID, date, ratings and defects into a review screen; officer approves; approved records write to CMMS; defects create draft WOs |
| 4 | Required data | Scanned forms, form templates, CMMS asset IDs, condition scale, defect list |
| 5 | Data readiness | 4 of 5 (structured forms exist; handwriting quality unknown) |
| 6 | Technical feasibility | High for typed fields; medium for handwriting |
| 7 | Integration | CMMS import or API; confirm with vendor |
| 8 | Cyber and privacy | Forms may contain names; confirm processing location, retention and access; council approval for any external service |
| 9 | Human oversight | Human-in-the-loop: officer approves every record before any CMMS write; low-confidence fields highlighted; monthly sample audit |
| 10 | Operational risk | Wrong asset ID match → defect on wrong asset; mitigated by approval step and ID validation |
| 11 | Expected benefits | Formula: (keying minutes per form − review minutes per form) × forms per year × loaded hourly rate ÷ 60. Inputs to be supplied; not estimated here |
| 12 | Implementation effort | Medium (pilot 8 weeks; production integration additional) |
| 13 | Success measures | Field-level accuracy on a held-out sample ≥ threshold set by council; review time per form below current keying time; zero unapproved CMMS writes |

### 5. Pilot vs production
Pilot A: 8 weeks, 300 playground inspection forms, side-by-side with no automatic writes, every output reviewed. Production only after the pilot gate (accuracy, time, zero unapproved writes), a security assessment, an owner and a support model; then risk-based review with monitoring.

## Why this is a good answer
- Started from the council's pains and data, not from the vendor's technology.
- The data-readiness gate overrode a high weighted score; no predictive model was recommended on 6 unlabelled failures.
- Pilot and production clearly separated; oversight, cyber and privacy specific.
- Benefits given as a formula with the inputs needed, not an invented saving.
