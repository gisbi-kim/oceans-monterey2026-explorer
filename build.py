"""Rebuild the OCEANS 2026 Monterey research programme from public PaperCept pages."""

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE = "https://controls.papercept.net/conferences/conferences/OCEANS26B/program/"
TYPES = {"Regular Session": "Oral", "Poster Session": "General Poster", "SPC Session": "Student Poster"}


def text(tag):
    return " ".join(tag.get_text(" ", strip=True).split())


def decode(raw):
    # Some accented names and punctuation are UTF-8 within Windows-1252 pages.
    partial = raw.decode("utf-8", errors="surrogateescape")
    return re.sub(r"[\udc80-\udcff]", lambda m: bytes([ord(m[0]) - 0xDC00]).decode("cp1252"), partial)


def page(client, cache, suffix):
    filename = "OCEANS26B_" + suffix + ".html"
    path = cache / filename if cache else None
    if path and path.is_file():
        raw = path.read_bytes()
    else:
        response = client.get(BASE + filename, timeout=90)
        response.raise_for_status()
        raw = response.content
        if path:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(raw)
    return BeautifulSoup(decode(raw), "html.parser")


def author_name(value):
    # PaperCept lists names as family, given. Keep particles and initials.
    family, given = (x.strip(" ,") for x in value.rsplit(",", 1))
    family = family.replace("Cooper, Jr", "Cooper Jr.")
    suffix = ""
    if family.endswith((" Jr.", " III")):
        family, suffix = family.rsplit(" ", 1)
    def normalize(part):
        if part.islower() or (part.isupper() and len(part) > 2 and "." not in part):
            return part.title()
        return part
    return f"{normalize(given)} {normalize(family)} {suffix}".strip()


def indexes(client, cache):
    authors = page(client, cache, "AuthorIndexWeb")
    names = {}
    bylines = defaultdict(list)
    for row in authors.select("table.lT tr:not(.lHdr)"):
        name = row.select_one("a.field[name]")
        if name:
            author_id = name["name"]
            names[author_id] = author_name(text(name))
        link = row.select_one("a.field[href]")
        if link:
            bylines[text(link)].append(author_id)

    terms = page(client, cache, "KeywordIndexWeb")
    keywords = defaultdict(list)
    for row in terms.select("table.kT tr:not(.lHdr)"):
        topic = text(row.select_one("td"))
        for link in row.select("a[href*='ContentList']"):
            keywords[text(link)].append(topic)
    return names, bylines, keywords


def slots(doc, day, names, bylines, keywords):
    assert f"September {day+20}, 2026" in text(doc.title)
    for table in doc.select("table.trk"):
        if not table.select_one("tr.pHdr"):
            continue
        header, topic = table.select("tr.sHdr a")[:2]
        label, room = text(header).split(", ", 1)
        session_code, category = label.split(" ", 1)
        if category == "Townhall-Panels Session":
            continue
        for heading in table.select("tr.pHdr"):
            link = heading.select_one("a[name]")
            times, code = text(link).split(", Paper ")
            assert code.startswith(session_code + ".")
            assert re.fullmatch(r"\d\d:\d\d-\d\d:\d\d", times)
            number = heading.select_one("input[name^=modify]")["name"].removeprefix("modify")
            assert number.isdigit()
            ids = []
            orgs = {}
            title = None
            for row in heading.find_next_siblings("tr"):
                classes = row.get("class", [])
                if "pHdr" in classes:
                    break
                if "author-row" in classes:
                    ids.append(row.select_one("a")["href"].rsplit("#", 1)[-1])
                    org = text(row.select_one("td.r"))
                    if org and org != "B":  # One incomplete single-letter entry.
                        orgs.setdefault(org.casefold(), org)
                elif (label := row.select_one(".pTtl")) is not None:
                    assert title is None
                    title = text(label)
            assert title and ids and Counter(ids) == Counter(bylines[code])
            assert len(ids) == len(set(ids)) and keywords[code]
            item = {
                "id": number, "title": title, "authors": [names[i] for i in ids],
                "type": TYPES[category], "session": text(topic), "code": code,
                "date": f"2026-09-{day+20}", "time": times.replace("-", "–"), "room": room,
                "keywords": keywords[code],
                "url": BASE + f"OCEANS26B_ContentListWeb_{day}.html#" + link["name"],
            }
            if orgs:
                item["affiliations"] = list(orgs.values())
            yield item


def collect(client, cache):
    names, bylines, keywords = indexes(client, cache)
    works = {}
    codes = set()
    for day in (2, 3, 4):
        doc = page(client, cache, f"ContentListWeb_{day}")
        for row in slots(doc, day, names, bylines, keywords):
            assert row["code"] not in codes
            codes.add(row["code"])
            first = works.setdefault(row["id"], row)
            if first is row:
                continue
            assert first["type"] == row["type"] == "Student Poster"
            assert first["date"] == "2026-09-22" and row["date"] == "2026-09-23"
            assert all(first.get(field) == row.get(field) for field in
                       ("title", "authors", "affiliations", "keywords"))
            assert "poster" not in first
            first["poster"] = (f"{row['code']} · Wed, Sep 23 · {row['time']} · {row['room']}")
    assert codes == keywords.keys() and len(codes) == 413
    for row in works.values():
        row["presentation"] = row["code"]
        row["code"] = row["presentation"].rsplit(".", 1)[0]
    assert len({row["code"] for row in works.values()}) == 45
    return list(works.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Optional directory for public source snapshots")
    args = parser.parse_args()
    with requests.Session() as client:
        retry = Retry(total=4, backoff_factor=2, status_forcelist=(429, 500, 502, 503, 504))
        client.mount("https://", HTTPAdapter(max_retries=retry))
        rows = collect(client, args.cache)
    assert len({r["title"].casefold() for r in rows}) == len(rows) == 391
    assert Counter(r["type"] for r in rows) == {"Oral": 222, "General Poster": 147, "Student Poster": 22}
    assert sum("poster" in r for r in rows) == 22
    assert len({kw for r in rows for kw in r["keywords"]}) == 150
    data = json.dumps(rows, ensure_ascii=False, indent=2) + "\n"
    assert not re.search(r"@|\.pdf\b|<[^>]*>|\ufffd|\\u00[01][0-9a-f]", data, re.I)
    Path(__file__).with_name("data.json").write_text(data, encoding="utf-8", newline="\n")
    print(f"{len(rows)} works, {sum(len(r['authors']) for r in rows)} author credits, "
          f"{sum('affiliations' in r for r in rows)} with affiliations")


if __name__ == "__main__":
    main()
