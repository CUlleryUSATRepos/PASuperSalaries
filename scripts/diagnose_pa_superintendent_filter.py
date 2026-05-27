from pathlib import Path
import pandas as pd

DATA_FILE = Path("data/2025-26 professional personnel individual staff.xlsx")

SUPER_ASSIGNMENTS = [
    "Superintendent",
    "Acting Superintendent",
    "Substitute Superintendent",
]

df = pd.read_excel(DATA_FILE)
df.columns = df.columns.str.strip()

for col in df.columns:
    if df[col].dtype == "object":
        df[col] = df[col].fillna("").astype(str).str.strip()

print(f"Total rows: {len(df):,}")
print()

# 1. All school district rows
school_district_rows = df[df["LEAType Description"] == "School District"].copy()
school_district_leas = set(school_district_rows["LEAName"].dropna().unique())

print("STEP 1: LEAType Description == School District")
print(f"Rows: {len(school_district_rows):,}")
print(f"Unique LEAName: {len(school_district_leas):,}")
print()

# 2. LEAName ends with " SD"
sd_name_rows = df[df["LEAName"].astype(str).str.endswith(" SD", na=False)].copy()
sd_name_leas = set(sd_name_rows["LEAName"].dropna().unique())

print('STEP 2: LEAName ends with " SD"')
print(f"Rows: {len(sd_name_rows):,}")
print(f"Unique LEAName: {len(sd_name_leas):,}")
print()

print("Difference between School District LEAType and LEAName ending in SD:")
print(f'In LEAType School District but NOT ending " SD": {len(school_district_leas - sd_name_leas):,}')
for name in sorted(school_district_leas - sd_name_leas):
    print(f"  LEAType-only: {name}")

print(f'Ending " SD" but NOT LEAType School District: {len(sd_name_leas - school_district_leas):,}')
for name in sorted(sd_name_leas - school_district_leas):
    print(f"  SD-name-only: {name}")
print()

# 3. School district + CSA position
csa_rows = school_district_rows[
    school_district_rows["Position Description"] == "Chief School Administrator"
].copy()
csa_leas = set(csa_rows["LEAName"].dropna().unique())

print('STEP 3: School District + Position Description == "Chief School Administrator"')
print(f"Rows: {len(csa_rows):,}")
print(f"Unique LEAName: {len(csa_leas):,}")
print(f"Lost from Step 1: {len(school_district_leas - csa_leas):,}")
for name in sorted(school_district_leas - csa_leas):
    print(f"  Lost at CSA position filter: {name}")
print()

# 4. School district + CSA + LEAADM
leaadm_rows = csa_rows[csa_rows["EDF Category"] == "LEAADM"].copy()
leaadm_leas = set(leaadm_rows["LEAName"].dropna().unique())

print('STEP 4: School District + CSA + EDF Category == "LEAADM"')
print(f"Rows: {len(leaadm_rows):,}")
print(f"Unique LEAName: {len(leaadm_leas):,}")
print(f"Lost from Step 3: {len(csa_leas - leaadm_leas):,}")
for name in sorted(csa_leas - leaadm_leas):
    print(f"  Lost at LEAADM filter: {name}")
print()

# 5. School district + CSA + LEAADM + superintendent assignments
super_rows = leaadm_rows[
    leaadm_rows["Assignment Description"].isin(SUPER_ASSIGNMENTS)
].copy()
super_leas = set(super_rows["LEAName"].dropna().unique())

print("STEP 5: School District + CSA + LEAADM + Superintendent/Acting/Substitute Superintendent")
print(f"Rows: {len(super_rows):,}")
print(f"Unique LEAName: {len(super_leas):,}")
print(f"Lost from Step 4: {len(leaadm_leas - super_leas):,}")
for name in sorted(leaadm_leas - super_leas):
    print(f"  Lost at assignment filter: {name}")
print()

# 6. What chief admin assignment descriptions exist?
print("Assignment descriptions for School District + CSA + LEAADM:")
print(
    leaadm_rows["Assignment Description"]
    .value_counts(dropna=False)
    .to_string()
)
print()

# 7. Print all CSA/LEAADM rows for missing districts
missing_from_expected = sorted(school_district_leas - super_leas)

print("DETAILS FOR DISTRICTS THAT ARE SCHOOL DISTRICTS BUT DID NOT SURVIVE FINAL FILTER:")
if not missing_from_expected:
    print("None")
else:
    detail_cols = [
        "LEAName",
        "LEACounty",
        "Status",
        "First Name",
        "Middle Name",
        "Last Name",
        "Assignment Description",
        "Position Description",
        "EDF Category",
        "Primary Assignment",
        "Annual Salary",
        "FTE%",
    ]
    detail_cols = [col for col in detail_cols if col in df.columns]

    details = school_district_rows[
        school_district_rows["LEAName"].isin(missing_from_expected)
    ][detail_cols].copy()

    print(details.to_string(index=False))

print()
print("DONE")
