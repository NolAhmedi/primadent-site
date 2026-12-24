"""Run with: python3 -m unittest"""
import re
import unittest

import build


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        cls.pages = {p: p.read_text(encoding="utf-8") for p in build.DIST.rglob("*.html")}

    def exists(self, path):
        target = build.DIST / path.lstrip("/")
        return (target / "index.html" if path.endswith("/") else target).is_file()

    def test_internal_links_and_images_resolve(self):
        for page, html in self.pages.items():
            for link in re.findall(r'(?:href|src|srcset)="?(/[^"\s>?#]*)', html):
                self.assertTrue(self.exists(link), f"{page}: {link}")

    def test_redirects_point_to_real_pages(self):
        for target in build.REDIRECTS.values():
            self.assertTrue(self.exists(target), target)


if __name__ == "__main__":
    unittest.main()
