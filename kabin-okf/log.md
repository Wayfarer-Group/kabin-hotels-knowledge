# Bundle Update Log

## 2026-06-18
* **Index**: Rewrote the bundle-root `index.md` to list all 11 properties directly (single-hop relative links, grouped by brand) so the root file alone exposes every concept, instead of linking only to brand directories (which 404 over the raw GitHub CDN).
* **Cleanup**: Removed a stray, broken duplicate `index.md` at the repository root (it linked to non-existent top-level brand directories); the bundle root remains `kabin-okf/`.

## 2026-06-17
* **Initialization**: Created OKF bundle with 11 properties across 3 brands (Kabin, ORI, Wayfarer).
* **Source**: Generated from official kabinhotel.com property pages (schema.org Hotel JSON-LD + rendered content).
