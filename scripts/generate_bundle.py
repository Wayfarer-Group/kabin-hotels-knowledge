"""Regenerates the kabin-okf/ bundle (OKF v0.2) from kabin-api's public endpoints.

Run from anywhere: python3 scripts/generate_bundle.py [--allow-removals]
Stdlib only. Re-running with no API change leaves the bundle byte-identical: a concept's
generated.at moves only when its content does, and log.md gains an entry only when a file changes.
"""

import html
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = 'https://api.kabinhotel.xyz'
SITE = 'https://kabinhotel.com'
GENERATOR = 'process:generate-bundle'
BUNDLE = Path(__file__).resolve().parent.parent / 'kabin-okf'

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


def concept(hotel_id, details, web, generated_at):
    page = SITE + hotel_page_path(details['brand'], details['name'])
    web_path = hotel_page_path(details['brand'], details['name']).replace('/hotel/', '/hotels/', 1)
    areas = [area['area'] for area in web['areas']]
    telephone = phone(details['phone'])
    on_request = [a['name'] for a in web['reservation_amenities']['on_request']]
    amenities = [a['name'] for a in web['amenities'] if a['name'] not in on_request]
    nearby = [a['name'] for a in web['reservation_amenities']['other']]

    front = [
        'type: Hotel',
        f'title: {q(details["name"])}',
        f'description: {q(first_sentence(details["description"]))}',
        f'resource: {q(page)}',
        f'brand: {q(details["brand"])}',
        f'city: {q(details["city"])}',
        f'tags: {q([slug(details["brand"]), slug(details["city"])] + [slug(a) for a in areas])}',
        f'latitude: {details["latitude"]}',
        f'longitude: {details["longitude"]}',
        f'telephone: {q(telephone)}',
        f'email: {q(details["email"])}',
        f'checkin_time: {q(details["checkin_time"])}',
        f'checkout_time: {q(details["checkout_time"])}',
    ]
    if details.get('price_range'):
        front.append(f'price_range: {q(details["price_range"])}')
    if details.get('star_rating'):
        front.append(f'star_rating: {details["star_rating"]}')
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
    if landmark:
        location.append(f'- **Nearest station:** {landmark}')
    location += [f'- **Coordinates:** {details["latitude"]}, {details["longitude"]}', f'- **Map:** {details["maps_url"]}']

    stay = [f'- **Check-in:** from {details["checkin_time"]}', f'- **Check-out:** by {details["checkout_time"]}']
    if web.get('reception_schedule'):
        stay.append(f'- **Reception:** {one_line(web["reception_schedule"])}')
    if details.get('price_range'):
        stay.append(f'- **Price range:** {details["price_range"]} per night (indicative)')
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

    sections = [
        f'# {details["name"]}\n\n{paragraphs(details["description"])}',
        '# Location\n\n' + '\n'.join(location),
        '# Stay Information\n\n' + '\n'.join(stay),
        "# Room Types\n\nNames follow Kabin's size/layout coding: the number is the approximate size in square meters.\n\n"
        + '\n'.join(rooms),
    ]
    for heading, names in (('Amenities', amenities), ('Shared facilities nearby', nearby), ('On request', on_request)):
        if names:
            sections.append(f'# {heading}\n\n' + '\n'.join(f'- {n}' for n in names))
    for area in web['areas']:
        sections.append(f'# Neighborhood - {area["area"]}\n\n{paragraphs(area["description"])}')
    return lf('---\n' + '\n'.join(front) + '\n---\n\n' + '\n\n'.join(sections) + '\n')


def entry(title, link, city, description):
    return f'* [{title}]({link}) - {city}. {description}'


ROOT_INTRO = """# Kabin Hotels Knowledge Bundle

An Open Knowledge Format (OKF) v0.2 bundle describing the hotels sold on [kabinhotel.com](https://kabinhotel.com) under the Kabin, ORI and Wayfarer brands. Each hotel is one concept document. `scripts/generate_bundle.py` generates it from kabin-api's public endpoints, including the hotel record the kabinhotel.com hotel pages render.

This bundle is designed to be consumed as a whole: clone the repository or download it as a zip. When fetching individual files over HTTP, use the raw base URL `https://raw.githubusercontent.com/Wayfarer-Group/kabin-hotels-knowledge/main/` followed by the concept path (e.g. `kabin-okf/kabin/koji.md`).

Each concept's `generated.at` is when its content last changed. Room types, prices and amenities change; confirm current details and book at [kabinhotel.com](https://kabinhotel.com)."""

ROOT_NOTES = """# Notes

- Prices are indicative nightly ranges from the public site, not live availability.
- Room type names (e.g. `Studio 25Q`, `Residence 40D`) use Kabin's size/layout codes; the number is the approximate room size in square meters."""


def build(get, existing, now):
    """The whole bundle as {path relative to kabin-okf/: text}. `existing` is the bundle on disk."""
    brands = []
    for brand in get('/checkout/brand-guide/')['brands']:
        hotels = [h for h in brand['hotels'] if h['id'] not in NOT_WEB_SOLD]
        if hotels:
            brands.append((brand, hotels))
    if not brands:
        sys.exit('The brand guide lists no hotels; refusing to empty the bundle.')

    files, root_sections = {}, []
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
            files[path] = concept(hotel['id'], details, web, now)
            old = existing.get(path, '')
            kept = re.search(r'^generated: \{by: .*, at: "(.+)"\}$', old, re.M)
            if kept and concept(hotel['id'], details, web, kept[1]) == old:
                files[path] = old
            summary = first_sentence(details['description'])
            lines.append((details['name'], path, details['city'], summary))
        files[f'{brand["slug"]}/index.md'] = lf(
            f'# {brand["name"]} Properties\n\n{brand["description"]}\n\n# Hotels\n\n'
            + '\n'.join(entry(name, path.split('/')[1], city, s) for name, path, city, s in lines) + '\n')
        root_sections.append(f'## {brand["name"]}\n\n{brand["description"]}\n\n'
                             + '\n'.join(entry(name, path, city, s) for name, path, city, s in lines))

    files['index.md'] = lf('---\nokf_version: "0.2"\n---\n\n' + ROOT_INTRO + '\n\n# Properties\n\n'
                         + '\n\n'.join(root_sections) + '\n\n' + ROOT_NOTES + '\n')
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
