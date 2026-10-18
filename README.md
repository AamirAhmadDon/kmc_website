# KMC Website Content ETL

Extracts, transforms, and loads Kathmandu Metropolitan City website content from a locally supplied scraped CSV into PostgreSQL. This repository contains code and schema only; scraped records are excluded because they may contain personal information.

## Prerequisites

- Python 3.10 or newer
- PostgreSQL 13 or newer, with permission to create the `kmc` schema and tables
- Bash or PowerShell

Clone the repository, create the project virtual environment, and activate it.

```bash
git clone https://github.com/<your-user>/<repo>.git
cd <repo>
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate with:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies and install the package in editable mode:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

## Database setup

Create the database (for example, from a PostgreSQL command prompt):

```powershell
createdb kmc_db
```

Copy `.env.example` to `.env`, then set `DATABASE_URL` to your local PostgreSQL credentials and `CSV_PATH` to your local CSV path. Never commit `.env` or the CSV.

The CSV is not included in this repository. Obtain an authorized copy separately, then either place it at the path configured in `CSV_PATH` or pass the path with `--csv`.

## Run

From the `kmc-etl` directory, with the virtual environment active:

```powershell
python -m etl.main
```

You can override the configured CSV path for one run:

```bash
python -m etl.main --csv ./website-contents.csv
```

To validate extraction and transformations without connecting to PostgreSQL:

```powershell
python -m etl.main --dry-run
python -m unittest discover -s tests
```

The pipeline logs row counts before and after loading. The content table keeps the row with the latest non-placeholder publication date for each normalized slug. Media and junction associations are collected from all source rows for that slug. Since `content_category` uses a composite primary key, a missing subcategory for a present category is stored as an empty string; rows with no category are omitted from that junction.

## Data is not included

**The scraped CSV is intentionally excluded from this repository. It may contain personally identifiable information, including names, phone numbers, and beneficiary lists. See `.gitignore` for the exclusion rules. Obtain the data separately from an authorized source and set `CSV_PATH` in your local `.env`.**

## Re-running

Each run truncates and reloads the target tables using `TRUNCATE ... RESTART IDENTITY CASCADE`. Re-running is predictable against a scratch database, but deletes the existing target data. Do not point this ETL at a production database.

## License

Code is MIT-licensed. Data obtained separately remains the property of the Kathmandu Metropolitan City and is subject to its terms of use.

## Sanity check

```sql
SELECT 'content' AS table_name, COUNT(*) FROM kmc.content
UNION ALL SELECT 'media', COUNT(*) FROM kmc.media
UNION ALL SELECT 'content_category', COUNT(*) FROM kmc.content_category
UNION ALL SELECT 'content_department', COUNT(*) FROM kmc.content_department
UNION ALL SELECT 'content_ward', COUNT(*) FROM kmc.content_ward;
```