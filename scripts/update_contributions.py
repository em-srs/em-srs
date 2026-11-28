"""Refresh the GitShine card with a calendar-year contribution counter."""
import datetime
import pathlib
import re
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "em-srs-profile"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8-sig")


def main():
    year = datetime.datetime.now(datetime.timezone.utc).year
    calendar = download(
        f"https://github.com/users/em-srs/contributions?from={year}-01-01&to={year}-12-31"
    )
    match = re.search(r"([\d,]+)\s+contributions?\s+in", calendar)
    if not match:
        raise ValueError("GitHub calendar contribution total was not found")
    total = f"{int(match[1].replace(',', '')):,}"
    svg = download("https://gitshine.com/card/em-srs?theme=dark")
    svg, count = re.subn(
        r'(<text\b[^>]*y="52"[^>]*>)[\d,]+(</text>)',
        lambda m: m[1] + total + m[2], svg,
    )
    if count != 1:
        raise ValueError("Expected exactly one headline counter")
    svg, count = re.subn(r"contributions since \d{4}(?=</text>)", "Contributions this year", svg)
    if count != 1:
        raise ValueError("Expected exactly one headline label")
    svg = re.sub(r"[\d,]+ contributions since \d{4}", f"{total} contributions in {year}", svg)
    ET.fromstring(svg)
    destination = ROOT / "assets/contributions.svg"
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(svg, encoding="utf-8")
    temporary.replace(destination)
    print(f"Updated card with {total} contributions in {year}")


if __name__ == "__main__":
    main()
