# CueUP-DB Standardized Schema (v5 — Unified 6-File Format)

All cards are clubbed into **6 clean category JSON files** (zero split year/region files, zero duplicate `catalog/` folder). Every card explicitly includes `category`, `subcategory`, `year`, and `region` columns so filtering and editing are effortless.

## Files in This Repository
- `actors.json` — **1,100 cards** (`Actors & Actresses`)
- `movies.json` — **1,417 cards** (`Movies & Entertainment`)
- `cricket.json` — **1,008 cards** (`Cricket`)
- `personalities.json` — **617 cards** (`Famous Personalities`)
- `things.json` — **600 cards** (`Popular Things`)
- `party_gk.json` — **432 cards** (`Party & General Knowledge`)
- `manifest.json` — Bundled app manifest (`pack_version: 5`, `total_cards: 5174`)
- `index.json` — Live auto-sync index fetched by CueUp on launch (exact `card_count` & lowercase LF `sha256` checksums)

## Card Columns (Same in All 6 JSONs)

```json
{
  "id": "mov_ramayana_part_one",
  "name": "Ramayana: Part One",
  "category_id": "movies",
  "category": "Movies & Entertainment",
  "subcategory_id": "bollywood_movies",
  "subcategory": "Bollywood",
  "year": 2026,
  "region": "india",
  "language": "en",
  "difficulty": "easy",
  "popularity": "high",
  "content_type": "movie",
  "tags": ["bollywood", "2026", "mythology", "latest"],
  "aliases": ["Ramayana 2026"],
  "active": true,
  "content_version": 2,
  "source": "box_office_2025_2026",
  "last_verified": "2026-12-31",
  "seasonal": false
}
```

## Standard Values
- **Difficulty:** `easy`, `medium`, `hard`
- **Popularity:** `high`, `medium`, `niche`
- **Canonical `content_type`:** `person`, `group`, `movie`, `series`, `tv_show`, `character`, `franchise`, `cartoon`, `team`, `tournament`, `moment`, `venue`, `term`, `phrase`, `equipment`, `brand`, `food`, `vehicle`, `tech`, `trend`, `place`, `country`, `landmark`, `animal`, `activity`, `sport`, `profession`, `science`, `game`, `toy`, `object`
- **Line endings:** UTF-8 (no BOM), LF (`\n`) enforced by `.gitattributes`.
