"""Validate portfolio content and the exact files intended for Pages."""

from html.parser import HTMLParser
from pathlib import Path
import re


PRIVATE = re.compile(
    r"\b(?:credentials(?:\.json)?|private_key|mock|demo)\b|"
    r"docs\.google\.com/spreadsheets/|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:AIza[A-Za-z0-9_-]{35}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b",
    re.IGNORECASE,
)
METRIC = re.compile(
    r"(?<!\w)\d+(?:[.,]\d+)*\s*(?:%|₫|\$|VND\b|VNĐ\b|đồng\b|triệu\b|tỷ\b|ROAS\b|"
    r"lượt\b|đơn\b|tin\s+nhắn\b|đánh\s+giá\b|tương\s+tác\b|phiên\b|x\b)|"
    r"\bROAS\s*(?:(?:đạt|là)\s+|[:=]\s*)?\d",
    re.IGNORECASE,
)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = set()
        self.references = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        anchor = attributes.get("id")
        if anchor:
            if anchor in self.anchors:
                raise ValueError("Duplicate page anchor.")
            self.anchors.add(anchor)
        self.references.extend(attributes[key] for key in ("href", "src") if key in attributes)
        self.text.extend(attributes[key] for key in ("alt", "title") if attributes.get(key))

    def handle_data(self, data):
        self.text.append(data)


def check_page(html, assets, external_links, unapproved_names, *, review_percentages=(), monthly_percentages=()):
    if PRIVATE.search(html):
        raise ValueError("Private or placeholder content in portfolio page.")
    page = Page()
    page.feed(html)
    visible = " ".join(page.text)
    reviewed = re.findall(r'<p class="growth-percentage" data-review-growth>([^<]+)</p>', html)
    if reviewed != list(review_percentages):
        raise ValueError("Unexpected growth headline in the portfolio")
    monthly_pattern = r'<dd class="growth-count" data-monthly-growth>([^<]+)</dd>'
    if re.findall(monthly_pattern, html) != list(monthly_percentages):
        raise ValueError("Unexpected monthly growth in the portfolio")
    metric_page = Page()
    checked = re.sub(r'<p class="growth-percentage" data-review-growth>[^<]+</p>', '', html)
    metric_page.feed(re.sub(monthly_pattern, "", checked))
    if METRIC.search(" ".join(metric_page.text)):
        raise ValueError("Portfolio metrics require an approved case source.")
    for name in unapproved_names:
        if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", visible, re.IGNORECASE):
            raise ValueError("Unapproved client name in portfolio page.")
    targets = {"./" + (Path("assets") / file).as_posix() for file in assets}
    targets.update("#" + anchor for anchor in page.anchors)
    targets.update(external_links)
    if any(reference not in targets for reference in page.references):
        raise ValueError("Unexpected or broken reference in portfolio page.")


def check_output(output, assets):
    allowed = {Path("index.html")} | {Path("assets") / file for file in assets}
    actual = set()
    for file in output.rglob("*"):
        if file.is_symlink() or file.is_junction():
            raise ValueError("Generated output must contain regular files.")
        if file.is_file():
            actual.add(file.relative_to(output))
    if actual != allowed:
        raise ValueError("Output files do not match the approved build inputs.")
    if PRIVATE.search((output / "assets/site.css").read_text(encoding="utf-8")):
        raise ValueError("Private or placeholder content in portfolio stylesheet.")
