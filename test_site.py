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
            path, _, anchor = target.partition("#")
            self.assertTrue(self.exists(path), target)
            if anchor:
                html = (build.DIST / path.lstrip("/") / "index.html").read_text(encoding="utf-8")
                self.assertIn(f"id={anchor}>", html, target)

    def test_opening_summary_follows_the_hours(self):
        self.assertEqual(build.opening_summary(1), "Mon–Fri 16:00–20:00, Sat 10:00–14:00")
        self.assertEqual(build.opening_summary(0), "E hënë–e premte 16:00–20:00, e shtunë 10:00–14:00")


if __name__ == "__main__":
    unittest.main()
