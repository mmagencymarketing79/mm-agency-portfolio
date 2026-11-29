"""Build the standalone MM Agency portfolio into dist/."""

from argparse import ArgumentParser
from datetime import date
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit
from shutil import copyfile
from tempfile import TemporaryDirectory
from warnings import warn

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from site_checks import check_output, check_page
from review_content import load_gallery, load_growth, load_monthly_growth


ROOT = Path(__file__).resolve().parent
STATIC_FILES = (
    "site.css", "brand.css", "mm-lockup-horizontal-red.svg",
    "fonts/BeVietnamPro-Regular.ttf", "fonts/BeVietnamPro-Medium.ttf",
    "fonts/BeVietnamPro-SemiBold.ttf", "fonts/OFL.txt",
)
PRIMARY_CASES = {"Ổ Pizza": "pizza", "The Guild Of The Rings": "guild", "Spotlight": "spotlight"}
CONTACT_EMAIL = "mmagencymarketing79@gmail.com"


def hq_link():
    raw = os.environ.get("HQ_URL", "").strip()
    if not raw:
        return None
    if os.environ.get("HQ_ACCESS_VERIFIED") != "1":
        raise ValueError("HQ_URL requires HQ_ACCESS_VERIFIED=1 after the backend access checks")
    url = urlsplit(raw)
    hostname = url.hostname or ""
    dns_name = re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", hostname)
    if (url.scheme != "https" or not dns_name or url.port not in (None, 443)
            or "@" in url.netloc
            or hostname.split(".")[-1] in {"localhost", "local", "localdomain", "internal", "test", "invalid", "example", "onion", "lan"}
            or url.query or url.fragment or any(c.isspace() for c in raw) or "\\" in raw):
        raise ValueError("HQ_URL must use a public DNS name and plain HTTPS without credentials, queries or fragments")
    return raw


def build(*, monthly_preview=None):
    hq_url = hq_link()
    contact_url = "mailto:" + CONTACT_EMAIL
    external_links = {contact_url}
    if hq_url:
        external_links.add(hq_url)
    unapproved_names = set()
    case_links = dict.fromkeys(PRIMARY_CASES.values())
    clients = []

    assets_to_copy = {Path(name): ROOT / "assets" / name for name in STATIC_FILES}
    output = ROOT / ("dist-monthly-preview" if monthly_preview else "dist")

    groups = json.loads((ROOT / "data/clients.json").read_text(encoding="utf-8"))
    for group in groups:
        for client in group["clients"]:
            consent = client.get("consent", {})
            scope = consent.get("scope", [])
            name = client["name"]
            if consent.get("given") is not True or "name" not in scope:
                unapproved_names.add(name)
                continue

            if not consent.get("confirmed_by"):
                raise ValueError("Approved client needs a confirmation record")
            date.fromisoformat(consent["date"])
            link = client.get("link") if "fanpage" in scope else None
            if link:
                url = urlsplit(link)
                if url.scheme != "https" or url.hostname not in {"facebook.com", "www.facebook.com"} or url.username:
                    raise ValueError("Client fanpages must use a Facebook HTTPS URL")
                external_links.add(link)
                if name in PRIMARY_CASES:
                    case_links[PRIMARY_CASES[name]] = link
            logo = client.get("logo") if "logo" in scope else None
            if logo and not re.fullmatch(r"[a-z0-9-]+\.(?:png|jpe?g|webp|svg)", logo):
                raise ValueError(f"Unexpected client logo filename for {name}")
            logo_path = Path("clients") / logo if logo else None
            logo_source = ROOT / "assets" / logo_path if logo_path else None
            missing = []
            if not logo_source or not logo_source.is_file():
                missing.append("logo")
            if not link:
                missing.append("fanpage")
            if missing:
                warn(f"{name}: missing {', '.join(missing)}", stacklevel=2)
                continue
            if logo_source.resolve() != logo_source:
                raise ValueError(f"Client logo must be a regular source file for {name}")
            assets_to_copy[logo_path] = logo_source
            clients.append({"name": name, "logo": logo, "link": link})

    data_dir = ROOT / "data"
    growth = load_growth(data_dir / "cases.json")
    if monthly_preview:
        growth = load_monthly_growth(monthly_preview, growth)
    fanpages = {"o_pizza": case_links["pizza"], "the_guild": case_links["guild"], "spotlight": case_links["spotlight"]}
    galleries, gallery_assets, post_links = load_gallery(data_dir / "post-gallery.json", fanpages)
    assets_to_copy.update({asset: ROOT / "assets" / asset for asset in sorted(gallery_assets)})
    external_links.update(post_links)

    environment = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=select_autoescape(("html",)),
        undefined=StrictUndefined,
    )
    html = environment.get_template("index.html").render(
        clients=clients, case_links=case_links, growth=growth, galleries=galleries, hq_url=hq_url,
        contact_url=contact_url, contact_email=CONTACT_EMAIL,
    )
    review_percentages = [item["headline"] for item in growth.values() if item["headline"]]
    monthly_percentages = [row["change"] for item in growth.values() for row in item.get("months", ()) if row["change"]]
    check_page(html, assets_to_copy, external_links, unapproved_names, review_percentages=review_percentages,
               monthly_percentages=monthly_percentages)
    if output.resolve() != output:
        raise ValueError("dist/ must be a directory inside the project")
    assets = output / "assets"
    if assets.resolve() != assets:
        raise ValueError("dist/assets/ must be a directory inside dist/")

    with TemporaryDirectory(prefix=".portfolio-", dir=ROOT) as temporary:
        stage = Path(temporary)
        for relative, source in assets_to_copy.items():
            staged = stage / "assets" / relative
            staged.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source, staged)
        (stage / "index.html").write_text(html, encoding="utf-8")
        check_output(stage, assets_to_copy)

        for relative in assets_to_copy:
            destination = assets / relative
            if destination.parent.resolve() != destination.parent:
                raise ValueError("Asset directories must stay inside the output")
            destination.parent.mkdir(parents=True, exist_ok=True)
            (stage / "assets" / relative).replace(destination)
        client_assets = assets / "clients"
        if client_assets.exists():
            if client_assets.resolve() != client_assets:
                raise ValueError("Client output assets must stay inside the output")
            for asset in client_assets.iterdir():
                if asset.is_file() and Path("clients") / asset.name not in assets_to_copy:
                    asset.unlink()
        (stage / "index.html").replace(output / "index.html")
    check_output(output, assets_to_copy)
    return output


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--monthly-preview", type=Path, help="Build a separate local preview from reviewed monthly inputs")
    args = parser.parse_args()
    print(f"Portfolio built at {build(monthly_preview=args.monthly_preview)}")
