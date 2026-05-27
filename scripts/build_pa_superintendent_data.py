import json
from pathlib import Path

import pandas as pd


DATA_FILE = Path("data/2025-26 professional personnel individual staff.xlsx")
DOCS_DIR = Path("docs")
DOCS_DIR.mkdir(exist_ok=True)

OUT_CSV = DOCS_DIR / "superintendent_salaries.csv"
OUT_JSON = DOCS_DIR / "superintendent_salaries.json"


SUPERINTENDENT_ASSIGNMENTS = [
    "Superintendent",
    "Acting Superintendent",
    "Substitute Superintendent",
]


def ordinal(n):
    n = int(n)

    if 10 <= n % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")

    return f"{n}{suffix}"


def clean_suffix(value):
    if pd.isna(value):
        return ""

    value = str(value).strip()

    if value.upper() in ["JR", "JR."]:
        return "Jr."

    if value.upper() in ["II", "III", "IV"]:
        return value.upper()

    return value.title()


def clean_middle_name(value):
    if pd.isna(value):
        return ""

    value = str(value).strip().title()

    if len(value) == 1:
        return value + "."

    return value


def pick_column(df, options):
    for option in options:
        if option in df.columns:
            return option

    return None


def build_full_name(df):
    first_col = pick_column(df, ["First Name", "FirstName"])
    middle_col = pick_column(df, ["Middle Name", "MiddleName"])
    last_col = pick_column(df, ["Last Name", "LastName"])
    suffix_col = pick_column(df, ["Suffix"])

    df["first_name_clean"] = df[first_col].fillna("").astype(str).str.strip().str.title()
    df["middle_name_clean"] = df[middle_col].apply(clean_middle_name) if middle_col else ""
    df["last_name_clean"] = df[last_col].fillna("").astype(str).str.strip().str.title()
    df["suffix_clean"] = df[suffix_col].apply(clean_suffix) if suffix_col else ""

    df["full_name"] = (
        df["first_name_clean"] + " " +
        df["middle_name_clean"] + " " +
        df["last_name_clean"] + " " +
        df["suffix_clean"]
    )

    df["full_name"] = df["full_name"].str.replace(r"\s+", " ", regex=True).str.strip()

    return df


def main():
    print(f"Reading {DATA_FILE} ...")

    df = pd.read_excel(DATA_FILE)
    df.columns = df.columns.str.strip()

    print(f"Loaded rows: {len(df):,}")

    for col in [
        "Annual Salary",
        "Years In ED",
        "Years In LEA",
        "FTE%",
    ]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in [
        "LEAType Description",
        "LEAName",
        "LEACounty",
        "Assignment Description",
        "Position Description",
        "EDF Category",
        "Status",
        "Primary Assignment",
        "Degree Description",
    ]:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str).str.strip()

    supers = df[
        (df["LEAType Description"] == "School District")
        &
        (df["Assignment Description"].isin(SUPERINTENDENT_ASSIGNMENTS))
        &
        (df["Position Description"] == "Chief School Administrator")
        &
        (df["EDF Category"] == "LEAADM")
    ].copy()

    supers = build_full_name(supers)

    assignment_priority = {
        "Superintendent": 1,
        "Acting Superintendent": 2,
        "Substitute Superintendent": 3,
    }

    status_priority = {
        "Active": 1,
        "Other": 2,
    }

    supers["assignment_priority"] = supers["Assignment Description"].map(assignment_priority).fillna(99)
    supers["status_priority"] = supers["Status"].map(status_priority).fillna(99)

    # Keep one row per district.
    # Prefer exact Superintendent over Acting/Substitute, then Active over Other, then highest salary.
    supers = supers.sort_values(
        by=["assignment_priority", "status_priority", "Annual Salary"],
        ascending=[True, True, False],
    )

    supers = supers.drop_duplicates(subset=["AUN", "LEAName"], keep="first").copy()

    supers = supers.sort_values("Annual Salary", ascending=False).copy()

    supers["state_salary_rank"] = supers["Annual Salary"].rank(
        ascending=False,
        method="min"
    ).astype(int)

    supers["county_salary_rank"] = supers.groupby("LEACounty")["Annual Salary"].rank(
        ascending=False,
        method="min"
    ).astype(int)

    output_cols = [
        "AUN",
        "LEAName",
        "LEACounty",
        "full_name",
        "Annual Salary",
        "state_salary_rank",
        "county_salary_rank",
        "Degree Description",
        "Years In ED",
        "Years In LEA",
        "FTE%",
        "Status",
        "Assignment Description",
        "Position Description",
        "EDF Category",
        "Primary Assignment",
    ]

    output_cols = [col for col in output_cols if col in supers.columns]

    out = supers[output_cols].copy()

    out = out.rename(columns={
        "AUN": "aun",
        "LEAName": "lea_name",
        "LEACounty": "lea_county",
        "Annual Salary": "annual_salary",
        "Degree Description": "degree_description",
        "Years In ED": "years_in_ed",
        "Years In LEA": "years_in_lea",
        "FTE%": "fte_percent",
        "Status": "status",
        "Assignment Description": "assignment_description",
        "Position Description": "position_description",
        "EDF Category": "edf_category",
        "Primary Assignment": "primary_assignment",
    })

    out["annual_salary_formatted"] = out["annual_salary"].apply(
        lambda x: f"${int(x):,}" if pd.notna(x) else ""
    )

    out["state_salary_rank_ordinal"] = out["state_salary_rank"].apply(ordinal)
    out["county_salary_rank_ordinal"] = out["county_salary_rank"].apply(ordinal)

    out.to_csv(OUT_CSV, index=False)

    records = out.to_dict(orient="records")
    OUT_JSON.write_text(json.dumps(records, indent=2), encoding="utf-8")

    print(f"Wrote {OUT_CSV}")
    print(f"Wrote {OUT_JSON}")
    print()
    print(f"Filtered superintendent rows after one-per-district cleanup: {len(out):,}")
    print(f"Unique districts: {out['lea_name'].nunique():,}")
    print(f"Unique counties: {out['lea_county'].nunique():,}")
    print()
    print("Top 10 by salary:")
    print(
        out[
            [
                "state_salary_rank",
                "lea_name",
                "lea_county",
                "full_name",
                "annual_salary_formatted",
                "assignment_description",
                "status",
            ]
        ].head(10).to_string(index=False)
    )


if __name__ == "__main__":
    main()
