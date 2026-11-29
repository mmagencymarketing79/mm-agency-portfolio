import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import build
from review_content import load_growth, load_monthly_growth
from site_checks import check_page


class PortfolioChecks(TestCase):
    def test_monthly_growth_includes_transition_and_excludes_partial_month(self):
        months = [
            {"start": "2026-09-01", "end": "2026-09-30", "count": 2},
            {"start": "2026-10-01", "end": "2026-10-31", "count": 4},
            {"start": "2026-11-01", "end": "2026-11-27", "count": 3},
            {"start": "2026-12-01", "end": "2026-12-31", "count": 5},
        ]
        baseline = load_growth(build.ROOT / "data/cases.json")
        cases = {case_id: {"months": months, "collaboration_start_month": "2026-10"} for case_id in baseline}
        with TemporaryDirectory() as temp:
            source = Path(temp) / "monthly.json"
            source.write_text(json.dumps({"cases": cases}), encoding="utf-8")
            result = load_monthly_growth(source, baseline)
        pizza = result["o_pizza"]
        self.assertEqual(pizza["baseline_month"], "09/2026")
        self.assertEqual(pizza["baseline_count"], "2")
        self.assertEqual(
            [(row["month"], row["change"], row["transition"]) for row in pizza["months"]],
            [("2026-10", "+100,0%", True), ("2026-12", "+150,0%", False)],
        )

    def test_hq_url_accepts_only_plain_https(self):
        for bad in ("http://example.com", "https://u:p@example.com/", "https://example.com/?token=x",
                    "https://example.com/#x", "https://example.com/a b", r"https://example.com\other",
                    "https://example.com:abc/hq", "https://example.com:65536/hq", "https://example.com:8443",
                    "https://@example.com", "https://localhost", "https://127.0.0.1",
                    "https://[::1]", "https://hq.localhost", "https://hq.internal", "https://2130706433"):
            with self.subTest(value=bad), patch.dict("os.environ", {"HQ_URL": bad, "HQ_ACCESS_VERIFIED": "1"}):
                with self.assertRaises(ValueError):
                    build.hq_link()

    def test_hq_does_not_render_before_access_is_verified(self):
        with patch.dict("os.environ", {"HQ_URL": "https://example.com/hq", "HQ_ACCESS_VERIFIED": ""}):
            with self.assertRaisesRegex(ValueError, "HQ_ACCESS_VERIFIED"):
                build.hq_link()

    def test_hq_link_is_optional_and_output_is_checked(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for name in ("assets", "data", "templates"):
                copytree(build.ROOT / name, root / name)
            with patch.object(build, "ROOT", root), patch.dict("os.environ", {"HQ_URL": ""}):
                output = build.build()
                self.assertNotIn("Vào Agency HQ", (output / "index.html").read_text(encoding="utf-8"))
                with patch.dict("os.environ", {"HQ_URL": "https://example.com/hq", "HQ_ACCESS_VERIFIED": "1"}):
                    output = build.build()
                    page = (output / "index.html").read_text(encoding="utf-8")
                    self.assertIn('href="https://example.com/hq"', page)
                    self.assertIn("Vào Agency HQ", page)
                (output / "extra.txt").write_text("outside allowlist", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Output files"):
                    build.build()
                (output / "extra.txt").unlink()
                published_css = (output / "assets/site.css").read_bytes()
                (root / "assets/site.css").write_text("/* private_key */", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "portfolio stylesheet"):
                    build.build()
                self.assertEqual((output / "assets/site.css").read_bytes(), published_css)

    def test_private_strings_do_not_enter_the_page(self):
        for content in ("<p>private_key</p>", "<p>demo</p>",
                        '<a href="https://docs.google.com/spreadsheets/d/example">Open</a>'):
            with self.subTest(content=content):
                with self.assertRaisesRegex(ValueError, "Private or placeholder"):
                    check_page(content, set(), set(), set())

    def test_results_without_an_approved_case_are_blocked(self):
        for text in ("Tăng 25% doanh thu", "10 tin nhắn", "ROAS 5x", "ROAS đạt 4,2",
                     "Tăng 80 tương tác", "Traffic tăng 120 phiên"):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, "approved case source"):
                    check_page(f"<p>{text}</p>", set(), set(), set())

    def test_known_unapproved_client_and_broken_links_are_blocked(self):
        with self.assertRaisesRegex(ValueError, "Unapproved client"):
            check_page("<p>Khách Chưa Duyệt</p>", set(), set(), {"Khách Chưa Duyệt"})
        with self.assertRaisesRegex(ValueError, "broken reference"):
            check_page('<a href="#missing">Open</a>', set(), set(), set())
        with self.assertRaisesRegex(ValueError, "broken reference"):
            check_page('<img src="./assets/unlisted.png">', set(), set(), set())
