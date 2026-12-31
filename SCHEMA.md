# CueUP-DB Standardized Card Schema (v1)

Every card in both `catalog/` (master 5,100-card bundled catalog) and root live deck packs follows one clean, standardized schema.

## Live Deck Index (`index.json`)

```json
{
  "schema_version": 1,
  "updated_at": "2026-12-31",
  "packs": [
    {
      "id": "deck_example",
      "version": 1,
      "name": "Deck Display Title",
      "description": "Short subtitle shown in CueUp",
      "category_id": "movies",
      "subcategory_id": "bollywood_movies",
      "icon_key": "local_movies",
      "difficulty_label": "Easy",
      "file": "example.json",
      "card_count": 20,
      "sha256": "<lowercase sha256>"
    }
  ]
}
```

## Allowed Category IDs
`actors`, `movies`, `cricket`, `personalities`, `things`, `party_gk`

## Allowed Difficulty Values
`easy`, `medium`, `hard` (lowercase)

## Allowed Popularity Values
`high`, `medium`, `niche` (lowercase)

## Standardized Canonical `content_type` Values
`person`, `group`, `movie`, `series`, `tv_show`, `character`, `franchise`, `cartoon`, `team`, `tournament`, `moment`, `venue`, `term`, `phrase`, `equipment`, `brand`, `food`, `vehicle`, `tech`, `trend`, `place`, `country`, `landmark`, `animal`, `activity`, `sport`, `profession`, `science`, `game`, `toy`, `object`

## Rules
- UTF-8 encoding without BOM.
- Unique lowercase `id` across the whole catalog (`rem_*` prefix for live remote decks).
- Clean forehead-readable `name` (no unnecessary year/language parentheticals unless two cards genuinely share the exact same title).
- Lowercase, deduplicated `tags` (`snake_case`).
- Deduplicated `aliases` (never repeating `name`).