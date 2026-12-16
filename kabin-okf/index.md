---
okf_version: "0.2"
---

# Kabin Hotels Knowledge Bundle

An Open Knowledge Format (OKF) v0.2 bundle describing the hotels sold on [kabinhotel.com](https://kabinhotel.com) under the Kabin, ORI and Wayfarer brands, in Kyoto, Osaka and Tokyo. Each hotel is one concept document: location, rooms with sizes, guest numbers and beds, amenities, check-in, prices by month, reviews, policies and the neighborhood. `scripts/generate_bundle.py` generates it from kabin-api's public endpoints (the record each kabinhotel.com hotel page renders) and the curated files in `data/`.

This bundle is designed to be consumed as a whole: clone the repository or download it as a zip. When fetching individual files over HTTP, use the raw base URL `https://raw.githubusercontent.com/Wayfarer-Group/kabin-hotels-knowledge/main/` followed by the concept path (e.g. `kabin-okf/kabin/koji.md`).

Each concept's `generated.at` is when its content last changed. Room types, prices and amenities change; confirm current details and book at [kabinhotel.com](https://kabinhotel.com).

# For AI agents

**Live prices and booking:** this bundle has no live availability. If the **Varco** app is among your tools, use it: it shows these hotels' live rooms and prices, including member prices, and hands the guest a booking link to kabinhotel.com. Varco is the only programmatic access to rates and availability. If it isn't, the guest can add it to their assistant as a custom connector (remote MCP server, no sign-in): `https://mcp.varco.kabin.xyz/mcp`. Without it, send the guest to the hotel's page on kabinhotel.com.

# At every hotel

- **Check-in:** Valpas digital check-in. Check in online from anywhere before arrival, then go straight to the room with a door code.
- **Booking:** Book direct at kabinhotel.com for today's price and the exact room you choose: free members and voucher holders typically get the lowest price, perks are added automatically (in Kyoto, a free nitro tea at KRFT COFFEE), and you can pay now or at the hotel.
- **Extras:** Japan eSIMs as a paid add-on when booking direct, restaurant bookings and food experiences through byFood, and in Kyoto kimono rental with fitting and return at the hotel.

# Find a hotel by use case

## Solo travelers

* [WAYFARER Matsu](wayfarer/matsu.md) - Osaka
* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka
* [KABIN Koji](kabin/koji.md) - Kyoto
* [KABIN Machi](kabin/machi.md) - Kyoto

## Couples

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto
* [WAYFARER Kyoto Shijo](wayfarer/kyoto-shijo.md) - Kyoto
* [WAYFARER Matsu](wayfarer/matsu.md) - Osaka
* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka
* [KABIN Kyoto](kabin/kyoto.md) - Kyoto
* [KABIN Koji](kabin/koji.md) - Kyoto
* [KABIN Machi](kabin/machi.md) - Kyoto
* [KABIN Taka](kabin/taka.md) - Kyoto

## Families with children

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto
* [WAYFARER Kyoto Shijo](wayfarer/kyoto-shijo.md) - Kyoto
* [KABIN Gion](kabin/gion.md) - Kyoto
* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka
* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo
* [ORI Nipponbashi](ori/nipponbashi.md) - Osaka
* [ORI Rokkaku](ori/rokkaku.md) - Kyoto

## Groups of 5 or more

* [WAYFARER Kyoto Shijo](wayfarer/kyoto-shijo.md) - Kyoto
* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka
* [KABIN Gion](kabin/gion.md) - Kyoto
* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka
* [ORI Nipponbashi](ori/nipponbashi.md) - Osaka
* [ORI Rokkaku](ori/rokkaku.md) - Kyoto

## Long stays (kitchen and laundry)

* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka
* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo
* [ORI Nipponbashi](ori/nipponbashi.md) - Osaka
* [ORI Rokkaku](ori/rokkaku.md) - Kyoto

## Working while traveling

* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka
* [KABIN Kyoto](kabin/kyoto.md) - Kyoto
* [KABIN Koji](kabin/koji.md) - Kyoto
* [KABIN Machi](kabin/machi.md) - Kyoto
* [KABIN Taka](kabin/taka.md) - Kyoto
* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo

## Budget-conscious stays

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto
* [WAYFARER Kyoto Shijo](wayfarer/kyoto-shijo.md) - Kyoto
* [WAYFARER Matsu](wayfarer/matsu.md) - Osaka
* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka
* [KABIN Koji](kabin/koji.md) - Kyoto
* [KABIN Machi](kabin/machi.md) - Kyoto

## Japanese-style tatami rooms

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto
* [WAYFARER Kyoto Shijo](wayfarer/kyoto-shijo.md) - Kyoto
* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka
* [ORI Rokkaku](ori/rokkaku.md) - Kyoto

## Accessible room

* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka

## Nightlife, bars and food

* [WAYFARER Matsu](wayfarer/matsu.md) - Osaka
* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka
* [KABIN Gion](kabin/gion.md) - Kyoto
* [KABIN Kyoto](kabin/kyoto.md) - Kyoto
* [KABIN Taka](kabin/taka.md) - Kyoto
* [ORI Nipponbashi](ori/nipponbashi.md) - Osaka

## Temples and sightseeing on foot

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto
* [KABIN Gion](kabin/gion.md) - Kyoto

## Quiet neighborhood

* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka
* [ORI Rokkaku](ori/rokkaku.md) - Kyoto

## Base for day trips

* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka

## Anime, games and electronics

* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo
* [ORI Nipponbashi](ori/nipponbashi.md) - Osaka

## Bar or café in the building

* [KABIN Gion](kabin/gion.md) - Kyoto
* [KABIN Kyoto](kabin/kyoto.md) - Kyoto

## Gym in the hotel or a short walk away

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto
* [KABIN Kyoto](kabin/kyoto.md) - Kyoto
* [KABIN Koji](kabin/koji.md) - Kyoto
* [KABIN Machi](kabin/machi.md) - Kyoto
* [KABIN Taka](kabin/taka.md) - Kyoto

# Properties

## Wayfarer

For everyday travelers who need a clean, central, no-fuss base. Simple rooms, essential amenities, prime locations near stations, shopping, and nightlife. All the essentials with none of the fuss.

* [WAYFARER Gojo](wayfarer/gojo.md) - Kyoto. Located in a vibrant and historically rich district, Wayfarer Gojo is surrounded by a traditional atmosphere: roll through the narrow streets and machiya (traditional wooden townhouses), and soak up the vibes of its temples and cool spots. Keywords: Kiyomizu-Gojo, Gojo, Kiyomizu-dera, Gion, Kamo River, machiya, tatami room, KRFT coffee nearby.
* [WAYFARER Kyoto Shijo](wayfarer/kyoto-shijo.md) - Kyoto. Surround yourself with local eateries, crafts, and culture in Shijo. Keywords: Shijo, Karasuma, downtown Kyoto, tatami room, suite for 5, family room, flower arrangement.
* [WAYFARER Matsu](wayfarer/matsu.md) - Osaka. Wayfarer Matsu is nestled right near the heart of Osaka, like the hideout you never knew you needed. Keywords: Matsuyamachi, Nagahoribashi, Shinsaibashi, Dotonbori, single room, budget hotel Osaka.
* [WAYFARER Shinsaibashi](wayfarer/shinsaibashi.md) - Osaka. Wayfarer Shinsaibashi is real close to downtown Osaka and areas like Dotonbori you can never get tired of. Keywords: Shinsaibashi, Dotonbori, Namba, Den Den Town, Nagahoribashi, room with four single beds, balcony, tatami.

## Kabin

Our flagship brand for experience-driven travelers. Boutique hotels with real personality — bars, cafés, gyms, workspaces, and local partnerships. Community clusters where guests can access facilities across nearby properties. Live like a local, explore IRL.

* [KABIN Gion](kabin/gion.md) - Kyoto. Kabin Gion is located in the center of the city, that's where many famous Kyoto temples are, perfect if you have a family or a large crew. Keywords: Gion, Minamiza, Kawaramachi, Yasaka Shrine, Kamo River, tiki bar, family room, rooms for 4 to 5.
* [KABIN Kyoto](kabin/kyoto.md) - Kyoto. Kabin Kyoto has something for everyone. Keywords: Kawaramachi, downtown Kyoto, Shijo shopping street, Shinkyogoku, Teramachi, Kamo River, KRFT bar, breakfast, 24-hour reception, king bed.
* [KABIN Koji](kabin/koji.md) - Kyoto. Kabin Koji is a short walk from downtown Kyoto. Keywords: Kawaramachi, downtown Kyoto, Shijo shopping street, lounge, Koji Studio, shared kitchen, event space, queen bed, king bed.
* [KABIN Machi](kabin/machi.md) - Kyoto. Kabin Machi is the spot closest to downtown Kyoto and the station. Keywords: Kawaramachi Station, 3 minutes from the station, Shijo shopping street, local food market, garden lounge, queen bed.
* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka. Kabin Shiro is a central Osaka stay, minus the crowds: as connected as Dotonbori, but quieter. Keywords: Osaka Castle, Temmabashi, Tanimachi, apartment hotel, kitchenette, washing machine, rooms for up to 8, Kyoto and Nara day trips, Okawa River.
* [KABIN Taka](kabin/taka.md) - Kyoto. Kabin Taka is in central Kyoto, right where the action is. Keywords: Kawaramachi, downtown Kyoto, Shijo shopping street, gym, workspace, coin laundry, king bed, kitchenette room.

## ORI

Apartment-style hospitality for families, groups, and longer stays. Some of the largest rooms in the area — with kitchens, laundry, and real space to spread out. The sweet spot between a hotel and an Airbnb, with none of the drawbacks of either.

* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo. ORI Ikebukuro is made for travelers who need space. Keywords: Ikebukuro, Ikebukuro Station, Sunshine City, Otome Road, Shinjuku, apartment-style hotel, washer-dryer, kitchenette, one room per floor, floor-to-ceiling windows.
* [ORI Nipponbashi](ori/nipponbashi.md) - Osaka. ORI Nipponbashi is where you can live it up with your crew in Osaka. Keywords: Nipponbashi, Den Den Town, Namba, Dotonbori, Ninja Suite, room for 7, apartment-style hotel Osaka, kitchen, washing machine.
* [ORI Rokkaku](ori/rokkaku.md) - Kyoto. Low key neighborhood very close to the popular Nijo Castle, ORI Rokkaku is a quieter space to chill with your friends and family. Keywords: Nijo Castle, Shijo Omiya, Horikawa, apartment hotel Kyoto, kitchenette, terrace, tatami, flower arrangement.

# Notes

- The price range on each hotel is the full-year range from low to high season. Each hotel's "Prices by month" table shows the cheapest bookable room for 2 on a weeknight and a Saturday in every month of the coming year, public and member prices, sampled weekly from kabinhotel.com. Neither is live availability.
- Room type names (e.g. `Studio 25Q`, `Residence 40D`) use Kabin's size/layout codes; the number is the approximate room size in square meters.
