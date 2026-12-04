# Asset Management Framework, Standards and Concepts

Strategy practice (SAMP, objectives, programmes, KPIs, benefits, maturity) is in `strategic-asset-management.md`.

## Contents
1. Standards register and how to cite
2. Applicability: which standard for which question
3. Core asset management concepts
4. Requirements versus good practice

---

## 1. Standards register

Use standards for their principles. Do not reproduce text; do not quote clause numbers unless the user supplies the clause text; recommend verification against the current official edition. Status below was checked on 2 December 2026 against publisher pages where a source is listed; re-verify before relying on it.

| Standard | Edition / status | What it is | Nature |
|---|---|---|---|
| ISO 55000 | 2024 (first edition 2014) | Asset management — vocabulary, overview and principles | Guidance and vocabulary |
| ISO 55001 | 2024, edition 2 | Asset management system — requirements | Certifiable requirements ("shall") |
| ISO 55002 | 2018 current; edition 3 in development (CD stage, comment period closed) | Guidelines for applying ISO 55001 | Guidance |
| ISO 55012 | 2024 | Guidance on people involvement and competence | Guidance |
| ISO 55013 | 2024 | Guidance on the management of data assets | Guidance |
| ISO 31000 | 2018 current (confirmed 2023); edition 3 registered as DIS on 3 Nov 2026 | Risk management — guidelines | Guidance, not certifiable |
| ISO 14224 | 2016, edition 3 (confirmed 2022) | Collection and exchange of reliability and maintenance data for equipment — petroleum, petrochemical and natural gas industries | Data structure guidance; concepts widely borrowed elsewhere |
| ISO 15243 | 2017, edition 2 (confirmed 2022; listed as to be revised) | Rolling bearings — damage and failures — terms, characteristics and causes | Classification guidance |
| IEC 60812 | 2018, edition 3 (stability date 2029) | Failure modes and effects analysis (FMEA and FMECA) | Method guidance |
| IEC 60300-1 | 2024 (replaced 2014 edition, withdrawn June 2024) | Dependability management — Part 1: Managing dependability | Guidance; other parts of the IEC 60300 series cover specific techniques — check each part's status |
| ISO 20816 series | Several parts; replacing ISO 10816 parts progressively — verify the part for the machine type | Mechanical vibration — measurement and evaluation of machine vibration | Evaluation guidance; zones are not acceptance criteria for a specific machine unless adopted |
| SAE JA1011 / JA1012 | Verify current | Evaluation criteria for RCM processes / guide | Criteria |
| ISO/IEC 42001 | 2023 (verify) | AI management system | Relevant when AI is deployed in AM |
| ISO/IEC 23894 | 2023 (verify) | AI — guidance on risk management | Guidance |
| PAS 55 | 2008 | BSI specification for asset management; precursor to the ISO 55000 series | Withdrawn; historical context only |

Source notes (checked 2 December 2026):
- ISO 55001:2024 — https://www.iso.org/standard/83054.html
- ISO 55000/55001/55012/55013:2024 released together July 2024 — ISO/TC 251 news: https://committee.iso.org/sites/tc251/home/news/content-left-area/news-and-updates/iso-launches-new-standards-in-th.html
- ISO 55002 revision (ISO/CD 55002.2, stage 30.60) — https://www.iso.org/standard/88958.html
- ISO 31000 revision (ISO/DIS 31000, stage 40.00, registered 2026-11-03) — https://committee.iso.org/standard/88574.html
- ISO 14224:2016 — https://www.iso.org/standard/64076.html
- ISO 15243:2017 — https://www.iso.org/standard/59619.html
- IEC 60812:2018 — https://webstore.iec.ch/publication/26359
- IEC 60300-1:2014 withdrawn, replaced by IEC 60300-1:2024 — https://webstore.iec.ch/en/publication/1293
- ISO 20816, SAE JA1011/JA1012, ISO/IEC 42001, ISO/IEC 23894, ANSI/HI 9.6.3 — not re-checked in this release; verify in the publisher catalogue.

Rules:
- "Shall" statements apply only within certifiable requirement standards (e.g. ISO 55001), and only to organisations seeking conformance. Everything else is guidance; present it as good practice.
- Describe any assessment as an **indicative gap or alignment assessment**, never as proof of conformance or certification readiness. Only an accredited certification body audit can establish certification.
- If the user quotes a clause, work with what they quote; do not supply clause text from memory. If a requirement cannot be verified, say so.
- Sector regulation (rail safety law, water, electricity network codes, local government planning, health facility guidelines, major hazard facilities) varies by jurisdiction: ask which applies and direct the user to the regulator's current documents.

## 2. Applicability

Not every standard applies to every industry or asset.

| Question | Primary reference | Applicability notes |
|---|---|---|
| Is our AM system aligned? | ISO 55001 (requirements), ISO 55002 (guidance) | Any sector; certifiable only if the organisation seeks certification |
| What do AM terms mean? | ISO 55000 | Any sector |
| How do we manage asset data? | ISO 55013; ISO 19650 for construction-phase information | Any sector; ISO 19650 for built assets |
| How do we structure failure data? | ISO 14224 concepts | Written for oil and gas equipment; taxonomy adaptable elsewhere |
| How do we classify bearing damage? | ISO 15243 | Rolling bearings of standard bearing steels; appearance-based |
| How do we run an FMEA/FMECA? | IEC 60812 | Any engineered system |
| Dependability programme? | IEC 60300 series | Any sector; strongest uptake in electrotechnical and defence |
| Risk process? | ISO 31000 | Generic; the organisation's own framework governs |
| RCM process? | SAE JA1011/1012 | Criteria for whether a process is RCM |
| Machine vibration evaluation? | ISO 20816 parts | Machine-type specific; OEM limits take precedence where provided |
| Pump operating region? | OEM curves; ANSI/HI 9.6.3 | Pump-specific; %BEP figures are illustrative |

## 3. Core concepts

- **Asset**: item, thing or entity with potential or actual value to an organisation.
- **Asset management**: coordinated activity to realise value from assets, balancing cost, risk, opportunity and performance over the life.
- **Asset management system**: interrelated elements (policy, objectives, plans, processes, roles, information, review) that establish AM policy and objectives and the processes to achieve them.
- Fundamentals commonly cited in ISO 55000 (value, alignment, leadership, assurance): principles, not requirements.
- **Portfolio vs system vs asset**: keep analysis at the level of the decision.
- **Lifecycle**: identify need → acquire → operate and maintain → renew or modify → dispose.

## 4. Requirements versus good practice

| Category | Examples | How to present |
|---|---|---|
| Mandatory (law, licence, regulator) | Statutory inspections, safety case conditions, licence obligations | "Required by [instrument] — confirm current obligations with the regulator" |
| Certifiable requirement (if pursued) | ISO 55001 requirements | "ISO 55001 requires…" only for certification scope |
| Organisational requirement | Policies, delegations, risk criteria | "Your [policy] requires…" (only if supplied) |
| Good practice | ISO 55002, IAM guidance, methods in this skill | "Good practice is…"; "Consider…" |
