# CueUP-DB — Live Decks Database for CueUp

CueUp automatically checks this repository when players open the app:

`https://raw.githubusercontent.com/AttarKashif/CueUP-DB/main/index.json`

Players receive new decks automatically — **no Play Store update needed**.

## How to Add a New Deck (in 2 Minutes on GitHub)

1. Click **Add file → Create new file**, name it e.g. `summer_movies_2027.json`, and paste cards following `template_deck.example.json`.
   - Give every card a unique `id` (start with `rem_` so it never clashes with built-in cards).
   - Valid `category_id` values: `movies`, `actors`, `cricket`, `personalities`, `things`, `party_gk`.
   - Valid `difficulty` values: `easy`, `medium`, `hard`.
2. Open **`index.json`**, click the pencil icon to edit, and add an entry to `"packs"`:

```json
{
  "schema_version": 1,
  "updated_at": "2027-01-15",
  "packs": [
    {
      "id": "deck_summer_movies_2027",
      "version": 1,
      "name": "Summer Movies 2027",
      "description": "Fresh theatrical hits",
      "category_id": "movies",
      "subcategory_id": "bollywood_movies",
      "icon_key": "local_movies",
      "difficulty_label": "Easy",
      "file": "summer_movies_2027.json",
      "card_count": 2,
      "sha256": ""
    }
  ]
}
```

3. Click **Commit changes** to `main`. The next time any player opens CueUp with internet, the app downloads and adds the deck automatically.

## Updating an Existing Deck Later

- Keep the same `"id"` and bump `"version"` (e.g. `1` → `2`) in **both** the deck JSON file and `index.json`.
- If a player is offline, all existing decks on their phone continue working normally.
