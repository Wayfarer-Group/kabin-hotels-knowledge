---
okf_version: "0.2"
---

# Kabin Hotels Knowledge Bundle

An Open Knowledge Format (OKF) v0.2 bundle describing the hotels sold on [kabinhotel.com](https://kabinhotel.com) under the Kabin, ORI and Wayfarer brands. Each hotel is one concept document. `scripts/generate_bundle.py` generates it from kabin-api's public endpoints, including the hotel record the kabinhotel.com hotel pages render.

This bundle is designed to be consumed as a whole: clone the repository or download it as a zip. When fetching individual files over HTTP, use the raw base URL `https://raw.githubusercontent.com/Wayfarer-Group/kabin-hotels-knowledge/main/` followed by the concept path (e.g. `kabin-okf/kabin/koji.md`).

Each concept's `generated.at` is when its content last changed. Room types, prices and amenities change; confirm current details and book at [kabinhotel.com](https://kabinhotel.com).

# Properties

## Wayfarer

For everyday travelers who need a clean, central, no-fuss base. Simple rooms, essential amenities, prime locations near stations, shopping, and nightlife. All the essentials with none of the fuss.

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto. Located in a vibrant and historically rich district, Wayfarer Gojo is surrounded by a traditional atmosphere: roll through the narrow streets and machiya (traditional wooden townhouses), and soak up the vibes of its temples and cool spots.
* [WAYFARER Kyoto Shijo](wayfarer/kyoto-shijo.md) - Kyoto. Surround yourself with local eateries, crafts, and culture in Shijo.
* [WAYFARER Matsu](wayfarer/matsu.md) - Osaka. Wayfarer Matsu is nestled right near the heart of Osaka, like the hideout you never knew you needed.
* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka. Wayfarer Shinsaibashi is real close to downtown Osaka and areas like Dotonbori you can never get tired of.

## Kabin

Our flagship brand for experience-driven travelers. Boutique hotels with real personality — bars, cafés, gyms, workspaces, and local partnerships. Community clusters where guests can access facilities across nearby properties. Live like a local, explore IRL.

* [KABIN Gion](kabin/gion.md) - Kyoto. Kabin Gion is located in the center of the city, that's where many famous Kyoto temples are, perfect if you have a family or a large crew.
* [KABIN Kyoto](kabin/kyoto.md) - Kyoto. Kabin Kyoto has something for everyone.
* [KABIN Koji](kabin/koji.md) - Kyoto. Kabin Koji is a short walk from downtown Kyoto.
* [KABIN Machi](kabin/machi.md) - Kyoto. Kabin Machi is the spot closest to downtown Kyoto and the station.
* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka. Kabin Shiro is a central Osaka stay, minus the crowds: as connected as Dotonbori, but quieter.
* [KABIN Taka](kabin/taka.md) - Kyoto. Kabin Taka is in central Kyoto, right where the action is.

## ORI

Apartment-style hospitality for families, groups, and longer stays. Some of the largest rooms in the area — with kitchens, laundry, and real space to spread out. The sweet spot between a hotel and an Airbnb, with none of the drawbacks of either.

* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo. ORI Ikebukuro is made for travelers who need space.
* [ORI Nipponbashi](ori/nipponbashi.md) - Osaka. ORI Nipponbashi is where you can live it up with your crew in Osaka.
* [ORI Rokkaku](ori/rokkaku.md) - Kyoto. Low key neighborhood very close to the popular Nijo Castle, ORI Rokkaku is a quieter space to chill with your friends and family.

# Notes

- Prices are indicative nightly ranges from the public site, not live availability.
- Room type names (e.g. `Studio 25Q`, `Residence 40D`) use Kabin's size/layout codes; the number is the approximate room size in square meters.
