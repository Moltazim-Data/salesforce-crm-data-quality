# Salesforce CRM Data Quality & Reporting

End-to-end Salesforce admin project: from a messy CRM export to a clean, validated and reportable Salesforce org.

**Scenario:** a (fictional) Austrian B2B service company is moving its customer data into Salesforce.
The export contains duplicates, invalid emails, unmapped picklist values, wrong date and phone formats and missing required fields.
Goal: load only trustworthy data, stop new bad data at entry, and give sales a reliable pipeline view.

> Dataset is synthetic – no real customer data.

---

## What this project covers

| Area | What I do | Salesforce feature | Status |
|---|---|---|---|
| Data cleaning | Standardised industry, country, phone, names, consent, dates; flagged duplicates and orphans | Python (pandas) | ✅ Done |
| Data model | External IDs, consent and loss-reason fields, picklist values | Object Manager, custom fields | ✅ Done |
| Data load | Upsert of Accounts → Contacts → Opportunities with parent lookup via External ID | dataloader.io | 🔄 In progress |
| Data quality at entry | 6 validation rules (email, postal code, loss reason, amounts) | Validation Rules | 🔄 In progress |
| Duplicates | Matching + duplicate rules, manual review of possible duplicate accounts | Duplicate Management | ⏳ Planned |
| Automation | Task created automatically when an opportunity is won | Record-Triggered Flow | ⏳ Planned |
| Security | Least-privilege permission set for a data steward role | Permission Sets, FLS | ⏳ Planned |
| Reporting | Data-quality and pipeline reports + dashboard | Reports & Dashboards | 🔄 In progress |
| Checks | SOQL queries for gaps and KPIs | SOQL, Salesforce Inspector | ⏳ Planned |

---

## Process

```
Raw CSV export ──► Python cleaning ──► clean files ──► Upsert (External ID) ──► Salesforce
                         │                                                        │
                         └──► rejected files (human review)        validation + duplicate rules
                                                                                  │
                                                                   Flow · Reports · Dashboard
```

---

## Results

### Before load (Python cleaning)

| Object | Raw rows | Ready to load | Needs review |
|---|---|---|---|
| Account | 49 | 44 | 5 |
| Contact | 141 | 124 | 17 |
| Opportunity | 69 | 65 | 4 |

Full list of checks: [`data/clean/data_quality_report.md`](data/clean/data_quality_report.md)

### In Salesforce  *(updated as each step is built)*

| Check | Result |
|---|---|
| Accounts loaded | **44 / 44** ✅ |
| Contacts loaded | **124 / 124** ✅ (linked to accounts via External ID lookup) |
| Opportunities loaded | __ / 65 |
| Load errors | **0** |
| Validation rules tested | __ / 6 |
| Possible duplicate accounts reviewed | __ merged / __ kept |
| Open pipeline (€) | __ |

---

## Screenshots

| | |
|---|---|
| Account upsert – 44 / 0 errors | ![](screenshots/03_account_import_44_successes.png) |
| Contact mapping – Account lookup via External ID | ![](screenshots/04a_contact_mapping_account_lookup.png) |
| Contact upsert – 124 / 0 errors | ![](screenshots/04_contact_import_124_successes.png) |
| Custom fields (Opportunity) | ![](screenshots/02a_opportunity_external_id_loss_reason.png) |
| Validation rule | `screenshots/05_validation_email.png` |
| Duplicate rule | `screenshots/10_duplicate_rule.png` |
| Flow | `screenshots/11_flow.png` |
| Dashboard | `screenshots/14_dashboard.png` |

<!-- Replace the table above with images, e.g. ![Dashboard](screenshots/14_dashboard.png) -->

---

## Key decisions

- **Upsert on External ID** instead of insert → reloads never create duplicates.
- **Empty consent = No consent** → GDPR-safe default for marketing lists.
- **Possible duplicates are not auto-deleted** → same name with different legal form (GmbH vs. KG) can be two real companies; reviewed manually.
- **Reject instead of guess** → records missing required data go to a review file, not into the CRM.

---

## Repository

```
data/raw/        messy source exports
data/clean/      clean files, rejected records, quality report
data/load/       load files with Salesforce API headers (auto-mapping)
scripts/         clean_crm_data.py
salesforce/      validation rules, SOQL queries
docs/            BUILD_GUIDE.md (step-by-step setup)
screenshots/     evidence from the org
```

## Run

```bash
pip install -r requirements.txt
python scripts/clean_crm_data.py
```

---

**Author:** Abdelhamid Moltazim · Vienna · [Trailblazer profile](https://www.salesforce.com/trailblazer/abdelhamid-moltazim) · Preparing for Salesforce Certified Platform Administrator
