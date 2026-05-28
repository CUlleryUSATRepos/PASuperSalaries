# Pennsylvania Superintendent Salaries Dashboard

This project publishes a searchable database and reporter copy generator for Pennsylvania public school district superintendent salary data.

The site has two main pages:

- **Database dashboard:** Search, filter and browse superintendent salary records.
- **Reporter top 10 generator:** Select counties and generate a copy-ready top 10 list for a story.

## Live pages

Main database:

https://culleryusatrepos.github.io/PASuperSalaries/

Reporter top 10 generator:

https://culleryusatrepos.github.io/PASuperSalaries/reporter_top10.html

## How to use the database dashboard

Open the main dashboard page:

https://culleryusatrepos.github.io/PASuperSalaries/

Use the search and filter tools to narrow the data by county, district, superintendent, assignment title or status.

The table can be used to compare superintendent salary records across Pennsylvania public school districts. The dashboard is meant as a quick lookup tool for reporters who need to identify high salaries, compare districts or find records from specific counties.

To move from the database to the story-writing tool, click:

**Open reporter top 10 generator**

## How to use the reporter top 10 generator

Open the reporter generator page:

https://culleryusatrepos.github.io/PASuperSalaries/reporter_top10.html

The generator lets a reporter:

1. Select one or more counties.
2. Choose what to rank by.
3. Choose which details should appear in each bullet.
4. Generate a copy-ready list.
5. Copy the output as HTML, plain bullets, or formatted headline plus bullets.

The **Copy headline + bullets** button is usually the best option for pasting into a document editor because it preserves the headline and bullet formatting.

The **Copy HTML** button is useful if the list will be pasted into a web CMS or HTML editor.

The **Copy bullet list** button copies a plain-text version.

To return to the full database, click:

**Back to database**

## Source data

The source files came from the Pennsylvania Department of Education's Professional and Support Personnel data page, specifically the **Individual Staff Reports** section:

https://www.pa.gov/agencies/education/data-and-reporting/school-staff/professional-and-support-personnel#accordion-945bbf16e1-item-a76e74f49e

This project used the 2025-26 professional personnel individual staff file:

`2025-26 professional personnel individual staff.xlsx`

## Data universe

The dashboard focuses on Pennsylvania public school districts with a listed chief school administrator in the 2025-26 professional personnel individual staff file.

The filtered dashboard includes rows where the source data identified the person as:

- `Superintendent`
- `Acting Superintendent`
- `Substitute Superintendent`

and where the position was listed as:

- `Chief School Administrator`

The source file had 499 school district LEAs. The dashboard includes 497 public school district chief school administrator rows. Morrisville Borough SD and Northern Cambria SD appeared in the school district universe but did not have a chief school administrator row in the source file used for this dashboard.

## Data files

The dashboard is powered by these cleaned files in the `docs` folder:

- `docs/superintendent_salaries.csv`
- `docs/superintendent_salaries.json`

The public GitHub Pages site reads from the JSON file.

The original Excel file is kept locally in the `data` folder and is not required for the public GitHub Pages site to run.

## Project structure

PASuperSalaries/
  docs/
    index.html
    reporter_top10.html
    superintendent_salaries.csv
    superintendent_salaries.json
  scripts/
    build_pa_superintendent_data.py
    diagnose_pa_superintendent_filter.py
  data/
    2025-26 professional personnel individual staff.xlsx
  README.md

## Rebuilding the data

After downloading or replacing the source Excel file, place it in the `data` folder:

data/2025-26 professional personnel individual staff.xlsx

Then run:

python scripts/build_pa_superintendent_data.py

That script creates updated CSV and JSON files in the `docs` folder.

## Local testing

Because the HTML pages load local JSON data, they should be tested with a local server instead of opening the files directly.

From the project root, run:

python -m http.server 8000

Then open:

http://localhost:8000/docs/index.html

or:

http://localhost:8000/docs/reporter_top10.html

Stop the local server with Ctrl+C.

## Publishing updates

After editing files, commit and push to GitHub:

git status
git add docs scripts README.md
git commit -m "Update dashboard"
git push origin main

GitHub Pages will rebuild from the `docs` folder.
