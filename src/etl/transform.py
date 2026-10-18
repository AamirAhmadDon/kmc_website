"""Clean source rows and build content and relationship frames."""

import re

import pandas as pd

CONTENT_COLUMNS = [
    "slug",
    "title_np",
    "title_en",
    "content_np",
    "content_en",
    "status",
    "published_at",
]
MEDIA_PATTERN = re.compile(r"\r?\n|\|")


def _clean_value(value: object) -> object:
    if isinstance(value, str):
        stripped = value.strip()
        return stripped or None
    return value


def transform(source: pd.DataFrame) -> dict[str, pd.DataFrame]:
    frame = source.copy()
    frame = frame.apply(lambda column: column.map(_clean_value))

    required = {"slug", "published_at", "media_paths"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

    frame["slug"] = frame["slug"].map(
        lambda value: value.lower().strip() if isinstance(value, str) else value
    )
    frame = frame[frame["slug"].notna() & frame["slug"].ne("")].copy()

    published_at = pd.to_datetime(
        frame["published_at"], format="%Y-%m-%d %H:%M:%S", errors="coerce", utc=True
    )
    placeholder = frame["published_at"].eq("1970-01-01 00:00:00")
    frame["published_at"] = published_at.mask(placeholder)

    content = (
        frame.sort_values("published_at", na_position="first", kind="stable")
        .drop_duplicates(subset="slug", keep="last")[CONTENT_COLUMNS]
        .reset_index(drop=True)
    )

    media_rows: list[dict[str, str]] = []
    for row in frame[["slug", "media_paths"]].itertuples(index=False):
        paths = MEDIA_PATTERN.split(row.media_paths) if isinstance(row.media_paths, str) else []
        media_rows.extend(
            {"slug": row.slug, "media_path": path.strip()}
            for path in paths
            if path.strip()
        )
    media = pd.DataFrame(media_rows, columns=["slug", "media_path"]).drop_duplicates()

    category = frame.loc[frame["category"].notna(), ["slug", "category", "subcategory"]].copy()
    category["subcategory"] = category["subcategory"].fillna("")
    category = category.drop_duplicates().reset_index(drop=True)

    department = (
        frame.loc[frame["department"].notna(), ["slug", "department"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    ward = (
        frame.loc[frame["ward"].notna(), ["slug", "ward"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    return {
        "content": content,
        "media": media,
        "category": category,
        "department": department,
        "ward": ward,
    }