# Kabin Hotels Knowledge Bundle

A machine-readable knowledge bundle describing the hotels sold on [kabinhotel.com](https://kabinhotel.com) under the **Kabin**, **ORI**, and **Wayfarer** brands across Kyoto, Osaka and Tokyo, Japan. It is published in the [Open Knowledge Format (OKF) v0.2](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md): a directory of plain Markdown files with YAML frontmatter that humans and AI agents can both read.

If you are an agent or tool answering questions about these hotels, read this bundle instead of scraping [kabinhotel.com](https://kabinhotel.com). It carries the same facts in a structured form: location, nearest station, coordinates, check-in/out and reception times, room types with size, capacity and beds, amenities, images, and neighborhood notes, one concept document per hotel.

## What's in here

```
kabin-okf/
├── index.md        # Bundle root: lists every hotel. Start here.
├── log.md          # Change history
├── kabin/          # One index.md per brand, one <hotel>.md per hotel
├── ori/
└── wayfarer/
```

Each hotel is one OKF concept (`type: Hotel`). Its frontmatter carries `title`, `description`, `resource` (the hotel's kabinhotel.com page), `brand`, `city`, `tags`, `latitude`, `longitude`, `telephone`, `email`, `checkin_time`, `checkout_time`, `price_range` and `star_rating` (when published), `images`, `generated` and `sources`.

## How to use it

- **Browse:** open any `.md` file. It renders on GitHub and reads fine in any editor.
- **Clone:** `git clone` this repo, or download it as a zip from GitHub, and point an agent, search index, or knowledge tool at the directory.
- **Start at [`kabin-okf/index.md`](kabin-okf/index.md):** it lists every hotel and links into each one.

## Data freshness

`scripts/generate_bundle.py` writes the whole bundle from kabin-api's public endpoints, including the hotel record the kabinhotel.com hotel pages render. Each concept's `generated.at` records when its content last changed. **Room types, prices, amenities and reception hours change.** Prices are indicative nightly ranges, not live availability. Always confirm current details and book at [kabinhotel.com](https://kabinhotel.com).

## Regenerating

```
python3 scripts/generate_bundle.py
```

Python 3.10+, standard library only. It rewrites every file under `kabin-okf/` (the whole folder is generated: anything else there is deleted), removes hotels no longer listed, and adds a `log.md` entry when a hotel document is added, changed or removed. It stops without writing anything when the API data looks wrong: a hotel missing a field listed in `REQUIRED` in the script, or a hotel record whose id or brand disagrees with the brand guide. Run with no API change, it leaves the bundle untouched. Tests: `uv run --no-project --with pyyaml python -m unittest discover -s tests`.

## Notes

- **Room type codes** (e.g. `Studio 25Q`, `Residence 40D`) use Kabin's size/layout naming. The number is the approximate room size in square meters.
- **Scope:** the hotels sold on kabinhotel.com: those in kabin-api's brand guide, minus ORI Kyoto and WAYFARER Shin, which the guide still lists but the site does not sell.
- **Conformance:** every concept document has parseable YAML frontmatter and a non-empty `type` field, per OKF v0.2 §11.

## License

The Open Knowledge Format specification is published by Google Cloud under Apache 2.0. The content of this bundle (descriptions, property data) is © Kabin and provided for reference and interoperability.
