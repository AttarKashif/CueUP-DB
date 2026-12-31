# CueUP-DB — Standardized Live Decks Database for CueUp

CueUp automatically checks this repository when players open the app:

`https://raw.githubusercontent.com/AttarKashif/CueUP-DB/main/index.json`

## What's Inside This Repository

### 1. Live Auto-Fetched Bonus Decks (root)
Players receive these automatically with **no Play Store update needed**:
- `index.json` — Master index with exact `card_count` and lowercase `sha256` checksums for every deck pack.
- `latest_ott_2025_2026.json` — **OTT & Web Hits (2025-2026)** (17 cards)
- `cricket_champions_2025_2026.json` — **Cricket Champions (2025-2026)** (8 cards)
- `music_viral_2025_2026.json` — **Music & Viral Stars (2025-2026)** (17 cards)
- `act_it_out_party_express.json` — **Act It Out: Party Express** (32 cards)
- `template_deck.example.json` — Copy this template when creating a new deck.

### 2. Standardized Master Catalog (`catalog/`)
Mirror of the standardized 5,100-card bundled catalog (`pack_version: 4`, UTF-8 no BOM, clean forehead-readable titles, canonical `content_type` vocabulary):
- `catalog/manifest.json`
- `catalog/actors.json` (1,100)
- `catalog/movies.json` (1,400)
- `catalog/cricket.json` (1,000)
- `catalog/personalities.json` (600)
- `catalog/things.json` (600)
- `catalog/party_gk.json` (400)

See **`SCHEMA.md`** for the complete standardized card schema rules.

## How to Add a New Deck (in 2 Minutes on GitHub)
1. Click **Add file → Create new file**, name it e.g. `summer_movies_2027.json`, and follow `template_deck.example.json` (prefix card `id` values with `rem_`).
2. Edit **`index.json`** and add an entry for the new file under `"packs"` (`"sha256": ""` is allowed, or paste its lowercase SHA-256 hash).
3. Commit to `main`. Every player's CueUp app downloads and adds the deck automatically on next launch.
