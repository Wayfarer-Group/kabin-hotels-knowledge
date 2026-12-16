"""Regenerates the kabin-okf/ bundle (OKF v0.2) from kabin-api's public endpoints and the curated files in data/.

Run from anywhere: python3 scripts/generate_bundle.py [--allow-removals]
Stdlib only. Re-running with no API change leaves the bundle byte-identical: a concept's
generated.at moves only when its content does, and log.md gains an entry only when a file changes.

data/ holds what kabin-api does not: services.toml (check-in, booking, extras and agent guidance true at every
hotel), amenities.toml (one name and group per amenity), hotels.toml (keywords and use cases), reviews.toml
(review scores) and prices.json (monthly prices written by scripts/sample_prices.py).
"""

import html
import json
import re
import statistics
import sys
import tomllib
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

API = 'https://api.kabinhotel.xyz'
SITE = 'https://kabinhotel.com'
GENERATOR = 'process:generate-bundle'
ROOT = Path(__file__).resolve().parent.parent
BUNDLE = ROOT / 'kabin-okf'
DATA = ROOT / 'data'
JST = timezone(timedelta(hours=9))

# ORI Kyoto (2) and WAYFARER Shin (39) are not sold on kabinhotel.com. kabin-api PR #513 (merged to qa
# 2026-12-03) drops them from the brand guide itself; once the live guide stops listing them, delete this.
NOT_WEB_SOLD = {2, 39}

# A hotel document is not worth publishing without these, so an empty one stops the run. rooms is here
# because the daily Action pushes without review: an API answer that lost a hotel's rooms must not go out.
REQUIRED = ('name', 'brand', 'city', 'description', 'latitude', 'longitude', 'phone', 'email', 'maps_url',
            'checkin_time', 'checkout_time', 'rooms')


def get_json(path):
    request = urllib.request.Request(API + path, headers={'Accept': 'application/json', 'Accept-Language': 'en'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def hotel_page_path(brand, long_name):
    """The hotel page path on kabinhotel.com: long name minus the brand, spaces hyphenated, any name
    containing "shiro" is shiro. kabin-web owns the rule (getHotelUrl and getHotelPath); this is the copy
    in mcp_varco's tools/checkout.py."""
    brand = brand.lower()
    name = long_name.lower().replace(brand, '', 1).strip().replace(' ', '-')
    if 'shiro' in name:
        name = 'shiro'
    return f'/hotel/{brand}/{name}/'


def q(value):
    """A YAML scalar. JSON is valid YAML, and quoting keeps '+81...' a string. C1 controls and Unicode
    line separators are escaped: YAML rejects or rewrites them raw."""
    return re.sub('[\x80-\x9f\u2028\u2029]', lambda m: f'\\u{ord(m[0]):04x}', json.dumps(value, ensure_ascii=False))


def lf(text):
    """Line endings as read_text gives them back, so a re-run compares equal."""
    return text.replace('\r\n', '\n').replace('\r', '\n')


def one_line(text):
    return ' '.join((text or '').split())


def first_sentence(text):
    return re.split(r'(?<=[.!?])\s+', text.strip(), maxsplit=1)[0]


def paragraphs(text):
    return '\n\n'.join(p.strip() for p in re.split(r'(?:\r?\n){2,}', text.replace('\r\n', '\n')) if p.strip())


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def phone(number):
    """E.164, so it can be dialled from abroad. kabin-api holds most as +81..., but also 090-7505-5099
    and +81 070 3535 5013 (the domestic trunk 0 kept after the country code)."""
    digits = re.sub(r'[^0-9]', '', number)
    if number.strip().startswith('+'):
        if not digits.startswith('81'):
            return '+' + digits
        digits = digits[2:]
    return '+81' + digits.removeprefix('0')


def address(details):
    parts = [details['address']] if details.get('address') else []
    for extra in (details['city'], details['postal_code']):
        if extra and not any(extra in part for part in parts):
            parts.append(extra)
    return ', '.join(parts + ['Japan'])


def load_curated(data=DATA, prices=None):
    """The curated inputs in data/ as one dict. prices.json is optional: without it there is no price table."""
    def toml(name):
        return tomllib.loads((data / name).read_text(encoding='utf-8'))

    prices_path = prices or data / 'prices.json'
    hotels = toml('hotels.toml')
    amenities = toml('amenities.toml')
    aliases = {}
    for order, item in enumerate(amenities['amenity']):
        item['order'] = order
        if item['group'] not in amenities['groups']:
            sys.exit(f'amenities.toml: {item["name"]} is in unknown group {item["group"]}.')
        for alias in item['aliases']:
            aliases[alias.casefold()] = item
    names = {item['name'] for item in amenities['amenity']}
    for shared in hotels.get('shared', []):
        if shared['amenity'] not in names:
            sys.exit(f'hotels.toml: shared facility {shared["amenity"]} is not an amenity name in amenities.toml.')
    for hotel_id, hotel in hotels.get('hotels', {}).items():
        unknown = [u for u in hotel.get('best_for', []) if u not in hotels['use_cases']]
        if unknown:
            sys.exit(f'hotels.toml: hotel {hotel_id} uses unknown use case(s) {", ".join(unknown)}.')
    return {
        'services': toml('services.toml'),
        'groups': amenities['groups'],
        'aliases': aliases,
        'use_cases': hotels['use_cases'],
        'hotels': hotels.get('hotels', {}),
        'shared': hotels.get('shared', []),
        'reviews': toml('reviews.toml').get('hotels', {}),
        'prices': json.loads(prices_path.read_text(encoding='utf-8')).get('hotels', {}) if prices_path.exists() else {},
    }


def block(text):
    return text.strip('\n')


def yen(value):
    return f'¥{value:,}'


def round_yen(value):
    return int(round(value / 100.0)) * 100


def amenity_groups(web, policies, aliases, groups):
    """{group: [names]} in the groups' order, names in amenities.toml's order (unknown names last). kabin-api's
    lists are merged, renamed to one spelling and de-duplicated; an amenity on site is not repeated as on
    request or nearby."""
    # 'highlight' is the hotel page's amenity list, which mixes room, building and on-request items.
    sources = [('highlight', web['amenities'])] + [
        (group, web['reservation_amenities'].get(key) or [])
        for key, group in (('amenity', 'room'), ('other', 'nearby'), ('on_request', 'request'))]
    laundry = policies.get('Laundry', '').lower()  # the laundry policy is more complete than the amenity lists
    if 'coin-operated' in laundry:
        sources.append(('building', [{'name': 'Coin Laundry'}]))
    elif 'laundry room' in laundry:
        sources.append(('building', [{'name': 'Guest Laundry Room'}]))

    placed, out = {}, {group: [] for group in groups}
    rank = {'room': 0, 'building': 0, 'nearby': 1, 'request': 2}
    for given, items in sources:
        for item in items:
            known = aliases.get(item['name'].strip().casefold())
            if known and known.get('drop'):
                continue
            name = known['name'] if known else item['name'].strip()
            if given in ('nearby', 'request'):  # where kabin-api says it is: a sister hotel, or ask for it
                group = given
            elif given == 'room':
                group = known['group'] if known and known['group'] in ('room', 'building') else 'room'
            else:
                group = known['group'] if known else 'building'
            if name in placed:
                if rank[group] < rank[placed[name]]:
                    out[placed[name]].remove(name)
                else:
                    continue
            placed[name] = group
            out[group].append(name)
    order = {item['name']: item['order'] for item in aliases.values()}
    return {group: sorted(names, key=lambda n: order.get(n, len(order))) for group, names in out.items() if names}


def shared_facilities(groups, hotel_id, shared, order):
    """Name the sister hotel and the walk for each facility in hotels.toml's [[shared]] this hotel's guests use."""
    out = {group: list(names) for group, names in groups.items()}
    for item in shared:
        minutes = item['walk_minutes'].get(str(hotel_id))
        if minutes is None or any(item['amenity'] in out.get(g, []) for g in ('room', 'building')):
            continue
        for group in ('nearby', 'request'):
            if item['amenity'] in out.get(group, []):
                out[group].remove(item['amenity'])
        out.setdefault('nearby', []).append(f'{item.get("label", item["amenity"])} at {item["at"]}, '
                                            f'a {minutes}-minute walk')
    return {group: out[group] for group in order if out.get(group)}


def extras_text(extras, city):
    items = [f'- {item["text"]}' for item in extras['item'] if city in item.get('cities', [city])]
    return '\n'.join(items) + ('\n\n' + extras['outro'] if extras.get('outro') else '')


def price_section(sample, price_range):
    """The monthly price table and the member saving, or None without a sample."""
    if not sample or not sample.get('months'):
        return None, None
    rows, savings, lows, longer, publics, members = [], [], [], set(), [], []
    for month, row in sorted(sample['months'].items()):
        cells = []
        for label in ('weeknight', 'saturday'):
            night = row.get(label) or {}
            public, member = night.get('public'), night.get('member')
            if night.get('nights', 1) > 1:
                longer.add(night['nights'])
            cells += [yen(round_yen(public)) if public else '-', yen(round_yen(member)) if member else '-']
            if public and member:
                savings.append((public - member) / public)
            if public:
                lows.append(public)
                publics.append(public)
            if member:
                members.append(member)
        label = date.fromisoformat(month + '-01').strftime('%b %Y')
        rows.append(f'| {label} | ' + ' | '.join(cells) + ' |')
    if not lows:
        return None, None
    saving = round(statistics.median(savings) * 100) if savings else None
    lines = [
        f'Cheapest bookable room for 2 guests, one night, as sampled from kabinhotel.com on {sample["sampled"]}. '
        'Weeknight is a Wednesday, Saturday is a Saturday, both on or after the 8th of the month. Prices are per room '
        'per night with consumption tax included; city tax is paid at check-in. Member prices need a free '
        'kabinhotel.com account. "-" means nothing was bookable for 2 that night.'
        + (f' Prices follow the season and demand; the full-year range is {price_range}.' if price_range else ''),
        '',
        '| Month | Weeknight | Weeknight, member | Saturday | Saturday, member |',
        '| --- | ---: | ---: | ---: | ---: |',
        *rows,
    ]
    if longer:
        lines += ['', f'Some nights need a minimum stay; their prices are per night of a {"- or ".join(map(str, sorted(longer)))}'
                      '-night stay.']
    if saving is not None:
        lines += ['', f'Across these nights the member price was typically {saving}% below the public price.']
    summary = {'sampled': sample['sampled'], 'from_public': round_yen(min(publics))}
    if members:
        summary['from_member'] = round_yen(min(members))
    if saving is not None:
        summary['member_saving_percent'] = saving
    return '\n'.join(lines), summary


def common_questions(details, mine, groups, policies, services):
    """Questions guests ask an assistant, answered in one or two sentences from facts already on the page.

    Each answer only states what the data shows, so a missing fact drops its question rather than
    turning into a guess. Cancellation repeats the hotel's own policy wording.
    """
    name = details['name']
    amenities = [n for names in groups.values() for n in names]
    qa = []
    station, hub = mine.get('station'), mine.get('hub')
    if station or hub:
        parts = []
        if station:
            parts.append(f'{name} is {station["walk_minutes"]} minutes on foot from {station["name"]}')
        if hub:
            parts.append(f'about {hub["taxi_minutes"]} minutes by taxi from {hub["name"]}')
        qa.append(('How do I get there?', ', and '.join(parts) + '.'))
    rooms = [r for r in details['rooms'] if r.get('capacity')]
    if rooms:
        largest = max(rooms, key=lambda r: (r['capacity'], r.get('size_sqm') or 0))
        facts = ', '.join(f for f in (f'{largest["size_sqm"]} m²' if largest.get('size_sqm') else None,
                                      f'beds: {largest["bed_type"]}' if largest.get('bed_type') else None) if f)
        qa.append(('How many people can share a room?',
                   f'Up to {largest["capacity"]} guests, in the {largest["name"]}' + (f' ({facts}).' if facts else '.')))
    where = {'room': 'In the room', 'building': 'In the building', 'nearby': 'Nearby', 'request': 'On request'}
    found = [(where[group], [n for n in names if n in ('Kitchenette', 'Stove', 'Cookware', 'Microwave')
                             or 'Wash' in n or 'Laundry' in n]) for group, names in groups.items()]
    found = [f'{label}: {", ".join(names)}.' for label, names in found if names]
    if found:
        qa.append(('Is there a kitchen or a washing machine?', ' '.join(found)))
    for label, word in (('Is there a gym?', 'Gym'), ('Is breakfast available?', 'Breakfast')):
        found = [n for n in amenities if n.startswith(word)]
        if found:
            qa.append((label, 'Yes: ' + '; '.join(found) + '.'))
    qa.append(('How does check-in work?', services['check_in']['summary']))
    booking = services['booking']['summary']
    if details['city'] != 'Kyoto':
        booking = re.sub(r' \(in Kyoto[^)]*\)', '', booking)
    qa.append(('Why book direct rather than through a travel site?', booking))
    cancellation = policies.get('Cancellation')
    if cancellation:
        flexible = re.search(r'Flexible rate:\s*(.+)', cancellation)
        committed = re.search(r'Committed rate[^:]*:\s*(.+)', cancellation)
        answer = ' '.join(f'{label} {m.group(1).strip()}' for label, m in
                          (('Flexible rate:', flexible), ('Committed rate (non-refundable):', committed)) if m)
        if answer:
            qa.append(('Can I cancel for free?', answer))
    return '\n\n'.join(f'**{question}**\n{answer}' for question, answer in qa)


def concept(hotel_id, details, web, generated_at, curated):
    page = SITE + hotel_page_path(details['brand'], details['name'])
    web_path = hotel_page_path(details['brand'], details['name']).replace('/hotel/', '/hotels/', 1)
    areas = [area['area'] for area in web['areas']]
    telephone = phone(details['phone'])
    services = curated['services']
    mine = curated['hotels'].get(str(hotel_id), {})
    reviews = curated['reviews'].get(str(hotel_id))
    policies = {p['name']: p['content'] for p in web.get('policy') or [] if p.get('content')}
    groups = shared_facilities(amenity_groups(web, policies, curated['aliases'], curated['groups']),
                               hotel_id, curated['shared'], curated['groups'])
    prices, price_summary = price_section(curated['prices'].get(str(hotel_id)), details.get('price_range'))
    best_for = [curated['use_cases'][u] for u in mine.get('best_for', [])]

    front = [
        'type: Hotel',
        f'title: {q(details["name"])}',
        f'description: {q(first_sentence(details["description"]))}',
        f'resource: {q(page)}',
        f'brand: {q(details["brand"])}',
        f'city: {q(details["city"])}',
        f'tags: {q([slug(details["brand"]), slug(details["city"])] + [slug(a) for a in areas])}',
    ]
    if mine.get('keywords'):
        front.append(f'keywords: {q(mine["keywords"])}')
    if mine.get('best_for'):
        front.append(f'best_for: {q(mine["best_for"])}')
    for key in ('station', 'hub'):
        if mine.get(key):
            front.append(f'{key}: {q({k: v for k, v in mine[key].items() if k != "replaces_nearest"})}')
    front += [
        f'latitude: {details["latitude"]}',
        f'longitude: {details["longitude"]}',
        f'telephone: {q(telephone)}',
        f'email: {q(details["email"])}',
        f'checkin_time: {q(details["checkin_time"])}',
        f'checkout_time: {q(details["checkout_time"])}',
        f'check_in_method: {q(services["check_in"]["name"])}',
        f'payment_options: {q(["pay now", "pay at the hotel"])}',
    ]
    if details.get('price_range'):
        front.append(f'price_range: {q(details["price_range"])}')
    if price_summary:
        front.append(f'prices: {q(price_summary)}')
    if details.get('star_rating'):
        front.append(f'star_rating: {details["star_rating"]}')
    if reviews:
        scores = {'checked': reviews['checked']}
        for site, out_of in (('google', 5), ('booking', 10)):
            if reviews.get(site):
                key = 'booking_com' if site == 'booking' else site
                scores[key] = {'score': reviews[site]['score'], 'out_of': out_of, 'count': reviews[site]['count']}
        front.append(f'review_scores: {q(scores)}')
    if groups:
        front.append(f'amenities: {q([n for names in groups.values() for n in names])}')
    front += [
        *(['images:', *[f'  - {q(url)}' for url in details['images']]] if details['images'] else []),
        f'generated: {{by: {q(GENERATOR)}, at: {q(generated_at)}}}',
        'sources:',
        f'  - {{id: page, resource: {q(page)}, title: {q(details["name"] + " official page")}}}',
        f'  - {{id: details-api, resource: {q(f"{API}/hotels/{hotel_id}/details/")}}}',
        f'  - {{id: hotel-api, resource: {q(API + web_path)}}}',
    ]

    landmark = one_line(html.unescape(web.get('landmark') or '').replace('\U0001F689', ''))
    location = [f'- **Address:** {address(details)}']
    station, hub = mine.get('station'), mine.get('hub')
    if landmark and not (station and station.get('replaces_nearest')):
        location.append(f'- **Nearest station:** {landmark}')
    if station:
        location.append(f'- **{"Nearest station" if station.get("replaces_nearest") else "Busiest nearby station"}:** '
                        f'{station["name"]}, {station["walk_minutes"]} minutes on foot')
    if hub:
        location.append(f'- **By taxi:** {hub["name"]}, about {hub["taxi_minutes"]} minutes ({hub["km"]} km)')
    location += [f'- **Coordinates:** {details["latitude"]}, {details["longitude"]}', f'- **Map:** {details["maps_url"]}']

    stay = [f'- **Check-in:** from {details["checkin_time"]}, online with {services["check_in"]["name"]}',
            f'- **Check-out:** by {details["checkout_time"]}']
    if web.get('reception_schedule'):
        stay.append(f'- **Reception:** {one_line(web["reception_schedule"])}')
    if details.get('price_range'):
        stay.append(f'- **Price range:** {details["price_range"]} per night, low to high season (indicative)')
    stay += [f'- **Phone:** {telephone}', f'- **Email:** {details["email"]}']

    rooms = []
    for room in details['rooms']:
        facts = [f'{room["size_sqm"]} m²' if room.get('size_sqm') else None,
                 f'up to {room["capacity"]} guests' if room.get('capacity') else None,
                 f'beds: {room["bed_type"]}' if room.get('bed_type') else None]
        line = f'- **{room["name"]}**'
        if any(facts):
            line += ' - ' + ', '.join(f for f in facts if f) + '.'
        if room.get('description'):
            line += ' ' + one_line(room['description'])
        rooms.append(line)

    sections = [f'# {details["name"]}\n\n{paragraphs(details["description"])}']
    if best_for or mine.get('keywords'):
        lines = [f'- {label}' for label in best_for]
        if mine.get('keywords'):
            lines += ['', '**Keywords:** ' + ', '.join(mine['keywords'])]
        sections.append('# Best for\n\n' + '\n'.join(lines).strip('\n'))
    sections += [
        '# Location\n\n' + '\n'.join(location),
        '# Stay Information\n\n' + '\n'.join(stay),
        f'# Check-in with {services["check_in"]["name"].removesuffix(" digital check-in")}\n\n'
        + block(services['check_in']['text']),
        '# Booking direct\n\n' + block(services['booking']['text']) + '\n\n' + block(services['agents']['text']),
    ]
    if prices:
        sections.append('# Prices by month\n\n' + prices)
    sections.append("# Room Types\n\nNames follow Kabin's size/layout coding: the number is the approximate size in "
                    "square meters.\n\n" + '\n'.join(rooms))
    if groups:
        sections.append('# Amenities\n\n' + '\n\n'.join(
            f'## {curated["groups"][group]}\n\n' + '\n'.join(f'- {n}' for n in names) for group, names in groups.items()))
    products = []
    for product in web.get('reservation_products') or []:
        name = re.sub(r'(?i)^late check out$', 'Late Check-Out', product['name'].strip())
        price = float(product.get('price') or 0)
        cost = 'free' if price == 0 else yen(round(price))
        products.append(f'- **{name}** ({cost}): {one_line(product.get("description"))}')
    if products:
        sections.append('# Add-ons and perks when booking direct\n\n' + '\n'.join(products))
    sections.append('# Guest extras\n\n' + extras_text(services['extras'], details['city']))
    if reviews:
        lines = []
        if reviews.get('google'):
            lines.append(f'- **Google:** {reviews["google"]["score"]} out of 5 from {reviews["google"]["count"]:,} reviews')
        if reviews.get('booking'):
            lines.append(f'- **Booking.com:** {reviews["booking"]["score"]} out of 10 from '
                         f'{reviews["booking"]["count"]:,} reviews')
        sections.append(f'# Guest reviews\n\nAs checked on {reviews["checked"]}.\n\n' + '\n'.join(lines))
    sections.append('# Common questions\n\n' + common_questions(details, mine, groups, policies, services))
    shown = [(name, text) for name, text in policies.items() if name != 'Check-in and check-out']
    if shown:
        sections.append('# Policies\n\n' + '\n\n'.join(f'## {name}\n\n{paragraphs(text)}' for name, text in shown))
    for area in web['areas']:
        sections.append(f'# Neighborhood - {area["area"]}\n\n{paragraphs(area["description"])}')
    return lf('---\n' + '\n'.join(front) + '\n---\n\n' + '\n\n'.join(sections) + '\n')


def entry(title, link, city, description, keywords=()):
    line = f'* [{title}]({link}) - {city}. {description}'
    return line + (f' Keywords: {", ".join(keywords)}.' if keywords else '')


ROOT_INTRO = """# Kabin Hotels Knowledge Bundle

An Open Knowledge Format (OKF) v0.2 bundle describing the hotels sold on [kabinhotel.com](https://kabinhotel.com) under the Kabin, ORI and Wayfarer brands, in Kyoto, Osaka and Tokyo. Each hotel is one concept document: location, rooms with sizes, guest numbers and beds, amenities, check-in, prices by month, reviews, policies and the neighborhood. `scripts/generate_bundle.py` generates it from kabin-api's public endpoints (the record each kabinhotel.com hotel page renders) and the curated files in `data/`.

This bundle is designed to be consumed as a whole: clone the repository or download it as a zip. When fetching individual files over HTTP, use the raw base URL `https://raw.githubusercontent.com/Wayfarer-Group/kabin-hotels-knowledge/main/` followed by the concept path (e.g. `kabin-okf/kabin/koji.md`).

Each concept's `generated.at` is when its content last changed. Room types, prices and amenities change; confirm current details and book at [kabinhotel.com](https://kabinhotel.com)."""

ROOT_NOTES = """# Notes

- The price range on each hotel is the full-year range from low to high season. Each hotel's "Prices by month" table shows the cheapest bookable room for 2 on a weeknight and a Saturday in every month of the coming year, public and member prices, sampled weekly from kabinhotel.com. Neither is live availability.
- Room type names (e.g. `Studio 25Q`, `Residence 40D`) use Kabin's size/layout codes; the number is the approximate room size in square meters."""


def build(get, existing, now, curated=None):
    """The whole bundle as {path relative to kabin-okf/: text}. `existing` is the bundle on disk; `curated` is
    load_curated() (read from data/ when not given)."""
    curated = curated if curated is not None else load_curated()
    brands = []
    for brand in get('/checkout/brand-guide/')['brands']:
        hotels = [h for h in brand['hotels'] if h['id'] not in NOT_WEB_SOLD]
        if hotels:
            brands.append((brand, hotels))
    if not brands:
        sys.exit('The brand guide lists no hotels; refusing to empty the bundle.')

    files, root_sections, by_use = {}, [], {u: [] for u in curated['use_cases']}
    for brand, hotels in brands:
        lines = []
        for hotel in hotels:
            details = get(f'/hotels/{hotel["id"]}/details/')
            missing = [field for field in REQUIRED if details.get(field) is None or details.get(field) in ('', [], {})]
            if missing:
                sys.exit(f'Hotel {hotel["id"]}: kabin-api returned no {", ".join(missing)}.')
            if slug(details['brand']) != brand['slug']:
                sys.exit(f'Hotel {hotel["id"]} is {details["brand"]} in its details but under {brand["slug"]} in the guide.')
            page_path = hotel_page_path(details['brand'], details['name'])
            segments = page_path.strip('/').split('/')[1:]
            if len(segments) != 2 or not all(re.fullmatch(r'[a-z0-9-]+', s) for s in segments):
                sys.exit(f'Hotel {hotel["id"]}: {page_path} is not a safe path.')
            web = get(page_path.replace('/hotel/', '/hotels/', 1))
            if web.get('id') != hotel['id']:
                sys.exit(f'{page_path} serves hotel {web.get("id")}, not {hotel["id"]}.')
            path = f'{segments[0]}/{segments[1]}.md'  # unique: one slug serves one hotel id, checked above
            files[path] = concept(hotel['id'], details, web, now, curated)
            old = existing.get(path, '')
            kept = re.search(r'^generated: \{by: .*, at: "(.+)"\}$', old, re.M)
            if kept and concept(hotel['id'], details, web, kept[1], curated) == old:
                files[path] = old
            summary = first_sentence(details['description'])
            mine = curated['hotels'].get(str(hotel['id']), {})
            lines.append((details['name'], path, details['city'], summary, mine.get('keywords', [])))
            for use in mine.get('best_for', []):
                by_use[use].append((details['name'], path, details['city']))
        files[f'{brand["slug"]}/index.md'] = lf(
            f'# {brand["name"]} Properties\n\n{brand["description"]}\n\n# Hotels\n\n'
            + '\n'.join(entry(name, path.split('/')[1], city, s, k) for name, path, city, s, k in lines) + '\n')
        root_sections.append(f'## {brand["name"]}\n\n{brand["description"]}\n\n'
                             + '\n'.join(entry(name, path, city, s, k) for name, path, city, s, k in lines))

    services = curated['services']
    every_hotel = ('# At every hotel\n\n'
                   f'- **Check-in:** {services["check_in"]["name"]}. {services["check_in"]["summary"]}\n'
                   f'- **Booking:** {services["booking"]["summary"]}\n'
                   f'- **Extras:** {services["extras"]["summary"]}')
    uses = [f'## {curated["use_cases"][use]}\n\n' + '\n'.join(f'* [{n}]({p}) - {c}' for n, p, c in found)
            for use, found in by_use.items() if found]
    files['index.md'] = lf('---\nokf_version: "0.2"\n---\n\n' + ROOT_INTRO
                           + '\n\n# For AI agents\n\n' + block(services['agents']['text'])
                           + '\n\n' + every_hotel
                           + ('\n\n# Find a hotel by use case\n\n' + '\n\n'.join(uses) if uses else '')
                           + '\n\n# Properties\n\n' + '\n\n'.join(root_sections) + '\n\n' + ROOT_NOTES + '\n')
    files['log.md'] = log(existing, files, now[:10])
    return files


def log(existing, files, day):
    def title(text, path):
        found = re.search(r'^title: (.+)$', text, re.M)
        return json.loads(found[1]) if found and found[1].startswith('"') else found[1] if found else path

    concepts = lambda paths: sorted(p for p in paths if '/' in p and not p.endswith('/index.md'))
    added = [p for p in concepts(files) if p not in existing]
    updated = [p for p in concepts(files) if p in existing and existing[p] != files[p]]
    removed = [p for p in concepts(existing) if p not in files]
    bullets = ([f'* **Added**: [{title(files[p], p)}](/{p})' for p in added]
               + [f'* **Updated**: [{title(files[p], p)}](/{p})' for p in updated]
               + [f'* **Removed**: {title(existing[p], p)} (`{p}`)' for p in removed])
    old = existing.get('log.md', '')
    if not bullets:
        return old
    first_day = re.search(r'^## ', old, re.M)
    cut = first_day.start() if first_day else len(old)
    header, history = old[:cut].strip() or '# Bundle Update Log', old[cut:].strip('\n')
    today = f'## {day}\n'
    if history.startswith(today):
        entry = today + '\n'.join(bullets) + '\n' + history[len(today):]
    else:
        entry = today + '\n'.join(bullets) + ('\n\n' + history if history else '')
    return f'{header}\n\n{entry}\n'


def read(root):
    return {p.relative_to(root).as_posix(): p.read_text(encoding='utf-8') for p in sorted(root.rglob('*.md'))}


def write(root, files, allow_removals=False):
    stale = [path for path in read(root) if path not in files]
    if stale and not allow_removals:
        sys.exit('This run would remove ' + ', '.join(stale) + '. If the hotels really left the brand guide, '
                 're-run with --allow-removals; otherwise the API answered short, so try again later.')
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding='utf-8')
    for path in stale:
        (root / path).unlink()


def main():
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    existing = read(BUNDLE)
    files = build(get_json, existing, now)
    write(BUNDLE, files, allow_removals='--allow-removals' in sys.argv[1:])
    changed = sorted(p for p in files.keys() | existing.keys() if files.get(p) != existing.get(p))
    print('\n'.join(f'changed: kabin-okf/{p}' for p in changed) if changed else 'No change.')


if __name__ == '__main__':
    main()
