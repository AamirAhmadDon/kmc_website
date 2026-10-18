"""Run the KMC website-content ETL pipeline."""

import argparse
import logging
from pathlib import Path

from etl.config import CSV_PATH, PROJECT_ROOT
from etl.db import ensure_schema, get_engine
from etl.extract import extract
from etl.load import get_table_counts, load
from etl.transform import transform

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
LOGGER = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Load KMC website CSV content into PostgreSQL.")
    parser.add_argument(
        "--csv",
        type=Path,
        default=None,
        help="Path to website-contents.csv",
    )
    parser.add_argument("--dry-run", action="store_true", help="Transform only; do not connect to PostgreSQL")
    args = parser.parse_args()

    csv_path = args.csv or (Path(CSV_PATH) if CSV_PATH else None)
    if csv_path is None:
        csv_path = PROJECT_ROOT / "data" / "website-contents.csv"

    raw = extract(csv_path)
    LOGGER.info("Extracted %d source rows from %s", len(raw), csv_path)
    frames = transform(raw)
    LOGGER.info("Transformed row counts: %s", {name: len(frame) for name, frame in frames.items()})

    if args.dry_run:
        LOGGER.info("Dry run complete; database was not modified")
        return

    engine = get_engine()
    try:
        ensure_schema(engine)
        LOGGER.info("Rows before load: %s", get_table_counts(engine))
        load(engine, frames)
        LOGGER.info("Rows after load: %s", get_table_counts(engine))
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()