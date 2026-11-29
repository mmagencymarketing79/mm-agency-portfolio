from datetime import date
from decimal import Decimal
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


CASE_IDS = ("o_pizza", "the_guild", "spotlight")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_growth(path):
    result = {}
    for case in read_json(path)["cases"]:
        case_id = case["case_id"]
        consent = case.get("consent", {})
        if (consent.get("given") is not True or not consent.get("confirmed_by")
                or "whole_fanpage_growth" not in consent.get("scope", ())):
            raise ValueError(f"{case_id}: the public figures require release approval")
        date.fromisoformat(consent["date"])
        started = date.fromisoformat(case["collaboration_start_month"] + "-01")
        baseline = date.fromisoformat(case["baseline_month"] + "-01")
        if baseline != date.fromordinal(started.toordinal() - 1).replace(day=1):
            raise ValueError(f"{case_id}: invalid baseline month")
        count = case["baseline_count"]
        if type(count) is not int or count <= 0:
            raise ValueError(f"{case_id}: expected a positive baseline count")
        changes = []
        previous = baseline
        for row in case["changes"]:
            month = date.fromisoformat(row["month"] + "-01")
            pct = row["percentage"]
            if month < started or month <= previous or not re.fullmatch(r"-?[0-9]+\.[0-9]", pct):
                raise ValueError(f"{case_id}: invalid monthly comparison")
            change = Decimal(pct)
            if change < -100:
                raise ValueError(f"{case_id}: growth cannot fall below -100 percent")
            changes.append((month, change))
            previous = month
        if not changes or changes[0][0] != started or case_id in result:
            raise ValueError(f"{case_id}: expected one set of changes starting in the collaboration month")
        maximum = max(1, *(abs(change) for _, change in changes))
        result[case_id] = {
            "heading": "Dữ liệu ghi nhận theo tháng",
            "label": "Hội thoại bắt đầu",
            "scope": "Toàn Fanpage",
            "baseline_month": baseline.strftime("%m/%Y"),
            "baseline_count": format(count, ",d").replace(",", "."),
            "months": [{
                "month": month.strftime("%Y-%m"),
                "label": month.strftime("Tháng %m/%Y"),
                "transition": month == started,
                "change": f"{change:+,.1f}".translate(str.maketrans(",.", ".,")) + "%",
                "bar_width": f"{abs(change) * 100 / maximum:.4f}",
            } for month, change in changes],
            "headline": None,
        }
    if tuple(result) != CASE_IDS:
        raise ValueError("Release data must contain the three portfolio cases in order")
    return result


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
