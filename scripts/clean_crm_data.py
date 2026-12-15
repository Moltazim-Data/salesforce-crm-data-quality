"""
Clean raw CRM exports before loading them into Salesforce.

Usage:
    python scripts/clean_crm_data.py

Reads  : data/raw/accounts_raw.csv, contacts_raw.csv, opportunities_raw.csv
Writes : data/clean/*_clean.csv      -> ready for Data Loader / Data Import Wizard
         data/clean/*_rejected.csv   -> records that need a human decision
         data/clean/data_quality_report.md
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

INDUSTRY_MAP = {
    "hospitality": "Hospitality", "hotel/gastro": "Hospitality",
    "healthcare": "Healthcare", "health care": "Healthcare", "medical": "Healthcare",
    "retail": "Retail", "handel": "Retail",
    "manufacturing": "Manufacturing", "produktion": "Manufacturing",
    "office services": "Office Services", "office": "Office Services",
    "education": "Education", "schule": "Education",
}
COUNTRY_MAP = {"at": "Austria", "austria": "Austria", "österreich": "Austria", "oesterreich": "Austria"}
CONSENT_MAP = {"yes": "Yes", "y": "Yes", "ja": "Yes", "no": "No", "nein": "No"}
STAGES = ["Prospecting", "Qualification", "Needs Analysis", "Proposal/Price Quote",
          "Negotiation/Review", "Closed Won", "Closed Lost"]
STAGE_MAP = {"won": "Closed Won", "lost": "Closed Lost", "angebot": "Proposal/Price Quote"}
EMAIL_RE = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")

report = []


def log(obj, check, n):
    report.append((obj, check, int(n)))


def norm_name(s: str) -> str:
    """Key used to detect duplicate company names."""
    s = str(s).lower().strip()
    s = re.sub(r"\b(gmbh & co kg|gmbh|ag|kg)\b", "", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_phone(p: str) -> str:
    p = str(p).strip()
    if not p or p == "nan":
        return ""
    digits = re.sub(r"[^\d+]", "", p)
    if digits.startswith("0"):
        digits = "+43" + digits[1:]
    return digits


# ---------------- Accounts ----------------
acc = pd.read_csv(RAW / "accounts_raw.csv", dtype=str).fillna("")
log("Account", "Rows in raw file", len(acc))

acc["Account_Name"] = acc["Account_Name"].str.strip()
before = acc["Industry"].copy()
acc["Industry"] = acc["Industry"].map(lambda v: INDUSTRY_MAP.get(v.strip().lower(), v))
log("Account", "Industry values mapped to picklist", (before != acc["Industry"]).sum())

before = acc["Billing_Country"].copy()
acc["Billing_Country"] = acc["Billing_Country"].map(lambda v: COUNTRY_MAP.get(v.strip().lower(), v))
log("Account", "Country values standardised", (before != acc["Billing_Country"]).sum())

before = acc["Phone"].copy()
acc["Phone"] = acc["Phone"].map(norm_phone)
log("Account", "Phone numbers normalised (E.164 style)", (before.str.replace(" ", "") != acc["Phone"]).sum())

log("Account", "Missing postal code (flagged, kept)", (acc["Billing_PostalCode"] == "").sum())

acc["_key"] = acc["Account_Name"].map(norm_name) + "|" + acc["Billing_City"].str.lower()
dup_mask = acc.duplicated("_key", keep="first")
acc_dups = acc[dup_mask].copy()
master = acc[~dup_mask].set_index("_key")["External_ID"]
acc_dups["Duplicate_Of"] = acc_dups["_key"].map(master)
acc_dups["Reject_Reason"] = "Possible duplicate account (same name ignoring legal form + same city) - review"
acc_clean = acc[~dup_mask].drop(columns="_key")
log("Account", "Possible duplicate accounts held back for review", len(acc_dups))

# map duplicate IDs -> master IDs so child records follow the surviving account
id_remap = dict(zip(acc_dups["External_ID"], acc_dups["Duplicate_Of"]))

# ---------------- Contacts ----------------
con = pd.read_csv(RAW / "contacts_raw.csv", dtype=str).fillna("")
log("Contact", "Rows in raw file", len(con))

con["Account_External_ID"] = con["Account_External_ID"].replace(id_remap)
before = con["First_Name"] + con["Last_Name"]
con["First_Name"] = con["First_Name"].str.strip().str.title()
con["Last_Name"] = con["Last_Name"].str.strip().str.title()
log("Contact", "Name casing fixed", (before != con["First_Name"] + con["Last_Name"]).sum())

con["Email"] = con["Email"].str.strip().str.lower()
bad_email = (con["Email"] != "") & ~con["Email"].str.match(EMAIL_RE)
before = con["Marketing_Consent"].copy()
con["Marketing_Consent"] = con["Marketing_Consent"].map(lambda v: CONSENT_MAP.get(v.strip().lower(), ""))
log("Contact", "Consent values standardised", (before != con["Marketing_Consent"]).sum())
log("Contact", "Consent empty -> treated as No consent (GDPR-safe)", (con["Marketing_Consent"] == "").sum())
con.loc[con["Marketing_Consent"] == "", "Marketing_Consent"] = "No"

con["Phone"] = con["Phone"].map(norm_phone)

reasons = pd.Series("", index=con.index)
reasons[con["Last_Name"] == ""] = "Missing last name (required field)"
reasons[(reasons == "") & bad_email] = "Invalid email"
reasons[(reasons == "") & ~con["Account_External_ID"].isin(acc_clean["External_ID"])] = "Account not found (orphan)"

dup_c = (con["Email"] != "") & con.duplicated(["Email"], keep="first")
reasons[(reasons == "") & dup_c] = "Duplicate contact (same email)"

con_rej = con[reasons != ""].assign(Reject_Reason=reasons[reasons != ""])
con_clean = con[reasons == ""]
log("Contact", "Missing email (flagged, kept)", (con_clean["Email"] == "").sum())
for r, n in con_rej["Reject_Reason"].value_counts().items():
    log("Contact", f"Rejected: {r}", n)

# ---------------- Opportunities ----------------
opp = pd.read_csv(RAW / "opportunities_raw.csv", dtype=str).fillna("")
log("Opportunity", "Rows in raw file", len(opp))
opp["Account_External_ID"] = opp["Account_External_ID"].replace(id_remap)

before = opp["Stage"].copy()
opp["Stage"] = opp["Stage"].map(lambda v: STAGE_MAP.get(v.strip().lower(), v.strip()))
log("Opportunity", "Stage values mapped to picklist", (before != opp["Stage"]).sum())


def parse_amount(v):
    v = str(v).strip()
    if not v:
        return None
    v = v.replace(".", "").replace(",", ".") if "," in v else v
    try:
        return float(v)
    except ValueError:
        return None


opp["Amount_num"] = opp["Amount"].map(parse_amount)
before = opp["Close_Date"].copy()
opp["Close_Date"] = pd.to_datetime(opp["Close_Date"], errors="coerce", format="mixed", dayfirst=False)
# German format dd.mm.yyyy needs dayfirst
ger = before.str.contains(r"^\d{2}\.\d{2}\.\d{4}$")
opp.loc[ger, "Close_Date"] = pd.to_datetime(before[ger], format="%d.%m.%Y")
opp["Close_Date"] = opp["Close_Date"].dt.strftime("%Y-%m-%d")
log("Opportunity", "Close dates converted to YYYY-MM-DD", (before != opp["Close_Date"]).sum())

reasons = pd.Series("", index=opp.index)
reasons[opp["Amount_num"].isna()] = "Missing/invalid amount"
reasons[(reasons == "") & (opp["Amount_num"] < 0)] = "Negative amount"
reasons[(reasons == "") & ~opp["Stage"].isin(STAGES)] = "Stage not in picklist"
reasons[(reasons == "") & (opp["Stage"] == "Closed Lost") & (opp["Loss_Reason"] == "")] = "Closed Lost without loss reason"

opp["Amount"] = opp["Amount_num"].map(lambda x: "" if pd.isna(x) else f"{x:.2f}")
opp = opp.drop(columns="Amount_num")
opp_rej = opp[reasons != ""].assign(Reject_Reason=reasons[reasons != ""])
opp_clean = opp[reasons == ""]
for r, n in opp_rej["Reject_Reason"].value_counts().items():
    log("Opportunity", f"Rejected: {r}", n)

# ---------------- Write ----------------
acc_clean.to_csv(CLEAN / "accounts_clean.csv", index=False)
acc_dups.drop(columns="_key").to_csv(CLEAN / "accounts_rejected.csv", index=False)
con_clean.to_csv(CLEAN / "contacts_clean.csv", index=False)
con_rej.to_csv(CLEAN / "contacts_rejected.csv", index=False)
opp_clean.to_csv(CLEAN / "opportunities_clean.csv", index=False)
opp_rej.to_csv(CLEAN / "opportunities_rejected.csv", index=False)

summary = [
    ("Account", len(acc), len(acc_clean), len(acc_dups)),
    ("Contact", len(con), len(con_clean), len(con_rej)),
    ("Opportunity", len(opp), len(opp_clean), len(opp_rej)),
]
lines = ["# Data Quality Report", "", "## Summary", "",
         "| Object | Raw rows | Ready to load | Needs review |", "|---|---|---|---|"]
lines += [f"| {o} | {r} | {c} | {x} |" for o, r, c, x in summary]
lines += ["", "## Checks", "", "| Object | Check | Records |", "|---|---|---|"]
lines += [f"| {o} | {c} | {n} |" for o, c, n in report]
(CLEAN / "data_quality_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

for o, r, c, x in summary:
    print(f"{o:12s} raw={r:4d}  clean={c:4d}  review={x:3d}")
print("Report: data/clean/data_quality_report.md")
