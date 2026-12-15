# Validation Rules

Setup → Object Manager → *Object* → Validation Rules → New

| # | Object | Rule Name | Error Condition Formula | Error Message | Error Location |
|---|---|---|---|---|---|
| 1 | Contact | `Consent_Requires_Email` | `AND(ISPICKVAL(Marketing_Consent__c, "Yes"), ISBLANK(Email))` | A contact with marketing consent needs an email address. | Email |
| 2 | Account | `Postal_Code_Required_AT` | `AND(BillingCountry = "Austria", ISBLANK(BillingPostalCode))` | Postal code is required for Austrian accounts. | Billing Zip/Postal Code |
| 3 | Account | `Postal_Code_Format_AT` | `AND(BillingCountry = "Austria", NOT(ISBLANK(BillingPostalCode)), NOT(REGEX(BillingPostalCode, "[0-9]{4}")))` | Austrian postal codes have 4 digits. | Billing Zip/Postal Code |
| 4 | Opportunity | `Loss_Reason_Required` | `AND(ISPICKVAL(StageName, "Closed Lost"), ISBLANK(TEXT(Loss_Reason__c)))` | Please select a loss reason before closing as lost. | Loss Reason |
| 5 | Opportunity | `Amount_Not_Negative` | `Amount < 0` | Amount cannot be negative. | Amount |
| 6 | Opportunity | `Closed_Won_Needs_Amount` | `AND(ISPICKVAL(StageName, "Closed Won"), OR(ISBLANK(Amount), Amount = 0))` | A won opportunity needs an amount. | Amount |

## Test each rule

| Rule | Test record | Expected |
|---|---|---|
| 1 | Contact with Marketing Consent = Yes and no email (Florian Winkler) | Error shown, record not saved |
| 2 | Account, Country = Austria, postal code empty | Error |
| 3 | Account, postal code `10100` | Error |
| 4 | Opportunity → Closed Lost, no Loss Reason | Error |
| 5 | Opportunity, Amount = -500 | Error |
| 6 | Opportunity → Closed Won, Amount empty | Error |

> Screenshot one error message per rule → `screenshots/`

## Design note – why rule 1 changed

The first version of rule 1 was an email **format** check (REGEX).
Testing showed that the standard Email field already rejects invalid formats (`anna@@test.at`, `anna@test`) before any validation rule runs, so the rule could never fire.
It was deactivated and replaced with `Consent_Requires_Email`: marketing consent without an email address cannot be used for campaigns. The data contained **3 such contacts**.
