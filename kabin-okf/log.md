# Bundle Update Log

## 2026-12-27
* **Updated**: [KABIN Gion](/kabin/gion.md)
* **Updated**: [KABIN Koji](/kabin/koji.md)
* **Updated**: [KABIN Kyoto](/kabin/kyoto.md)
* **Updated**: [KABIN Machi](/kabin/machi.md)
* **Updated**: [KABIN Shiro, Regale Collection](/kabin/shiro.md)
* **Updated**: [KABIN Taka](/kabin/taka.md)
* **Updated**: [ORI Ikebukuro](/ori/ikebukuro.md)
* **Updated**: [ORI Nipponbashi](/ori/nipponbashi.md)
* **Updated**: [ORI Rokkaku](/ori/rokkaku.md)
* **Updated**: [WAYFARER Gojo](/wayfarer/gojo.md)
* **Updated**: [WAYFARER Kyoto Shijo](/wayfarer/kyoto-shijo.md)
* **Updated**: [WAYFARER Matsu](/wayfarer/matsu.md)
* **Updated**: [WAYFARER Shinsaibashi](/wayfarer/shinsaibashi.md)

## 2026-12-20
* **Updated**: [KABIN Gion](/kabin/gion.md)
* **Updated**: [KABIN Koji](/kabin/koji.md)
* **Updated**: [KABIN Kyoto](/kabin/kyoto.md)
* **Updated**: [KABIN Machi](/kabin/machi.md)
* **Updated**: [KABIN Shiro, Regale Collection](/kabin/shiro.md)
* **Updated**: [KABIN Taka](/kabin/taka.md)
* **Updated**: [ORI Ikebukuro](/ori/ikebukuro.md)
* **Updated**: [ORI Nipponbashi](/ori/nipponbashi.md)
* **Updated**: [ORI Rokkaku](/ori/rokkaku.md)
* **Updated**: [WAYFARER Gojo](/wayfarer/gojo.md)
* **Updated**: [WAYFARER Kyoto Shijo](/wayfarer/kyoto-shijo.md)
* **Updated**: [WAYFARER Matsu](/wayfarer/matsu.md)
* **Updated**: [WAYFARER Shinsaibashi](/wayfarer/shinsaibashi.md)

## 2026-12-16
* **Updated**: [KABIN Gion](/kabin/gion.md)
* **Updated**: [KABIN Koji](/kabin/koji.md)
* **Updated**: [KABIN Kyoto](/kabin/kyoto.md)
* **Updated**: [KABIN Machi](/kabin/machi.md)
* **Updated**: [KABIN Shiro, Regale Collection](/kabin/shiro.md)
* **Updated**: [KABIN Taka](/kabin/taka.md)
* **Updated**: [ORI Ikebukuro](/ori/ikebukuro.md)
* **Updated**: [ORI Nipponbashi](/ori/nipponbashi.md)
* **Updated**: [ORI Rokkaku](/ori/rokkaku.md)
* **Updated**: [WAYFARER Gojo](/wayfarer/gojo.md)
* **Updated**: [WAYFARER Kyoto Shijo](/wayfarer/kyoto-shijo.md)
* **Updated**: [WAYFARER Matsu](/wayfarer/matsu.md)
* **Updated**: [WAYFARER Shinsaibashi](/wayfarer/shinsaibashi.md)

## 2026-12-09
* **Updated**: [KABIN Kyoto](/kabin/kyoto.md)
* **Updated**: [WAYFARER Shinsaibashi](/wayfarer/shinsaibashi.md)

## 2026-12-08
* **Updated**: [ORI Nipponbashi](/ori/nipponbashi.md)
* **Updated**: [WAYFARER Shinsaibashi](/wayfarer/shinsaibashi.md)

## 2026-12-05
* **Generator**: Every file in the bundle is now written by `scripts/generate_bundle.py` from kabin-api's public endpoints: the brand guide for the hotel list, `/hotels/<id>/details/`, and `/hotels/<brand>/<hotel>/`, the record the kabinhotel.com hotel page renders. Re-running it with no API change leaves the bundle unchanged.
* **Format**: Moved to OKF v0.2. `timestamp` and `source_verified` become `generated: {by, at}`, which changes only when a hotel's content does, and the `# Citations` section becomes `sources` frontmatter. The root `index.md` keeps only `okf_version` in its frontmatter.
* **Content**: Each hotel now lists its images, room sizes, guest capacity and beds. Amenities are split into the hotel's own, shared facilities nearby, and what is available on request; the old lists were the first five shown on the hotel page.
* **Telephone**: Written in international form (`+81...`). kabin-api holds KABIN Shiro's as `090-7505-5099` and ORI Ikebukuro's as `+81 070 3535 5013`; both now read as dialable from abroad.

## 2026-12-01
* **Added**: KABIN Shiro, Regale Collection (Osaka) and ORI Ikebukuro (Tokyo), both live on kabinhotel.com but missing from the bundle. Generated from the kabin-api hotel records behind their official pages.
* **Links**: Every `resource` and citation now uses the canonical `https://kabinhotel.com/hotel/<brand>/<hotel>/` URL. The old `/<brand>/<hotel>/` form still redirects with a 301.
* **Scope**: The portfolio now spans Kyoto, Osaka and Tokyo.
* **Frontmatter**: `telephone` is quoted. Unquoted, YAML read `+81...` as an integer and dropped the plus sign.

## 2026-06-18
* **Index**: Rewrote the bundle-root `index.md` to list all 11 properties directly (single-hop relative links, grouped by brand) so the root file alone exposes every concept, instead of linking only to brand directories (which 404 over the raw GitHub CDN).
* **Cleanup**: Removed a stray, broken duplicate `index.md` at the repository root (it linked to non-existent top-level brand directories); the bundle root remains `kabin-okf/`.

## 2026-06-17
* **Initialization**: Created OKF bundle with 11 properties across 3 brands (Kabin, ORI, Wayfarer).
* **Source**: Generated from official kabinhotel.com property pages (schema.org Hotel JSON-LD + rendered content).
