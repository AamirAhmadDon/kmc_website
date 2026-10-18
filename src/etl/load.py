"""Transactional, repeatable load into the kmc schema."""

import pandas as pd
from sqlalchemy import Engine, text

TABLES = {
    "content": "content",
    "media": "media",
    "category": "content_category",
    "department": "content_department",
    "ward": "content_ward",
}


def get_table_counts(engine: Engine) -> dict[str, int]:
    with engine.connect() as connection:
        return {
            key: connection.execute(text(f"SELECT COUNT(*) FROM kmc.{table}")).scalar_one()
            for key, table in TABLES.items()
        }


def load(engine: Engine, frames: dict[str, pd.DataFrame]) -> None:
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE TABLE kmc.content RESTART IDENTITY CASCADE"))
        frames["content"].to_sql(
            "content", connection, schema="kmc", if_exists="append", index=False,
            method="multi", chunksize=500,
        )

        content_ids = pd.read_sql(
            text("SELECT content_id, slug FROM kmc.content"), connection
        ).set_index("slug")["content_id"]

        for key in ("media", "category", "department", "ward"):
            child = frames[key].copy()
            if child.empty:
                continue
            child["content_id"] = child["slug"].map(content_ids)
            if child["content_id"].isna().any():
                raise ValueError(f"Could not map every {key} row to a content_id")
            child = child.drop(columns="slug")
            target = TABLES[key]
            child.to_sql(
                target, connection, schema="kmc", if_exists="append", index=False,
                method="multi", chunksize=500,
            )