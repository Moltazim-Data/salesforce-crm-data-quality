# Data Quality Report

## Summary

| Object | Raw rows | Ready to load | Needs review |
|---|---|---|---|
| Account | 49 | 44 | 5 |
| Contact | 141 | 124 | 17 |
| Opportunity | 69 | 65 | 4 |

## Checks

| Object | Check | Records |
|---|---|---|
| Account | Rows in raw file | 49 |
| Account | Industry values mapped to picklist | 7 |
| Account | Country values standardised | 6 |
| Account | Phone numbers normalised (E.164 style) | 6 |
| Account | Missing postal code (flagged, kept) | 3 |
| Account | Possible duplicate accounts held back for review | 5 |
| Contact | Rows in raw file | 141 |
| Contact | Name casing fixed | 6 |
| Contact | Consent values standardised | 4 |
| Contact | Consent empty -> treated as No consent (GDPR-safe) | 2 |
| Contact | Missing email (flagged, kept) | 5 |
| Contact | Rejected: Invalid email | 7 |
| Contact | Rejected: Missing last name (required field) | 4 |
| Contact | Rejected: Duplicate contact (same email) | 4 |
| Contact | Rejected: Account not found (orphan) | 2 |
| Opportunity | Rows in raw file | 69 |
| Opportunity | Stage values mapped to picklist | 3 |
| Opportunity | Close dates converted to YYYY-MM-DD | 4 |
| Opportunity | Rejected: Closed Lost without loss reason | 3 |
| Opportunity | Rejected: Missing/invalid amount | 1 |
