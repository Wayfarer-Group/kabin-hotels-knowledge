"""Samples kabinhotel.com's own prices for the next 12 months into data/prices.json.

Run from anywhere: python3 scripts/sample_prices.py [hotel id ...]   (no ids: every hotel)
Stdlib only. For each hotel and month it asks kabin-api (the same rooms search kabinhotel.com and Varco use)
for one weeknight (a Wednesday) and one Saturday night, 2 adults, and keeps the cheapest available room's
public and member prices. A hotel with a minimum stay answers a one-night search with no rooms, so an empty
answer is retried as a stay of up to MAX_NIGHTS nights and the price kept is per night of that stay. Tax-inclusive per room per night; city tax is collected at check-in and not
included. A hotel whose search fails keeps its previous sample, so one bad answer never wipes prices.
"""

import json
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_bundle as gb  # noqa: E402

PRICES = Path(__file__).resolve().parent.parent / 'data' / 'prices.json'
MONTHS = 12
MAX_NIGHTS = 3
PAUSE = 0.3  # seconds between searches, to stay gentle on the production API


def post_json(path, body):
    request = urllib.request.Request(gb.API + path, data=json.dumps(body).encode(), method='POST', headers={
        'Content-Type': 'application/json', 'Accept': 'application/json', 'Accept-Language': 'en'})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def sample_nights(today):
    """{month 'YYYY-MM': {'weeknight': date, 'saturday': date}}: the first Wednesday and Saturday on or after
    the 8th, skipping nights less than 2 days away (the current month falls back to the next ones)."""
    nights, year, month = {}, today.year, today.month
    for _ in range(MONTHS):
        start = date(year, month, 8)
        picks = {}
        for label, weekday in (('weeknight', 2), ('saturday', 5)):
            night = start + timedelta(days=(weekday - start.weekday()) % 7)
            while night < today + timedelta(days=2):
                night += timedelta(days=7)
            if night.month == month:
                picks[label] = night
        if picks:
            nights[f'{year:04d}-{month:02d}'] = picks
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return nights


def cheapest(result):
    """(public, member) yen for the cheapest available room, or None when nothing is bookable."""
    best = None
    for entry in result.get('rooms') or []:
        room, rates = entry['room'], entry.get('rates') or {}
        if room.get('available_room_count', 0) < 1 or room.get('total_capacity', 0) < 2:
            continue
        regular = [r['price']['gross_value'] for r in rates.get('regular') or []]
        member = [r['price']['gross_value'] for r in rates.get('member') or []]
        if not regular:
            continue
        offer = (round(min(regular)), round(min(member)) if member else None)
        if best is None or offer[0] < best[0]:
            best = offer
    return best


def search(post, hotel_id, night):
    """(public, member, nights) per night for the shortest bookable stay from `night`, or Nones."""
    for nights in range(1, MAX_NIGHTS + 1):
        result = post('/checkout/rooms/', {'hotel_id': hotel_id, 'check_in': night.isoformat(),
                                           'check_out': (night + timedelta(days=nights)).isoformat(),
                                           'adults': 2, 'children': 0, 'infants': 0})
        time.sleep(PAUSE)
        if not result.get('rooms'):
            continue  # nothing at all: a minimum stay, or closed; try a longer stay
        found = cheapest(result)
        if found is None:
            return None, None, nights  # rooms exist but none bookable for 2: sold out
        return round(found[0] / nights), round(found[1] / nights) if found[1] else None, nights
    return None, None, None


def sample_hotel(hotel_id, nights, post):
    months = {}
    for month, picks in nights.items():
        row = {}
        for label, night in picks.items():
            public, member, stay = search(post, hotel_id, night)
            row[label] = {'night': night.isoformat(), 'public': public, 'member': member}
            if stay and stay > 1:
                row[label]['nights'] = stay
        months[month] = row
    return months


def main(post=post_json, get=gb.get_json):
    today = datetime.now(timezone.utc).astimezone(gb.JST).date()
    old = json.loads(PRICES.read_text(encoding='utf-8')) if PRICES.exists() else {'hotels': {}}
    hotels = dict(old.get('hotels', {}))
    nights = sample_nights(today)
    failed, only = [], {int(a) for a in sys.argv[1:]}
    for brand in get('/checkout/brand-guide/')['brands']:
        for hotel in brand['hotels']:
            if hotel['id'] in gb.NOT_WEB_SOLD or (only and hotel['id'] not in only):
                continue
            try:
                hotels[str(hotel['id'])] = {'sampled': today.isoformat(),
                                            'months': sample_hotel(hotel['id'], nights, post)}
            except Exception as error:  # keep the previous sample for this hotel
                failed.append(f'{hotel["id"]}: {error!r}')
    PRICES.parent.mkdir(parents=True, exist_ok=True)
    PRICES.write_text(json.dumps({'hotels': hotels}, ensure_ascii=False, indent=1, sort_keys=True) + '\n',
                      encoding='utf-8')
    print('\n'.join(f'kept the previous sample for hotel {f}' for f in failed) or 'All hotels sampled.')


if __name__ == '__main__':
    main()
