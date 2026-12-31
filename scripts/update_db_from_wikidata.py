#!/usr/bin/env python3
"""
CueUP-DB automated updater using Wikidata (CC0 public domain) + Wikipedia Pageviews API.
100% free, no API key required, commercial-safe (including ad-supported apps).

Append-only: never modifies or deletes existing curated cards.
Updates LF line endings, exact card_count, and lowercase SHA-256 checksums
in index.json and manifest.json only when new unique cards are added.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

USER_AGENT = "CueUP-DB-Updater/1.0 (https://github.com/AttarKashif/CueUP-DB; free-cc0-sync)"
SPARQL_URL = "https://query.wikidata.org/sparql"
PAGEVIEWS_BASE = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user"

REPO_ROOT = Path(__file__).resolve().parent.parent
TODAY_ISO = dt.date.today().isoformat()

CATEGORY_FILES = {
    "actors": "actors.json",
    "movies": "movies.json",
    "cricket": "cricket.json",
    "personalities": "personalities.json",
    "things": "things.json",
    "party_gk": "party_gk.json",
}

CATEGORY_NAMES = {
    "actors": "Actors & Actresses",
    "movies": "Movies & Entertainment",
    "cricket": "Cricket",
    "personalities": "Famous Personalities",
    "things": "Popular Things",
    "party_gk": "Party & General Knowledge",
}

# Wikidata SPARQL queries (CC0). Filtered by sitelinks so obscure entries stay out.
QUERIES: list[dict[str, Any]] = [
    {
        "label": "Bollywood Movies",
        "category_id": "movies",
        "subcategory_id": "bollywood_movies",
        "subcategory": "Bollywood",
        "region": "india",
        "content_type": "movie",
        "id_prefix": "wd_mov",
        "tags": ["bollywood", "latest", "wikidata"],
        "min_sitelinks": 4,
        "sparql": """
SELECT DISTINCT ?item ?itemLabel ?date ?sitelinks ?enTitle WHERE {{
  ?item wdt:P31 wd:Q11424 ;
        wdt:P364 wd:Q1568 ;
        wdt:P577 ?date ;
        wikibase:sitelinks ?sitelinks .
  FILTER(YEAR(?date) >= {min_year} && ?sitelinks >= 4)
  OPTIONAL {{
    ?article schema:about ?item ;
             schema:isPartOf <https://en.wikipedia.org/> ;
             schema:name ?enTitle .
  }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
ORDER BY DESC(?sitelinks) DESC(?date)
LIMIT 60
""",
    },
    {
        "label": "Telugu Movies",
        "category_id": "movies",
        "subcategory_id": "telugu_movies",
        "subcategory": "Telugu",
        "region": "india",
        "content_type": "movie",
        "id_prefix": "wd_mov",
        "tags": ["telugu", "latest", "wikidata"],
        "min_sitelinks": 4,
        "sparql": """
SELECT DISTINCT ?item ?itemLabel ?date ?sitelinks ?enTitle WHERE {{
  ?item wdt:P31 wd:Q11424 ;
        wdt:P364 wd:Q8097 ;
        wdt:P577 ?date ;
        wikibase:sitelinks ?sitelinks .
  FILTER(YEAR(?date) >= {min_year} && ?sitelinks >= 4)
  OPTIONAL {{
    ?article schema:about ?item ;
             schema:isPartOf <https://en.wikipedia.org/> ;
             schema:name ?enTitle .
  }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
ORDER BY DESC(?sitelinks) DESC(?date)
LIMIT 40
""",
    },
    {
        "label": "Tamil Movies",
        "category_id": "movies",
        "subcategory_id": "tamil_movies",
        "subcategory": "Tamil",
        "region": "india",
        "content_type": "movie",
        "id_prefix": "wd_mov",
        "tags": ["tamil", "latest", "wikidata"],
        "min_sitelinks": 4,
        "sparql": """
SELECT DISTINCT ?item ?itemLabel ?date ?sitelinks ?enTitle WHERE {{
  ?item wdt:P31 wd:Q11424 ;
        wdt:P364 wd:Q5885 ;
        wdt:P577 ?date ;
        wikibase:sitelinks ?sitelinks .
  FILTER(YEAR(?date) >= {min_year} && ?sitelinks >= 4)
  OPTIONAL {{
    ?article schema:about ?item ;
             schema:isPartOf <https://en.wikipedia.org/> ;
             schema:name ?enTitle .
  }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
ORDER BY DESC(?sitelinks) DESC(?date)
LIMIT 40
""",
    },
    {
        "label": "Malayalam Movies",
        "category_id": "movies",
        "subcategory_id": "malayalam_movies",
        "subcategory": "Malayalam",
        "region": "india",
        "content_type": "movie",
        "id_prefix": "wd_mov",
        "tags": ["malayalam", "latest", "wikidata"],
        "min_sitelinks": 4,
        "sparql": """
SELECT DISTINCT ?item ?itemLabel ?date ?sitelinks ?enTitle WHERE {{
  ?item wdt:P31 wd:Q11424 ;
        wdt:P364 wd:Q36236 ;
        wdt:P577 ?date ;
        wikibase:sitelinks ?sitelinks .
  FILTER(YEAR(?date) >= {min_year} && ?sitelinks >= 4)
  OPTIONAL {{
    ?article schema:about ?item ;
             schema:isPartOf <https://en.wikipedia.org/> ;
             schema:name ?enTitle .
  }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
ORDER BY DESC(?sitelinks) DESC(?date)
LIMIT 30
""",
    },
    {
        "label": "Kannada Movies",
        "category_id": "movies",
        "subcategory_id": "kannada_movies",
        "subcategory": "Kannada",
        "region": "india",
        "content_type": "movie",
        "id_prefix": "wd_mov",
        "tags": ["kannada", "latest", "wikidata"],
        "min_sitelinks": 4,
        "sparql": """
SELECT DISTINCT ?item ?itemLabel ?date ?sitelinks ?enTitle WHERE {{
  ?item wdt:P31 wd:Q11424 ;
        wdt:P364 wd:Q33673 ;
        wdt:P577 ?date ;
        wikibase:sitelinks ?sitelinks .
  FILTER(YEAR(?date) >= {min_year} && ?sitelinks >= 4)
  OPTIONAL {{
    ?article schema:about ?item ;
             schema:isPartOf <https://en.wikipedia.org/> ;
             schema:name ?enTitle .
  }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
ORDER BY DESC(?sitelinks) DESC(?date)
LIMIT 25
""",
    },
    {
        "label": "Hollywood Movies",
        "category_id": "movies",
        "subcategory_id": "hollywood_movies",
        "subcategory": "Hollywood",
        "region": "international",
        "content_type": "movie",
        "id_prefix": "wd_mov",
        "tags": ["hollywood", "latest", "wikidata"],
        "min_sitelinks": 15,
        "sparql": """
SELECT DISTINCT ?item ?itemLabel ?date ?sitelinks ?enTitle WHERE {{
  ?item wdt:P31 wd:Q11424 ;
        wdt:P495 wd:Q30 ;
        wdt:P364 wd:Q1860 ;
        wdt:P577 ?date ;
        wikibase:sitelinks ?sitelinks .
  FILTER(YEAR(?date) >= {min_year} && ?sitelinks >= 15)
  OPTIONAL {{
    ?article schema:about ?item ;
             schema:isPartOf <https://en.wikipedia.org/> ;
             schema:name ?enTitle .
  }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
ORDER BY DESC(?sitelinks) DESC(?date)
LIMIT 60
""",
    },
    {
        "label": "Trending Indian Cricketers",
        "category_id": "cricket",
        "subcategory_id": "indian_male_cricketers",
        "subcategory": "Indian Men",
        "region": "india",
        "content_type": "person",
        "id_prefix": "wd_crk",
        "tags": ["cricket", "india", "wikidata"],
        "min_sitelinks": 6,
        "sparql": """
SELECT DISTINCT ?item ?itemLabel ?date ?sitelinks ?enTitle WHERE {{
  ?item wdt:P31 wd:Q5 ;
        wdt:P106 wd:Q12299841 ;
        wdt:P27 wd:Q668 ;
        wdt:P569 ?date ;
        wikibase:sitelinks ?sitelinks .
  FILTER(YEAR(?date) >= 1998 && ?sitelinks >= 6)
  OPTIONAL {{
    ?article schema:about ?item ;
             schema:isPartOf <https://en.wikipedia.org/> ;
             schema:name ?enTitle .
  }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
ORDER BY DESC(?sitelinks) DESC(?date)
LIMIT 40
""",
    },
]


def norm_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def slugify(text: str) -> str:
    s = text.lower().replace("&", "and")
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s[:64]


def clean_display_name(raw: str) -> str:
    name = raw.strip()
    # Remove dry Wikipedia disambiguators like "(2026 film)" or "(cricketer)"
    name = re.sub(r"\s*\((?:\d{4}\s+)?(?:film|movie|cricketer|actor|actress|singer|TV series)\)\s*$", "", name, flags=re.I)
    return name.strip()


def sha256_lf(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().lower()


def write_lf_json(path: Path, data: Any) -> str:
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\r\n", "\n") + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")
    return sha256_lf(path)


def fetch_sparql(query: str) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode({"query": query, "format": "json"})
    url = f"{SPARQL_URL}?{params}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/sparql-results+json",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload.get("results", {}).get("bindings", [])


def fetch_monthly_pageviews(en_title: str) -> int | None:
    if not en_title:
        return None
    end_date = dt.date.today().replace(day=1) - dt.timedelta(days=1)
    start_date = end_date - dt.timedelta(days=30)
    encoded_title = urllib.parse.quote(en_title.replace(" ", "_"), safe="")
    url = (
        f"{PAGEVIEWS_BASE}/{encoded_title}/monthly/"
        f"{start_date.strftime('%Y%m01')}/{end_date.strftime('%Y%m%d')}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            items = json.loads(resp.read().decode("utf-8")).get("items", [])
            return sum(int(i.get("views", 0)) for i in items)
    except Exception:
        return None


def classify_popularity(sitelinks: int, pageviews: int | None) -> tuple[str, str]:
    if pageviews is not None:
        if pageviews >= 150_000:
            return "high", "easy"
        if pageviews >= 35_000:
            return "medium", "medium"
        return "niche", "hard"
    if sitelinks >= 20:
        return "high", "easy"
    if sitelinks >= 8:
        return "medium", "medium"
    return "niche", "hard"


def main() -> int:
    parser = argparse.ArgumentParser(description="Append popular CC0 Wikidata entries to CueUP-DB")
    parser.add_argument("--min-year", type=int, default=max(2025, dt.date.today().year - 1))
    parser.add_argument("--max-per-query", type=int, default=15)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-pageviews", action="store_true")
    args = parser.parse_args()

    datasets: dict[str, dict[str, Any]] = {}
    seen_ids: set[str] = set()
    seen_names: set[str] = set()

    for cat_id, filename in CATEGORY_FILES.items():
        path = REPO_ROOT / filename
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        datasets[cat_id] = data
        for card in data.get("cards", []):
            seen_ids.add(str(card.get("id", "")).lower())
            seen_names.add(norm_key(str(card.get("name", ""))))
            for alias in card.get("aliases", []) or []:
                if alias:
                    seen_names.add(norm_key(str(alias)))

    added_by_cat: dict[str, list[str]] = {c: [] for c in CATEGORY_FILES}

    for qspec in QUERIES:
        print(f"Querying Wikidata: {qspec['label']} (min_year={args.min_year})...")
        try:
            rows = fetch_sparql(qspec["sparql"].format(min_year=args.min_year))
        except Exception as exc:
            print(f"  WARN: SPARQL failed for {qspec['label']}: {exc}", file=sys.stderr)
            continue

        added_here = 0
        for row in rows:
            if added_here >= args.max_per_query:
                break
            raw_label = row.get("itemLabel", {}).get("value", "").strip()
            if not raw_label or re.fullmatch(r"Q\d+", raw_label):
                continue

            name = clean_display_name(raw_label)
            if len(name) < 2 or len(name) > 55:
                continue

            nk = norm_key(name)
            if not nk or nk in seen_names:
                continue

            qid = row.get("item", {}).get("value", "").rsplit("/", 1)[-1]
            cid = f"{qspec['id_prefix']}_{slugify(name)}"
            if cid in seen_ids:
                cid = f"{qspec['id_prefix']}_{qid.lower()}"
            if cid in seen_ids:
                continue

            sitelinks = int(row.get("sitelinks", {}).get("value", "0"))
            date_val = row.get("date", {}).get("value", "")
            year_match = re.match(r"^(\d{4})", date_val)
            year = int(year_match.group(1)) if year_match else None
            # For people, keep year null so birth year doesn't look like a release year
            if qspec["content_type"] == "person":
                year = None

            en_title = row.get("enTitle", {}).get("value", "")
            views = None if args.skip_pageviews else fetch_monthly_pageviews(en_title)
            popularity, difficulty = classify_popularity(sitelinks, views)

            tags = list(dict.fromkeys(qspec["tags"] + ([str(year)] if year else [])))
            card = {
                "id": cid,
                "name": name,
                "category_id": qspec["category_id"],
                "category": CATEGORY_NAMES[qspec["category_id"]],
                "subcategory_id": qspec["subcategory_id"],
                "subcategory": qspec["subcategory"],
                "year": year,
                "region": qspec["region"],
                "language": "en",
                "difficulty": difficulty,
                "popularity": popularity,
                "content_type": qspec["content_type"],
                "tags": tags,
                "aliases": [],
                "active": True,
                "content_version": 3,
                "source": f"wikidata:{qid}" if qid else "wikidata_cc0",
                "last_verified": TODAY_ISO,
                "seasonal": False,
            }

            datasets[qspec["category_id"]]["cards"].append(card)
            seen_ids.add(cid)
            seen_names.add(nk)
            added_by_cat[qspec["category_id"]].append(f"{name} ({qspec['subcategory']})")
            added_here += 1

        print(f"  Added {added_here} new unique entries from {qspec['label']}.")

    total_added = sum(len(v) for v in added_by_cat.values())
    if total_added == 0:
        print("No new unique cards found. Database is already up to date.")
        return 0

    if args.dry_run:
        print(f"[DRY RUN] Would add {total_added} new cards:")
        for cat, items in added_by_cat.items():
            for item in items:
                print(f"  + [{cat}] {item}")
        return 0

    # Persist changed category JSONs and update index.json + manifest.json
    index_path = REPO_ROOT / "index.json"
    manifest_path = REPO_ROOT / "manifest.json"
    index_data = json.loads(index_path.read_text(encoding="utf-8-sig"))
    manifest_data = json.loads(manifest_path.read_text(encoding="utf-8-sig"))

    new_hashes: dict[str, str] = {}
    new_counts: dict[str, int] = {}
    sub_counts: dict[str, int] = {}

    for cat_id, filename in CATEGORY_FILES.items():
        data = datasets[cat_id]
        cards = data["cards"]
        new_counts[cat_id] = len(cards)
        for c in cards:
            sid = c.get("subcategory_id")
            if sid:
                sub_counts[sid] = sub_counts.get(sid, 0) + 1
        if added_by_cat[cat_id]:
            data["card_count"] = len(cards)
            data["version"] = int(data.get("version", 1)) + 1
            data["content_version"] = int(data.get("content_version", 1)) + 1
            new_hashes[filename] = write_lf_json(REPO_ROOT / filename, data)
        else:
            new_hashes[filename] = sha256_lf(REPO_ROOT / filename)

    total_cards = sum(new_counts.values())

    index_data["updated_at"] = TODAY_ISO
    index_data["total_cards"] = total_cards
    for pack in index_data.get("packs", []):
        cat_id = pack.get("category_id")
        fn = pack.get("file")
        if cat_id in added_by_cat and added_by_cat[cat_id]:
            pack["version"] = int(pack.get("version", 1)) + 1
        if cat_id in new_counts:
            pack["card_count"] = new_counts[cat_id]
        if fn in new_hashes:
            pack["sha256"] = new_hashes[fn]
    write_lf_json(index_path, index_data)

    manifest_data["pack_id"] = f"cueup_master_en_{total_cards}"
    manifest_data["pack_version"] = int(manifest_data.get("pack_version", 1)) + 1
    manifest_data["total_cards"] = total_cards
    manifest_data["last_updated"] = TODAY_ISO
    for cat in manifest_data.get("categories", []):
        if cat["id"] in new_counts:
            cat["expected_count"] = new_counts[cat["id"]]
    for sub in manifest_data.get("subcategories", []):
        if sub["id"] in sub_counts:
            sub["expected_count"] = sub_counts[sub["id"]]
    for fentry in manifest_data.get("files", []):
        cid = fentry.get("category_id")
        fn = fentry.get("file")
        if cid in new_counts:
            fentry["card_count"] = new_counts[cid]
        if fn in new_hashes:
            fentry["sha256"] = new_hashes[fn]
    write_lf_json(manifest_path, manifest_data)

    summary_lines = [
        f"### Wikidata Sync Summary ({TODAY_ISO})",
        "",
        f"Added **{total_added}** new unique cards (new total: **{total_cards:,}**).",
        "Source: **Wikidata (CC0 public domain)** + Wikipedia Pageviews API — safe for commercial/ad-supported apps.",
        "",
    ]
    for cat_id, items in added_by_cat.items():
        if items:
            summary_lines.append(f"#### {CATEGORY_NAMES[cat_id]} (+{len(items)})")
            for item in items:
                summary_lines.append(f"- {item}")
            summary_lines.append("")

    summary_path = os.environ.get("PR_BODY_FILE")
    if summary_path:
        Path(summary_path).write_text("\n".join(summary_lines), encoding="utf-8")

    print(f"Successfully added {total_added} new cards. Total catalog: {total_cards}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
