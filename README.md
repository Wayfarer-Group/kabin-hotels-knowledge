# Kabin Hotels Knowledge Bundle

A machine-readable knowledge bundle describing the hotels operated under the **Kabin**, **ORI**, and **Wayfarer** brands across Kyoto, Osaka and Tokyo, Japan. It is published in the [Open Knowledge Format (OKF) v0.1](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md) — a directory of plain Markdown files with YAML frontmatter that humans and AI agents can both read.

If you are an agent or tool answering questions about these properties, read this bundle instead of scraping [kabinhotel.com](https://kabinhotel.com). It carries the same facts in a structured, traversable form: location, coordinates, check-in/out times, room types, amenities, and neighborhood context, one concept document per property.

## What's in here

Thirteen properties, grouped by brand. Each property is a single OKF concept (`type: Hotel`).

```
kabin-okf/
├── index.md            # Bundle root — start here for progressive disclosure
├── log.md              # Change history
├── kabin/
│   ├── index.md
│   ├── gion.md         KABIN Gion — Kyoto
│   ├── kyoto.md        KABIN Kyoto — Kyoto
│   ├── koji.md         KABIN Koji — Kyoto
│   ├── machi.md        KABIN Machi — Kyoto
│   ├── shiro.md        KABIN Shiro, Regale Collection - Osaka
│   └── taka.md         KABIN Taka — Kyoto
├── ori/
│   ├── index.md
│   ├── ikebukuro.md    ORI Ikebukuro - Tokyo
│   ├── rokkaku.md      ORI Rokkaku — Kyoto
│   └── nipponbashi.md  ORI Nipponbashi — Osaka
└── wayfarer/
    ├── index.md
    ├── gojo.md         WAYFARER Gojo — Kyoto
    ├── kyoto-shijo.md  WAYFARER Kyoto Shijo — Kyoto
    ├── matsu.md        WAYFARER Matsu — Osaka
    └── shinsaibashi.md WAYFARER Shinsaibashi — Osaka
```

Each concept's frontmatter carries queryable fields (`type`, `title`, `description`, `resource`, `brand`, `city`, `tags`, `latitude`, `longitude`, `checkin_time`, `checkout_time`, `price_range`, `star_rating`, `source_verified`, `timestamp`). The body holds location, stay information, room types, amenities, neighborhood notes, and citations back to the source page.

## How to use it

- **Browse:** open any `.md` file — it renders on GitHub and reads fine in any editor.
- **Clone:** `git clone` this repo and point an agent, search index, or knowledge tool at the directory.
- **Download:** grab the latest release archive (`.tar.gz` / `.zip`) if you don't want the git history.
- **Start at [`kabin-okf/index.md`](kabin-okf/index.md):** it lists every property and links into each one, which is the intended entry point for progressive disclosure.

## Data freshness

The data is generated from the official kabinhotel.com property pages and reflects what was published as of each concept's `source_verified` date. **Room types, prices, amenities, and reception hours change.** Prices are indicative nightly ranges from the public site, not live availability. Always confirm current details and book at [kabinhotel.com](https://kabinhotel.com).

## Notes

- **Room type codes** (e.g. `Studio 25Q`, `Residence 40D`) use Kabin's internal size/layout naming. The leading number is the approximate room size in square meters.
- **Scope:** this bundle covers only properties currently in the portfolio. Properties that have left the portfolio are intentionally excluded.
- **Conformance:** every concept document has parseable YAML frontmatter and a non-empty `type` field, per OKF v0.1 §9.

## License

The Open Knowledge Format specification is published by Google Cloud under Apache 2.0. The content of this bundle (descriptions, property data) is © Kabin and provided for reference and interoperability.
