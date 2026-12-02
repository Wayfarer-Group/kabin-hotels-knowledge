---
okf_version: "0.1"
title: Kabin Hotels Knowledge Bundle
description: Structured knowledge bundle for the Kabin, ORI, and Wayfarer hotel portfolio in Kyoto, Osaka and Tokyo.
timestamp: 2026-12-01T03:00:00Z
---

# Kabin Hotels Knowledge Bundle

An Open Knowledge Format (OKF) bundle describing the hotels operated under the Kabin, ORI, and Wayfarer brands across Kyoto, Osaka and Tokyo, Japan. Each property is one concept document. Data is sourced from the official kabinhotel.com property pages.

This bundle is designed to be consumed as a whole: clone the repository or download the release archive. When fetching individual files over HTTP, use the raw base URL `https://raw.githubusercontent.com/Wayfarer-Group/kabin-hotels-knowledge/main/` followed by the concept path (e.g. `kabin-okf/kabin/gion.md`).

**Last verified:** 2026-12-01. Room types, prices, and amenities change; treat the `source_verified` field on each concept as the as-of date and confirm current details at [kabinhotel.com](https://kabinhotel.com).

# Properties

## Kabin
Boutique community-style hotels for live-like-a-local travelers, split across nearby properties that share facilities.

* [KABIN Gion](kabin/gion.md) - Kyoto, Gion district.
* [KABIN Kyoto](kabin/kyoto.md) - Kyoto, Kawaramachi / central downtown.
* [KABIN Koji](kabin/koji.md) - Kyoto, Kawaramachi area.
* [KABIN Machi](kabin/machi.md) - Kyoto, Kawaramachi area.
* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka, Temmabashi / Osaka Castle.
* [KABIN Taka](kabin/taka.md) - Kyoto, Kawaramachi area.

## ORI
Residence- and suite-focused properties offering larger, design-led rooms.

* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo, Minami Ikebukuro.
* [ORI Rokkaku](ori/rokkaku.md) - Kyoto, Horikawa area.
* [ORI Nipponbashi](ori/nipponbashi.md) - Osaka, Nipponbashi.

## Wayfarer
Studio and tatami-style stays blending Japanese design with everyday comfort.

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto, Kawaramachi area.
* [WAYFARER Kyoto Shijo](wayfarer/kyoto-shijo.md) - Kyoto, Shijo area.
* [WAYFARER Matsu](wayfarer/matsu.md) - Osaka, Shinsaibashi area.
* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka, Shinsaibashi.

# Notes

- Prices shown are indicative nightly ranges from the public site, not live availability.
- Room type names (e.g. `Studio 25Q`, `Residence 40D`) use Kabin's internal size/layout codes; the leading number is approximate room size in square meters.
- This bundle excludes properties no longer in the portfolio (Wayfarer Shin and ORI Kyoto, both divested).
