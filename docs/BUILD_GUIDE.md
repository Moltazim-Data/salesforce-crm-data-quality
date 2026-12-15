# Build Guide – step by step

Org: your Salesforce Developer Edition / Trailhead Playground (Lightning, English).
Take a screenshot at every 📸 and save it in `screenshots/` with the given name.

---

## PHASE 1 – tonight (≈ 3 h)

### Step 1 – Run the cleaning script (15 min)
```bash
pip install pandas
python scripts/clean_crm_data.py
```
Result: `data/clean/` with clean files, rejected files and `data_quality_report.md`.
📸 `01_python_report.png` (terminal output)

### Step 2 – Create custom fields (45 min)
Setup → Object Manager → *Object* → Fields & Relationships → New

| Object | Field Label | Type | Settings |
|---|---|---|---|
| Account | External ID | Text(20) | ✅ Unique ✅ External ID |
| Contact | External ID | Text(20) | ✅ Unique ✅ External ID |
| Contact | Marketing Consent | Picklist | Values: Yes, No · Default: No |
| Opportunity | External ID | Text(20) | ✅ Unique ✅ External ID |
| Opportunity | Loss Reason | Picklist | Values: Price, Competitor, No budget |
| Opportunity | Product Line | Picklist | Washroom Hygiene, Mat Service, Workwear, Air Care, Cleanroom |

Picklist values to add on standard fields:
- Account → **Industry** → add `Office Services` (others exist)
- Account → **Type** → add `Customer` and `Partner`

📸 `02_custom_fields.png`

### Step 3 – Import Accounts (20 min)
Data Loader (desktop) or dataloader.io → **Upsert** → Account → `data/clean/accounts_clean.csv`
Match on: **External_ID__c**

| CSV column | Salesforce field |
|---|---|
| External_ID | External ID |
| Account_Name | Account Name |
| Industry | Industry |
| Billing_Street / PostalCode / City / Country | Billing Street / Zip / City / Country |
| Phone | Phone |
| Employees | Employees |
| Customer_Type | Type |

Expected: **44 successes, 0 errors**. 📸 `03_account_import.png`

### Step 4 – Import Contacts (20 min)
Upsert → Contact → `data/clean/contacts_clean.csv` → match on **External_ID__c**
Account lookup: map `Account_External_ID` → **Account** via **External ID** (Data Loader: `Account:External_ID__c`).

Map First_Name, Last_Name, Title, Email, Phone (→ Phone), Marketing_Consent (→ Marketing Consent). Leave **Language** unmapped.

Expected: **124 successes**. 📸 `04_contact_import.png`

### Step 5 – Two validation rules (30 min)
From `salesforce/validation-rules/validation_rules.md`: rules **1** (email) and **2** (postal code).
Test each one. 📸 `05_validation_email.png`, `06_validation_postal.png`

### Step 6 – First report (20 min)
Reports → New → **Contacts & Accounts** → filter `Email equals (blank)` → group by Account Name → Save as **"DQ – Contacts without email"** in a new folder **CRM Data Quality**.
Expected: 5 contacts. 📸 `07_report_missing_email.png`

### Step 7 – Push to GitHub (15 min) → see bottom of this file

---

## PHASE 2 – this week (≈ 5–6 h)

### Step 8 – Import Opportunities
Upsert → Opportunity → `opportunities_clean.csv` → External ID; Account via `Account:External_ID__c`.
Map Stage → **Stage**, Close_Date → **Close Date**, Amount, Product_Line, Loss_Reason.
Expected: **65 successes**. 📸 `08_opportunity_import.png`

### Step 9 – Remaining validation rules 3–6 + tests. 📸 one per rule

### Step 10 – Duplicate management
Setup → **Matching Rules**: activate *Standard Contact Matching Rule* and *Standard Account Matching Rule*.
Setup → **Duplicate Rules** → New → Contact → Name `Contact_Duplicate_Email`
- Action on Create: **Block** · Action on Edit: **Allow + Alert**
- Matching rule: Standard Contact Matching Rule → Activate
Test: create a contact with an existing name + email → blocked. 📸 `10_duplicate_rule.png`

Then review `accounts_rejected.csv`: for each possible duplicate decide **merge or keep**
(Accounts tab → open record → *Merge Accounts* if needed). Note your decisions in the README.

### Step 11 – Flow (automation)
Setup → Flows → New → **Record-Triggered Flow**
- Object: Opportunity · Trigger: created or updated
- Condition: `StageName Equals Closed Won` · *Only when a record is updated to meet the condition*
- Action: **Create Records** → Task
  - Subject: `Onboarding call`, WhatId: `{!$Record.Id}`, OwnerId: `{!$Record.OwnerId}`
  - ActivityDate: formula `{!$Flow.CurrentDate} + 3`, Priority: High
- Save as `Opportunity_Won_Create_Onboarding_Task` → Activate
Test: set one opportunity to Closed Won → task appears. 📸 `11_flow.png`, `12_flow_task.png`

### Step 12 – Security: permission set
Setup → Permission Sets → New → **CRM Data Steward**
- Object Settings: Account, Contact, Opportunity → Read, Create, Edit
- Field permissions: Marketing Consent → Read + Edit
Assign it to your user. 📸 `13_permission_set.png`

### Step 13 – Reports + dashboard
| Report | Type | Grouping / chart |
|---|---|---|
| DQ – Contacts without email | Contacts & Accounts | (done) |
| Pipeline by Stage | Opportunities | Group by Stage, sum Amount, bar chart |
| Won Revenue by Industry | Opportunities with Accounts | Filter Closed Won, group by Industry |
| Loss Reasons | Opportunities | Filter Closed Lost, group by Loss Reason, donut |
| Consent overview | Contacts & Accounts | Group by Marketing Consent |

Dashboard **"CRM Data Quality & Pipeline"** with 4–5 components. 📸 `14_dashboard.png`

### Step 14 – SOQL checks
Run the queries in `salesforce/soql/queries.soql` with Salesforce Inspector Reloaded.
📸 `15_soql.png`

### Step 15 – Fill the README results table with **your real numbers** from Salesforce.

---

## GitHub (commits under YOUR name only)
```bash
cd salesforce-crm-data-quality
git init
git config user.name "Abdelhamid Moltazim"
git config user.email "248902538+Moltazim-Data@users.noreply.github.com"
git add .
git commit -m "Salesforce CRM data quality project: data cleaning, import, validation"
git branch -M main
git remote add origin https://github.com/Moltazim-Data/salesforce-crm-data-quality.git
git push -u origin main
```
Create the empty repo first on github.com → New repository → `salesforce-crm-data-quality` → Public → no README.
