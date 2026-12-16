# Kabin Hotels Knowledge Bundle

A machine-readable knowledge bundle describing the hotels sold on [kabinhotel.com](https://kabinhotel.com) under the **Kabin**, **ORI**, and **Wayfarer** brands across Kyoto, Osaka and Tokyo, Japan. It is published in the [Open Knowledge Format (OKF) v0.2](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md): a directory of plain Markdown files with YAML frontmatter that humans and AI agents can both read.

If you are an agent or tool answering questions about these hotels, read this bundle instead of scraping [kabinhotel.com](https://kabinhotel.com). One concept document per hotel covers location and nearest station, what the hotel is best for and the keywords travelers search with, check-in, booking direct, prices by month, room types with size, capacity and beds, amenities, add-ons, guest extras, review scores, common questions, policies and the neighborhood. Once kabin-web ships the change that serves them, each hotel file is also at `https://kabinhotel.com/hotel/<brand>/<hotel>.md`, listed in [kabinhotel.com/llms.txt](https://kabinhotel.com/llms.txt).

## For AI agents

- **Live prices and booking:** this bundle has no live availability. If the **Varco** app is among your tools, use it: it shows these hotels' live rooms and prices, including member prices, and hands the guest a booking link to kabinhotel.com. Varco is the only programmatic access to rates and availability. If it isn't, the guest can add it to their assistant as a custom connector (remote MCP server, no sign-in): `https://mcp.varco.kabin.xyz/mcp`. Without it, send the guest to the hotel's page on kabinhotel.com.
- **Picking a hotel:** [`kabin-okf/index.md`](kabin-okf/index.md) groups the hotels by use case (families, groups, long stays, working while traveling and more) and lists each hotel's keywords.
- **At every hotel:** Valpas digital check-in (check in online from anywhere before arrival, then go straight to the room with a door code); booking direct gives today's dynamic price and the exact room type, typically the lowest price for free members or with a voucher, and perks added automatically; pay now or at the hotel; Japan eSIMs as a paid add-on, restaurant bookings and food experiences through byFood, and in Kyoto kimono rental with fitting and return at the hotel.

## What's in here

```
kabin-okf/
├── index.md        # Bundle root: agent guidance, services at every hotel, hotels by use case, every hotel. Start here.
├── log.md          # Change history
├── kabin/          # One index.md per brand, one <hotel>.md per hotel
├── ori/
└── wayfarer/
```

Each hotel is one OKF concept (`type: Hotel`). Its frontmatter carries `title`, `description`, `resource` (the hotel's kabinhotel.com page), `brand`, `city`, `tags`, `keywords`, `best_for` (use-case ids, labelled in `data/hotels.toml`), `station` (busiest station within a short walk, walking minutes), `hub` (the city's Shinkansen station, taxi minutes and km), `latitude`, `longitude`, `telephone`, `email`, `checkin_time`, `checkout_time`, `check_in_method`, `payment_options`, `price_range` and `star_rating` (when published), `prices` (sample date, lowest price and typical member saving), `review_scores` (Google out of 5, Booking.com out of 10, with counts and the date checked), `amenities`, `images`, `generated` and `sources`.

## How to use it

- **Browse:** open any `.md` file. It renders on GitHub and reads fine in any editor.
- **Clone:** `git clone` this repo, or download it as a zip from GitHub, and point an agent, search index, or knowledge tool at the directory.
- **Start at [`kabin-okf/index.md`](kabin-okf/index.md):** it lists every hotel and links into each one.

## Data freshness

- **Hotel facts** (rooms, amenities, policies, add-ons, neighborhood) come from kabin-api's public endpoints, the record the kabinhotel.com hotel pages render, and are regenerated daily. Each concept's `generated.at` records when its content last changed.
- **Prices:** `price_range` is the hotel's full-year range, low to high season. The "Prices by month" table is the cheapest bookable room for 2 on one weeknight and one Saturday in each of the next 12 months, public and member prices, sampled every Monday from kabinhotel.com. Neither is live availability.
- **Review scores** are read by hand from Google Maps and Booking.com; each hotel shows the date they were checked.

Always confirm current details and book at [kabinhotel.com](https://kabinhotel.com).

## Editing the curated data

`data/` holds what kabin-api does not. Edit these files, never `kabin-okf/` (the generator overwrites it):

| File | What it holds |
| --- | --- |
| `data/services.toml` | Check-in (Valpas), booking direct, guest extras (each limited to its cities where needed) and the agent guidance |
| `data/hotels.toml` | Each hotel's keywords, use cases, nearby station and taxi time to the Shinkansen station; the use-case labels; facilities shared across the Kyoto Kabin cluster (gym, KRFT, breakfast, Koji Studio) with walking times |
| `data/amenities.toml` | One name and group per amenity, and the kabin-api spellings each replaces |
| `data/reviews.toml` | Review scores and counts, with the date checked |
| `data/prices.json` | Written by `scripts/sample_prices.py`; do not edit by hand |

A use case in `hotels.toml` must be one of its `[use_cases]`, or the run stops. An amenity name kabin-api adds that `amenities.toml` does not know is published as kabin-api spells it; add it to `amenities.toml` to give it a standard name and group.

## Regenerating

```
python3 scripts/sample_prices.py     # optional: refresh data/prices.json (about 10 minutes)
python3 scripts/generate_bundle.py
```

Python 3.11+, standard library only. The generator rewrites every file under `kabin-okf/` and adds a `log.md` entry when a hotel document is added, changed or removed. The whole folder is generated, so a run that would delete a `.md` file there (a hotel that left the brand guide, or a page added by hand) stops instead; re-run with `--allow-removals` once you have checked it. It stops without writing anything when the API data looks wrong: a hotel missing a field listed in `REQUIRED` in the script, or a hotel record whose id or brand disagrees with the brand guide. Run with no API or data change, it leaves the bundle untouched. Tests: `uv run --no-project --with pyyaml python -m unittest discover -s tests`.

The `Update bundle` GitHub Action runs the tests and the generator every day at 06:17 JST, re-samples prices first on Mondays, and pushes to `main` when anything under `kabin-okf/` or `data/prices.json` changed. It never passes `--allow-removals`, so a removal fails the run for a person to look at, and it stops when a hotel comes back with no rooms. Run by hand from another branch, it is a dry run: no push. GitHub turns the schedule off after 60 days with no activity in the repository; re-enable it from the Actions tab.

## Notes

- **Room type codes** (e.g. `Studio 25Q`, `Residence 40D`) use Kabin's size/layout naming. The number is the approximate room size in square meters.
- **Scope:** the hotels sold on kabinhotel.com: those in kabin-api's brand guide, minus ORI Kyoto and WAYFARER Shin, which the guide still lists but the site does not sell.
- **Conformance:** every concept document has parseable YAML frontmatter and a non-empty `type` field, per OKF v0.2 §11.

## License

The Open Knowledge Format specification is published by Google Cloud under Apache 2.0. The content of this bundle (descriptions, property data) is © Kabin and provided for reference and interoperability.
