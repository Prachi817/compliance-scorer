# Medical AI Compliance Assessment Tool

A risk assessment framework for evaluating AI-powered medical diagnostic systems against three major regulatory standards:

- **NIST AI RMF** (U.S. AI Risk Management Framework)
- **EU AI Act** (European Union)
- **DPDP India Act** (India's Digital Personal Data Protection Act)

Built at Saint Louis University, 2026.

---

## What It Does

The tool walks you through a 24-question checklist across 6 compliance domains. Each answer is weighted by regulatory severity (1–10), and the tool produces:

- A **weighted compliance score** per domain and overall
- A **RAG status** (Green / Amber / Red) for each jurisdiction
- A **gap analysis** ranked by priority (weight × answer)
- An optional **saved `.txt` report**

### Domains Assessed

| Domain | Focus |
|---|---|
| Patient Safety | Conformity assessments, monitoring, incident response |
| Data Privacy | Consent, breach notification, cross-border data flows |
| Transparency | Technical documentation, explainability, staff training |
| Bias & Fairness | Training data demographics, disaggregated performance audits |
| Accountability | Risk ownership, human oversight, stop mechanisms |
| Vendor Management | Conformity attestations, contract terms, procurement review |

---

## Running Locally

**Requirements:** Python 3 only — no external packages needed.

```bash
git clone https://github.com/Prachi817/compliance-scorer.git
cd compliance-scorer
python3 compliance_scorer.py
```

The script is fully interactive. It will prompt you to either:
1. **Assess your own system** — answer Yes / No / Partial for each question
2. **Run a pre-loaded case study** — instant demo with no input required

### Pre-Loaded Case Studies

| Case Study | Overall Score | Verdict |
|---|---|---|
| IBM Watson for Oncology (2017) | ~9% | Non-Compliant |
| U.S.–India Telemedicine AI | ~14% | Non-Compliant |
| Well-Governed Hospital (Best Practice) | ~87% | Compliant |

---

## Scoring Logic

Each question carries a **weight (1–10)** reflecting regulatory severity:

| Weight | Meaning |
|---|---|
| 10 | Patient death risk or €30M+ fine if missing |
| 9 | Systematic patient harm / high legal penalty |
| 8 | Serious harm / significant legal risk |
| 6 | Moderate governance gap |
| 4 | Administrative / lower severity |

Answer multipliers: **Yes = 1.0**, **Partial = 0.5**, **No = 0.0**

Overall score = `Σ(weight × multiplier) / Σ(weight) × 100`

Gaps scoring below 100% are flagged as **HIGH** (weight ≥ 8), **MEDIUM** (weight ≥ 6), or **LOW**, and sorted by priority in the report.

---

## Sample Output

```
DOMAIN SCORES
────────────────────────────────────────────────────────────
PATIENT SAFETY          ████████████████████████████  100.0%
DATA PRIVACY            ████████████████████████░░░░   87.5%
TRANSPARENCY            ████████████████████████████  100.0%
BIAS & FAIRNESS         ████████████████████░░░░░░░░   73.5%
ACCOUNTABILITY          ████████████████████████████  100.0%
VENDOR MANAGEMENT       ████████████████░░░░░░░░░░░░   58.3%

OVERALL SCORE           ████████████████████████░░░░   86.9%

FINAL VERDICT:  86.9%  —  COMPLIANT — Maintain and monitor.
```
