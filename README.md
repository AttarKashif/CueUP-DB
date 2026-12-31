# CueUP-DB — Unified Live Database for CueUp

CueUp automatically checks `index.json` when players open the app:

`https://raw.githubusercontent.com/AttarKashif/CueUP-DB/main/index.json`

## Unified Database Structure (`5,174` unique cards across 6 files)

All split year/region JSON files have been **clubbed into 6 clean category files** with explicit `category`, `subcategory`, `year`, and `region` columns on every card:

| File | Category | Cards |
|---|---|---:|
| `actors.json` | Actors & Actresses | 1,100 |
| `movies.json` | Movies & Entertainment (Bollywood, South, Hollywood, Animated, OTT 2025–2026) | 1,417 |
| `cricket.json` | Cricket (Indian, IPL, Women's, World & 2025–2026 Champions) | 1,008 |
| `personalities.json` | Famous Personalities (includes Music & Viral Stars 2025–2026) | 617 |
| `things.json` | Popular Things (Brands, Food, Tech, Cars, Places, Trends) | 600 |
| `party_gk.json` | Party & General Knowledge (includes Act It Out: Party Express) | 432 |
| **Total** | | **5,174** |

See **`SCHEMA.md`** for the exact column specification.

## How to Add New Cards (in 2 Minutes on GitHub)
1. Open the matching category file (e.g. `movies.json`), add your new card objects inside `"cards"` following `SCHEMA.md` (use a unique `id`).
2. Open **`index.json`**, update `"card_count"`, bump `"version"` (e.g. `1` → `2`), and set `"sha256": ""` (or update it to the file's lowercase LF SHA-256 hash).
3. Commit to `main`. Players automatically fetch the new cards next time they open CueUp with internet!
