import unittest

import pandas as pd

from etl.transform import transform


class TransformTests(unittest.TestCase):
    def test_dedupes_content_and_unions_relationships(self) -> None:
        source = pd.DataFrame(
            [
                {
                    "slug": "  Example-Slug ",
                    "title_np": " Older title ",
                    "title_en": "Older",
                    "content_np": "<p>Older HTML</p>",
                    "content_en": "<p>Older HTML</p>",
                    "status": "draft",
                    "published_at": "2024-01-01 00:00:00",
                    "department": " Department A ",
                    "ward": " Ward 1 ",
                    "clinic": None,
                    "category": " Notices ",
                    "subcategory": None,
                    "media_paths": " old.jpg\r\n| https://example.test/old.jpg | ",
                },
                {
                    "slug": "example-slug",
                    "title_np": "Latest title",
                    "title_en": "Latest",
                    "content_np": "<p>Latest HTML</p>",
                    "content_en": "<p>Latest HTML</p>",
                    "status": "published",
                    "published_at": "2025-02-03 04:05:06",
                    "department": "Department B",
                    "ward": "Ward 2",
                    "clinic": None,
                    "category": "Notices",
                    "subcategory": "Events",
                    "media_paths": "new.jpg|new.jpg\n",
                },
                {
                    "slug": "placeholder-date",
                    "title_np": "No date",
                    "title_en": "No date",
                    "content_np": "<p>Keep markup</p>",
                    "content_en": None,
                    "status": "archived",
                    "published_at": "1970-01-01 00:00:00",
                    "department": None,
                    "ward": None,
                    "clinic": None,
                    "category": None,
                    "subcategory": None,
                    "media_paths": " | \r\n ",
                },
            ]
        )

        result = transform(source)

        content = result["content"].set_index("slug")
        self.assertEqual(len(content), 2)
        self.assertEqual(content.loc["example-slug", "title_en"], "Latest")
        self.assertEqual(content.loc["example-slug", "content_en"], "<p>Latest HTML</p>")
        self.assertTrue(pd.isna(content.loc["placeholder-date", "published_at"]))
        self.assertEqual(str(content.loc["example-slug", "published_at"].tz), "UTC")

        media = result["media"]
        self.assertEqual(
            set(media.loc[media["slug"] == "example-slug", "media_path"]),
            {"old.jpg", "https://example.test/old.jpg", "new.jpg"},
        )
        self.assertFalse(media["media_path"].eq("").any())

        category = result["category"]
        self.assertEqual(
            set(map(tuple, category[category["slug"] == "example-slug"].to_numpy())),
            {("example-slug", "Notices", ""), ("example-slug", "Notices", "Events")},
        )
        self.assertEqual(set(result["department"]["department"]), {"Department A", "Department B"})
        self.assertEqual(set(result["ward"]["ward"]), {"Ward 1", "Ward 2"})


if __name__ == "__main__":
    unittest.main()