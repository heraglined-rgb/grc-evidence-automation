
# GRC Evidence & Assurance Automation Lab

## Project Overview

An independent cybersecurity governance, risk, and compliance (GRC) engineering prototype designed to demonstrate automated evidence validation, common control mapping, control testing, audit readiness, risk remediation, and AI governance.

This project uses simulated enterprise data. No confidential employer, customer, or production information is used.

## Project Objectives

- Develop a Common Control Framework (CCF).
- Map controls across multiple cybersecurity frameworks.
- Automate evidence validation and control testing with Python.
- Identify compliance gaps and prioritize corrective actions.
- Maintain an AI system inventory and risk assessments.
- Generate compliance metrics and leadership dashboards.

## Technologies

- Python
- JSON
- CSV
- HTML and CSS
- Git and GitHub
- Automated unit testing

## Frameworks Explored

- NIST CSF 2.0
- NIST AI Risk Management Framework
- ISO/IEC 27001:2022
- ISO/IEC 42001:2023
- SOC 2
- PCI DSS
- DORA
- NIS2
- NYDFS Part 500

Framework mappings are illustrative and do not establish regulatory compliance or certification.

## Project Architecture

Synthetic Evidence → Common Control Catalog → Python Validation Engine → Control Assessment → Remediation Tracking → Compliance Dashboard

## Simulated Assessment Results

| Metric | Result |
|---|---:|
| Common controls | 8 |
| Simulated entities | 2 |
| Control tests | 16 |
| Passing controls | 11 |
| Identified gaps | 5 |
| Control pass rate | 68.8% |
| Automated software tests passed | 7/7 |

## Getting Started

Requires Python 3.10 or later.

Run the assessment:

```bash
python audit_engine.py --as-of 2026-12-28
```

Run the automated tests:

```bash
python -m unittest -v
```

Open index.html to view the generated compliance dashboard.

## Project Files

- audit_engine.py — Automated control assessment engine
- test_audit_engine.py — Automated software tests
- controls.csv — Common control catalog
- crosswalk.csv — Framework mapping
- evidence.json — Simulated audit evidence
- ai_inventory.csv — AI system inventory
- control_results.csv — Control assessment results
- remediation_queue.csv — Corrective action priorities
- summary.json — Compliance metrics
- index.html — Executive compliance dashboard

## Future Enhancements

- GRC platform API integrations
- Continuous control monitoring
- AI-assisted evidence classification with human oversight
- Automated remediation notifications
- CI/CD integration
- Expanded AI governance assessments

## Project Limitations

This is an AI-assisted educational prototype using synthetic evidence, not live enterprise integrations. Automated assessments support, rather than replace, professional auditor judgment. No live AI model is connected.

