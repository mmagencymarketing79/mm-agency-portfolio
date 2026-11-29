from calendar import monthrange
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


CASE_IDS = ("o_pizza", "the_guild", "spotlight")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def format_period(period):
    start, end = (date.fromisoformat(period[key]) for key in ("start", "end"))
    if (end - start).days + 1 != period["inclusive_days"] or period["inclusive_days"] != 28:
        raise ValueError("Expected a 28-day inclusive period")
    start_pattern = "%d/%m" if start.year == end.year else "%d/%m/%Y"
    return f"{start:{start_pattern}}–{end:%d/%m/%Y}"


def format_integer(value, signed=False):
    pattern = "+,d" if signed else ",d"
    return format(value, pattern).replace(",", ".")


def load_growth(path):
    data = read_json(path)
    result = {}
    for case in data["cases"]:
        case_id = case["case_id"]
        consent = case.get("consent", {})
        if (consent.get("given") is not True or not consent.get("confirmed_by")
                or "whole_fanpage_growth" not in consent.get("scope", ())):
            raise ValueError(f"{case_id}: the public figures require release approval")
        date.fromisoformat(consent["date"])
        metric = case["primary_metric"]
        before, after = metric["before"], metric["after"]
        delta, pct = metric["absolute_change"], metric["growth_pct"]
        if metric["scope"] != "whole_fanpage" or metric["label"] != "Hội thoại bắt đầu":
            raise ValueError(f"{case_id}: unexpected metric or scope")
        if not all(type(v) is int and v >= 0 for v in (before, after)) or after - before != delta:
            raise ValueError(f"{case_id}: invalid baseline, result or difference")
        calculated = (Decimal(delta) * 100 / before).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) if before else None
        if calculated != (Decimal(str(pct)) if pct is not None else None):
            raise ValueError(f"{case_id}: relative growth does not match the supplied values")
        headline = f"{calculated:+,.1f}".translate(str.maketrans(",.", ".,")) + "%" if calculated is not None else None
        largest_value = max(before, after, 1)
        result[case_id] = {
            "heading": data["display_defaults"]["heading"],
            "headline": headline,
            "before": format_integer(before),
            "after": format_integer(after),
            "delta": format_integer(delta, signed=True),
            "periods": (
                {"label": "Kỳ đối chiếu đầu", "dates": format_period(case["period_before"]),
                 "bar_width": f"{before * 100 / largest_value:.4f}"},
                {"label": "Kỳ đối chiếu tiếp theo", "dates": format_period(case["period_after"]),
                 "bar_width": f"{after * 100 / largest_value:.4f}"},
            ),
            "scope": data["display_defaults"]["scope_label"],
            "label": metric["label"],
        }
    if tuple(result) != CASE_IDS or len(data["cases"]) != len(result):
        raise ValueError("Review data must contain the three portfolio cases in order")
    return result


def load_monthly_growth(path, baseline):
    cases = read_json(path)["cases"]
    if set(cases) != set(CASE_IDS):
        raise ValueError("Monthly data must cover the portfolio cases")
    for case_id, case in cases.items():
        started = date.fromisoformat(case["collaboration_start_month"] + "-01")
        baseline_month = date.fromordinal(started.toordinal() - 1).replace(day=1)
        months = case["months"]
        if not months or any(type(row["count"]) is not int or row["count"] < 0 for row in months):
            raise ValueError(f"{case_id}: expected nonnegative monthly counts")
        previous = None
        counts = {}
        for row in months:
            start, end = date.fromisoformat(row["start"]), date.fromisoformat(row["end"])
            if start.day != 1 or end < start or start.strftime("%Y-%m") != end.strftime("%Y-%m") or (previous and start <= previous):
                raise ValueError(f"{case_id}: invalid or unordered month")
            previous = end
            if end.day == monthrange(start.year, start.month)[1]:
                counts[start] = row["count"]
        if baseline_month not in counts:
            raise ValueError(f"{case_id}: missing the full month before collaboration")
        base = counts[baseline_month]
        after = [(month, count) for month, count in counts.items() if month >= started]
        if not after:
            raise ValueError(f"{case_id}: missing full months from the start of collaboration")
        changes = [(month, (Decimal(count - base) * 100 / base).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        ) if base else None) for month, count in after]
        maximum = max(1, *(abs(change) for _, change in changes if change is not None)) if base else 1
        baseline[case_id] = {
            "heading": "Dữ liệu ghi nhận theo tháng",
            "label": baseline[case_id]["label"],
            "scope": baseline[case_id]["scope"],
            "baseline_month": baseline_month.strftime("%m/%Y"),
            "baseline_count": format_integer(base),
            "months": [{
                "month": month.strftime("%Y-%m"),
                "label": month.strftime("Tháng %m/%Y"),
                "transition": month == started,
                "change": (f"{change:+,.1f}".translate(str.maketrans(",.", ".,")) + "%") if change is not None else None,
                "bar_width": f"{abs(change) * 100 / maximum:.4f}" if change is not None else "0",
            } for month, change in changes],
            "headline": None,
        }
    return baseline


def load_gallery(path, fanpages):
    result = {}
    assets, links = set(), set()
    for case_id, case in read_json(path)["cases"].items():
        if case_id not in CASE_IDS or case["fanpage"] != fanpages[case_id]:
            raise ValueError(f"{case_id}: gallery fanpage does not match the project")
        seen = set()
        for post in case["posts"]:
            url, asset = post["post_url"], post["asset"]
            identity = post["canonical_post_id"] or url or post["item_id"]
            if identity in seen:
                raise ValueError(f"{case_id}: duplicate post")
            seen.add(identity)
            if not re.fullmatch(r"[a-z0-9-]+\.webp", asset):
                raise ValueError(f"{case_id}: unexpected gallery asset")
            assets.add(Path(asset))
            if url:
                link = urlsplit(url)
                story = parse_qs(link.query) if link.path == "/story.php" else {}
                is_post = re.search(r"/(?:posts|share/p)/", link.path)
                is_reel = re.fullmatch(r"/reel/\d+/?", link.path)
                is_story = (
                    set(story) == {"story_fbid", "id"}
                    and len(story["story_fbid"]) == len(story["id"]) == 1
                    and re.fullmatch(r"(?:pfbid[a-zA-Z0-9]+|\d+)", story["story_fbid"][0])
                    and story["id"][0].isdigit()
                )
                if link.scheme != "https" or link.netloc != "www.facebook.com" or not (is_post or is_reel or is_story):
                    raise ValueError(f"{case_id}: expected a Facebook post link")
                links.add(url)
        result[case_id] = case["posts"]
    return result, assets, links
