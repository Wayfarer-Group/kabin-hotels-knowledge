"""Tests for scripts/generate_bundle.py. How to run them: README.md, "Regenerating"."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / 'tests' / 'fixtures'
sys.path.insert(0, str(ROOT / 'scripts'))

import generate_bundle as gb  # noqa: E402

# The curated files in data/, with a fixed price sample so the tests do not follow the weekly refresh.
CURATED = gb.load_curated(gb.DATA, prices=FIXTURES / 'prices.json')


def build(get, existing, now, curated=CURATED):
    return gb.build(get, existing, now, curated)

NOW = '2026-12-05T02:00:00Z'
LATER = '2026-12-06T02:00:00Z'


def fixture_get(path):
    """Serves the API paths the generator asks for from tests/fixtures."""
    if path == '/checkout/brand-guide/':
        name = 'brand-guide'
    elif path.startswith('/hotels/') and path.endswith('/details/'):
        name = f'details-{path.split("/")[2]}'
    else:
        slug = {'/hotels/kabin/koji/': 26, '/hotels/kabin/shiro/': 42, '/hotels/kabin/taka/': 28,
                '/hotels/ori/ikebukuro/': 41}[path]
        name = f'hotel-{slug}'
    return json.loads((FIXTURES / f'{name}.json').read_text())


def patched(**changes):
    """fixture_get with some response fields replaced: changes maps an API path to {field: value}."""
    def get(path):
        data = fixture_get(path)
        data.update(changes.get(path, {}))
        return data
    return get


def split(text):
    _, front, body = text.split('---\n', 2)
    return yaml.safe_load(front), body


class TestHotelPagePath(unittest.TestCase):
    def test_brand_removed_and_spaces_hyphenated(self):
        self.assertEqual(gb.hotel_page_path('Wayfarer', 'WAYFARER Kyoto Shijo'), '/hotel/wayfarer/kyoto-shijo/')

    def test_shiro_special_case(self):
        self.assertEqual(gb.hotel_page_path('Kabin', 'KABIN Shiro, Regale Collection'), '/hotel/kabin/shiro/')


class TestPhone(unittest.TestCase):
    def test_forms_kabin_api_holds(self):
        self.assertEqual(gb.phone('+819063531868'), '+819063531868')
        self.assertEqual(gb.phone('090-7505-5099'), '+819075055099')
        self.assertEqual(gb.phone('+8107035355013'), '+817035355013')

    def test_foreign_number_left_alone(self):
        self.assertEqual(gb.phone('+1 415-555-0100'), '+14155550100')
        self.assertEqual(gb.phone('+82 2-123-4567'), '+8221234567')

    def test_raw_ikebukuro_value(self):
        self.assertEqual(gb.phone('+81 070 3535 5013'), '+817035355013')
        self.assertEqual(gb.phone(' +819063531868'), '+819063531868')


class TestText(unittest.TestCase):
    def test_first_sentence(self):
        self.assertEqual(gb.first_sentence('Wow! Next.'), 'Wow!')
        self.assertEqual(gb.first_sentence('Is it 3.5 km away? Yes.'), 'Is it 3.5 km away?')
        self.assertEqual(gb.first_sentence('  Lead. Tail.'), 'Lead.')

    def test_paragraphs(self):
        self.assertEqual(gb.paragraphs('a\r\n\r\nb\r\nc'), 'a\n\nb\nc')


class TestBuild(unittest.TestCase):
    def setUp(self):
        self.files = build(fixture_get, {}, NOW)

    def test_lists_only_web_sold_hotels(self):
        concepts = sorted(p for p in self.files if not p.endswith(('index.md', 'log.md')))
        self.assertEqual(concepts, ['kabin/koji.md', 'kabin/shiro.md', 'kabin/taka.md', 'ori/ikebukuro.md'])

    def test_brand_without_hotels_gets_no_index(self):
        self.assertNotIn('wayfarer/index.md', self.files)
        self.assertNotIn('## Wayfarer', self.files['index.md'])

    def test_concept_frontmatter(self):
        front, _ = split(self.files['kabin/koji.md'])
        self.assertEqual(front['type'], 'Hotel')
        self.assertEqual(front['title'], 'KABIN Koji')
        self.assertEqual(front['description'], 'Kabin Koji is a short walk from downtown Kyoto.')
        self.assertEqual(front['resource'], 'https://kabinhotel.com/hotel/kabin/koji/')
        self.assertEqual(front['brand'], 'Kabin')
        self.assertEqual(front['city'], 'Kyoto')
        self.assertEqual(front['tags'], ['kabin', 'kyoto', 'kawaramachi'])
        self.assertEqual(front['telephone'], '+819063531868')
        self.assertEqual(front['email'], 'koji@kabinhotel.com')
        self.assertEqual((front['latitude'], front['longitude']), (35.00035969206387, 135.7647633402488))
        self.assertEqual((front['checkin_time'], front['checkout_time']), ('15:00', '11:00'))
        self.assertEqual(front['price_range'], '¥8,000 - ¥40,000')
        self.assertEqual(front['star_rating'], 3)
        self.assertEqual(front['images'][0], 'https://du9oqmc7krhwc.cloudfront.net/hotels/remastered-4226.jpeg')
        self.assertEqual(len(front['images']), 6)
        self.assertEqual(front['generated'], {'by': 'process:generate-bundle', 'at': NOW})
        self.assertEqual([s['resource'] for s in front['sources']], [
            'https://kabinhotel.com/hotel/kabin/koji/',
            'https://api.kabinhotel.xyz/hotels/26/details/',
            'https://api.kabinhotel.xyz/hotels/kabin/koji/',
        ])

    def test_missing_rating_and_price_are_omitted(self):
        front, body = split(self.files['kabin/shiro.md'])
        self.assertNotIn('star_rating', front)
        self.assertNotIn('price_range', front)
        self.assertNotIn('Price range', body)
        self.assertEqual(front['resource'], 'https://kabinhotel.com/hotel/kabin/shiro/')

    def test_domestic_phone_becomes_international(self):
        front, body = split(self.files['kabin/shiro.md'])  # kabin-api holds Shiro's as 090-7505-5099
        self.assertEqual(front['telephone'], '+819075055099')
        self.assertIn('- **Phone:** +819075055099\n', body)

    def test_trunk_zero_after_country_code_is_dropped(self):
        front, _ = split(self.files['ori/ikebukuro.md'])  # kabin-api holds +8107035355013
        self.assertEqual(front['telephone'], '+817035355013')

    def test_location_and_stay_body(self):
        _, body = split(self.files['kabin/koji.md'])
        self.assertIn('- **Address:** 152 Sujiyacho, Shimogyo Ward, Kyoto, 600-8061, Japan\n', body)
        self.assertIn('- **Nearest station:** Kyoto-Kawaramachi Station (Hankyu), 6 minutes on foot\n', body)
        self.assertIn('- **Reception:** 1 PM to 10 PM\n', body)
        self.assertIn('- **Price range:** ¥8,000 - ¥40,000 per night, low to high season (indicative)\n', body)
        self.assertIn('- **Check-in:** from 15:00, online with Valpas digital check-in\n', body)
        self.assertIn('# Neighborhood - Kawaramachi\n', body)

    def test_address_without_street_or_with_city_already_in_it(self):
        _, taka = split(self.files['kabin/taka.md'])
        self.assertIn('- **Address:** Kyoto, 600-8055, Japan\n', taka)
        _, ikebukuro = split(self.files['ori/ikebukuro.md'])
        self.assertIn('- **Address:** 1 Chome-12-7 Minamiikebukuro, Toshima City, Tokyo, 171-0022, Japan\n', ikebukuro)

    def test_rooms_carry_size_guests_and_beds(self):
        _, body = split(self.files['kabin/koji.md'])
        self.assertIn('- **Essential 20Q** - 20 m², up to 2 guests, beds: Queen. A room for two travelers', body)

    def test_amenities_grouped_renamed_and_not_repeated(self):
        front, koji = split(self.files['kabin/koji.md'])
        self.assertIn('## In the room\n\n- Free Wi-Fi\n- Air Conditioning\n', koji)
        self.assertIn('## At the hotel\n\n- Coin Laundry\n- Workspace\n', koji)  # Coin Laundry from the laundry policy
        self.assertIn('## Shared facilities at nearby sister hotels\n\n- Self-Service Luggage Storage\n', koji)
        self.assertIn('## On request\n\n- Safe\n- Humidifier\n', koji)
        self.assertIn('Free Wi-Fi', front['amenities'])
        _, shiro = split(self.files['kabin/shiro.md'])
        on_site = shiro.split('# Amenities\n')[1].split('## On request')[0]
        self.assertNotIn('Baby Cot', on_site)  # on the hotel page's list, but kabin-api files it as on request
        self.assertIn('- Baby Cot\n', shiro.split('## On request\n')[1])
        self.assertEqual(on_site.count('- Free Wi-Fi\n'), 1)  # "Free Wi-Fi" and "Wi-Fi" are one amenity
        self.assertNotIn('Online Check-In', shiro.split('# Amenities\n')[1])  # check-in has its own section

    def test_amenity_spellings_and_order_are_the_same_everywhere(self):
        get = patched(**{'/hotels/kabin/koji/': {
            'amenities': [{'name': 'Workspace'}],
            'reservation_amenities': {'amenity': [{'name': 'Toiletries'}, {'name': 'Connect to Wi-Fi'}],
                                      'other': [], 'on_request': [{'name': 'Ironing Set'}, {'name': 'Baby Bed'}]}}})
        _, body = split(build(get, {}, NOW)['kabin/koji.md'])
        self.assertIn('## In the room\n\n- Free Wi-Fi\n- Toiletries\n', body)
        self.assertIn('## On request\n\n- Iron & Ironing Board\n- Baby Cot\n', body)

    def test_unknown_amenity_passes_through(self):
        get = patched(**{'/hotels/kabin/koji/': {'amenities': [{'name': 'Sauna'}]}})
        self.assertIn('- Sauna\n', split(build(get, {}, NOW)['kabin/koji.md'])[1].split('## At the hotel')[1])

    def test_keywords_use_cases_and_services(self):
        front, body = split(self.files['kabin/koji.md'])
        self.assertIn('remote-work', front['best_for'])
        self.assertIn('Koji Studio', front['keywords'])
        self.assertEqual(front['check_in_method'], 'Valpas digital check-in')
        self.assertEqual(front['payment_options'], ['pay now', 'pay at the hotel'])
        self.assertIn('# Best for\n\n- Solo travelers\n', body)
        for heading in ('# Check-in with Valpas\n', '# Booking direct\n', '# Guest extras\n', '# Policies\n',
                        '## Cancellation\n', '# Add-ons and perks when booking direct\n'):
            self.assertIn(heading, body)
        self.assertIn('Varco', body)
        self.assertIn('- **Early Check-In** (¥1,500): ', body)

    def test_hotel_without_curated_entry_is_still_published(self):
        curated = dict(CURATED, hotels={}, reviews={}, prices={})
        front, body = split(build(fixture_get, {}, NOW, curated)['kabin/koji.md'])
        for absent in ('keywords', 'best_for', 'review_scores', 'prices'):
            self.assertNotIn(absent, front)
        for absent in ('# Best for', '# Guest reviews', '# Prices by month'):
            self.assertNotIn(absent, body)
        self.assertIn('# Check-in with Valpas', body)

    def test_unknown_use_case_stops_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            for name in ('services.toml', 'amenities.toml', 'reviews.toml'):
                (data / name).write_text((gb.DATA / name).read_text(encoding='utf-8'), encoding='utf-8')
            (data / 'hotels.toml').write_text('[use_cases]\nsolo = "Solo"\n[hotels.26]\nbest_for = ["spa"]\n')
            with self.assertRaises(SystemExit):
                gb.load_curated(data)

    def test_review_scores(self):
        front, body = split(self.files['kabin/koji.md'])
        self.assertEqual(front['review_scores']['google']['out_of'], 5)
        self.assertEqual(front['review_scores']['booking_com']['out_of'], 10)
        self.assertIn('# Guest reviews\n\nAs checked on ', body)
        self.assertNotIn('booking.com/hotel', body)  # scores only; booking links go to kabinhotel.com

    def test_price_table(self):
        front, body = split(self.files['kabin/koji.md'])
        self.assertEqual(front['prices'], {'sampled': '2026-12-14', 'from_public': 15300, 'from_member': 9400,
                                           'member_saving_percent': 39})
        self.assertIn('| Jan 2027 | ¥15,300 | ¥9,400 | ¥20,000 | ¥12,000 |\n', body)
        self.assertIn('| Feb 2027 | - | - | ¥18,000 | - |\n', body)
        self.assertIn('the member price was typically 39% below the public price', body)
        self.assertNotIn('# Prices by month', split(self.files['kabin/taka.md'])[1])  # no sample for Taka

    def test_root_index_for_agents_and_use_cases(self):
        root = self.files['index.md']
        self.assertIn('# For AI agents\n\n**Live prices and booking:**', root)
        self.assertIn('# At every hotel\n\n- **Check-in:** Valpas digital check-in.', root)
        self.assertIn('## Solo travelers\n\n* [KABIN Koji](kabin/koji.md) - Kyoto\n', root)
        self.assertNotIn('## Gym\n\n\n', root)

    def test_indexes_link_every_concept(self):
        root = self.files['index.md']
        front, _ = split(root)
        self.assertEqual(front, {'okf_version': '0.2'})
        self.assertIn('* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka. ', root)
        self.assertIn('* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo. ', root)
        self.assertIn('* [KABIN Koji](koji.md) - Kyoto. Kabin Koji is a short walk from downtown Kyoto. Keywords: ',
                      self.files['kabin/index.md'])

    def test_rerun_with_no_api_change_is_identical(self):
        again = build(fixture_get, self.files, LATER)
        self.assertEqual(again, self.files)

    def test_changed_concept_gets_new_timestamp_and_log_entry(self):
        def changed_get(path):
            data = fixture_get(path)
            if path == '/hotels/26/details/':
                data['checkout_time'] = '10:00'
            return data

        again = build(changed_get, self.files, LATER)
        self.assertEqual(split(again['kabin/koji.md'])[0]['generated']['at'], LATER)
        self.assertEqual(split(again['kabin/taka.md'])[0]['generated']['at'], NOW)
        self.assertIn('## 2026-12-06\n* **Updated**: [KABIN Koji](/kabin/koji.md)\n', again['log.md'])

    def test_log_keeps_history_and_records_removals(self):
        existing = dict(self.files, **{'log.md': '# Bundle Update Log\n\n## 2026-06-17\n* **Initialization**: old.\n',
                                       'wayfarer/shin.md': '---\ntype: Hotel\ntitle: WAYFARER Shin\n---\n'})
        again = build(fixture_get, existing, LATER)
        self.assertNotIn('wayfarer/shin.md', again)
        self.assertEqual(again['log.md'], '# Bundle Update Log\n\n## 2026-12-06\n'
                         '* **Removed**: WAYFARER Shin (`wayfarer/shin.md`)\n\n'
                         '## 2026-06-17\n* **Initialization**: old.\n')

    def test_every_concept_is_conformant_yaml(self):
        for path, text in self.files.items():
            if path.endswith(('index.md', 'log.md')):
                continue
            front, _ = split(text)
            self.assertTrue(front['type'], path)
            self.assertIsInstance(front['telephone'], str, path)

    def test_first_run_log_lists_added_concepts_in_order(self):
        self.assertTrue(self.files['log.md'].startswith(
            '# Bundle Update Log\n\n## 2026-12-05\n* **Added**: [KABIN Koji](/kabin/koji.md)\n'
            '* **Added**: [KABIN Shiro, Regale Collection](/kabin/shiro.md)\n'))
        self.assertTrue(self.files['log.md'].endswith('/ori/ikebukuro.md)\n'))

    def test_second_run_same_day_merges_under_one_heading(self):
        for start in (None, '', '# Bundle Update Log\n', '# Bundle Update Log\n\n## 2026-06-17\n* **Initialization**: old.\n'):
            existing = {p: t for p, t in self.files.items() if p != 'kabin/taka.md'}
            if start is None:
                del existing['log.md']
            else:
                existing['log.md'] = start
            first = build(fixture_get, dict(existing, **{'wayfarer/shin.md': '---\ntype: Hotel\ntitle: WAYFARER Shin\n---\n'}), LATER)
            second = build(fixture_get, dict(first, **{'ori/kyoto.md': '---\ntype: Hotel\ntitle: ORI Kyoto\n---\n'}), LATER)
            self.assertNotIn('\n\n\n', first['log.md'], start)
            log = second['log.md']
            self.assertEqual(log.count('## 2026-12-06'), 1, start)
            self.assertTrue(log.startswith('# Bundle Update Log\n\n## 2026-12-06\n* **Removed**: ORI Kyoto (`ori/kyoto.md`)\n'
                                           '* **Added**: [KABIN Taka](/kabin/taka.md)\n'
                                           '* **Removed**: WAYFARER Shin (`wayfarer/shin.md`)\n'), start)
            self.assertNotIn('\n\n\n', log, start)
            self.assertTrue(log.endswith('\n') and not log.endswith('\n\n'), start)
            if start and '2026-06-17' in start:
                self.assertTrue(log.endswith('\n\n## 2026-06-17\n* **Initialization**: old.\n'))

    def test_index_only_change_is_not_logged(self):
        guide = fixture_get('/checkout/brand-guide/')
        guide['brands'][1]['description'] = 'Changed.'
        again = build(patched(**{'/checkout/brand-guide/': guide}), self.files, LATER)
        self.assertNotEqual(again['kabin/index.md'], self.files['kabin/index.md'])
        self.assertEqual(again['log.md'], self.files['log.md'])

    def test_shared_facilities_named_with_walk(self):
        koji, taka = self.files['kabin/koji.md'], self.files['kabin/taka.md']
        self.assertIn('- Gym at KABIN Taka, a 2-minute walk\n', koji)
        self.assertIn('- Breakfast (GRZE) at KABIN Kyoto, a 1-minute walk\n', koji)
        self.assertNotIn('\n- Gym\n', koji)                       # kabin-api's bare name is replaced
        self.assertNotIn('Gym at', taka)                             # the gym is on site at Taka
        self.assertIn('- **Nearest station:** Kyoto-Kawaramachi Station (Hankyu), 6 minutes on foot\n', koji)
        self.assertEqual(koji.count('Nearest station'), 1)
        self.assertIn('- **By taxi:** Kyoto Station (Shinkansen; Haruka trains to Kansai Airport), about 10 minutes (2.1 km)', koji)

    def test_kabin_api_station_without_curated_one(self):
        files = build(fixture_get, {}, NOW, curated={**CURATED, 'hotels': {}})
        self.assertIn('- **Nearest station:** 6 min. from Kawaramachi Station\n', files['kabin/koji.md'])
        self.assertNotIn('By taxi', files['kabin/koji.md'])

    def test_common_questions(self):
        koji = self.files['kabin/koji.md']
        section = koji[koji.index('# Common questions'):koji.index('# Policies')]
        self.assertIn('**How do I get there?**\nKABIN Koji is 6 minutes on foot from Kyoto-Kawaramachi Station', section)
        self.assertIn('**Is there a gym?**\nYes: Gym at KABIN Taka, a 2-minute walk.', section)
        self.assertIn('**How does check-in work?**', section)
        self.assertIn('**Can I cancel for free?**\nFlexible rate: ', section)
        self.assertIn('(in Kyoto, ', section)
        ikebukuro = self.files['ori/ikebukuro.md']
        self.assertNotIn('(in Kyoto, ', ikebukuro[ikebukuro.index('# Common questions'):])

    def test_extras_by_city(self):
        self.assertIn('Kimono rental', self.files['kabin/koji.md'])
        self.assertNotIn('Kimono rental', self.files['ori/ikebukuro.md'])

    def test_optional_fields_absent(self):
        details = fixture_get('/hotels/26/details/')
        details['rooms'][0].update(size_sqm=None, capacity=None, bed_type=None)
        details['images'] = []
        files = build(patched(**{
            '/hotels/26/details/': details,
            '/hotels/kabin/koji/': {'landmark': '', 'reception_schedule': None, 'areas': [], 'amenities': [],
                                    'reservation_amenities': {'other': [], 'on_request': []}, 'policy': [],
                                    'reservation_products': []},
        }), {}, NOW, curated={**CURATED, 'shared': [], 'hotels': {}})
        front, body = split(files['kabin/koji.md'])
        self.assertNotIn('images', front)
        for absent in ('Nearest station', 'Reception', '# On request', '# Amenities', '# Shared', '# Neighborhood'):
            self.assertNotIn(absent, body)
        self.assertIn('- **Essential 20Q** A room for two', body)

    def test_room_description_on_one_line(self):
        details = fixture_get('/hotels/26/details/')
        details['rooms'][0]['description'] = 'Two  lines\nhere.'
        _, body = split(build(patched(**{'/hotels/26/details/': details}), {}, NOW)['kabin/koji.md'])
        self.assertIn('beds: Queen. Two lines here.\n', body)

    def test_address_skips_empty_postal_code(self):
        _, body = split(build(patched(**{'/hotels/26/details/': {'postal_code': None}}), {}, NOW)['kabin/koji.md'])
        self.assertIn('- **Address:** 152 Sujiyacho, Shimogyo Ward, Kyoto, Japan\n', body)

    def test_missing_required_field_stops_the_run(self):
        for field, value in (('latitude', None), ('phone', ''), ('email', None), ('maps_url', '')):
            with self.assertRaises(SystemExit, msg=field):
                build(patched(**{'/hotels/26/details/': {field: value}}), {}, NOW)

    def test_hotel_record_for_another_hotel_stops_the_run(self):
        with self.assertRaises(SystemExit):
            build(patched(**{'/hotels/kabin/koji/': {'id': 28}}), {}, NOW)

    def test_details_brand_not_matching_guide_brand_stops_the_run(self):
        with self.assertRaises(SystemExit):
            build(patched(**{'/hotels/26/details/': {'brand': 'ORI', 'name': 'ORI Koji'}}), {}, NOW)

    def test_two_hotels_on_one_file_stops_the_run(self):
        with self.assertRaises(SystemExit):  # Taka renamed to Koji: Koji's record answers with Koji's id
            build(patched(**{'/hotels/28/details/': {'name': 'KABIN Koji'}}), {}, NOW)

    def test_hotel_without_rooms_stops_the_run(self):
        # The daily Action pushes without review, so an API answer that lost a hotel's rooms must not be published.
        with self.assertRaises(SystemExit):
            build(patched(**{'/hotels/26/details/': {'rooms': []}}), {}, NOW)
        with self.assertRaises(SystemExit):
            build(patched(**{'/hotels/26/details/': {'rooms': {}}}), {}, NOW)

    def test_unsafe_or_empty_hotel_name_stops_the_run(self):
        for name in ('KABIN ../x', 'KABIN', 'KABIN Ko.ji'):
            with self.assertRaises(SystemExit, msg=name):
                build(patched(**{'/hotels/26/details/': {'name': name}}), {}, NOW)

    def test_hand_written_log_without_blank_line_after_title(self):
        existing = dict(self.files, **{'log.md': '# Bundle Update Log\n## 2026-12-06\n* Hand-written entry.\n',
                                       'wayfarer/shin.md': '---\ntype: Hotel\ntitle: WAYFARER Shin\n---\n'})
        self.assertEqual(build(fixture_get, existing, LATER)['log.md'],
                         '# Bundle Update Log\n\n## 2026-12-06\n* **Removed**: WAYFARER Shin (`wayfarer/shin.md`)\n'
                         '* Hand-written entry.\n')

    def test_carriage_returns_and_control_characters(self):
        files = build(patched(**{
            '/hotels/26/details/': {'description': 'It\x92s central.\rSecond line.'},
            '/hotels/kabin/koji/': {'reception_schedule': '1 PM to 10 PM\r\nClosed overnight.'},
        }), {}, NOW)
        text = files['kabin/koji.md']
        self.assertNotIn('\r', text)
        self.assertIn('- **Reception:** 1 PM to 10 PM Closed overnight.\n', text)
        self.assertEqual(split(text)[0]['description'], 'It\x92s central.')

    def test_empty_brand_guide_refuses_to_wipe_the_bundle(self):
        with self.assertRaises(SystemExit):
            build(lambda path: {'brands': []}, self.files, LATER)


class TestWrite(unittest.TestCase):
    def test_refuses_to_remove_files_unless_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'wayfarer').mkdir()
            (root / 'wayfarer' / 'shin.md').write_text('stale')
            with self.assertRaises(SystemExit):
                gb.write(root, {'index.md': 'i\n'})
            self.assertEqual(gb.read(root), {'wayfarer/shin.md': 'stale'})

    def test_round_trip_through_disk_is_stable(self):
        get = patched(**{'/hotels/kabin/koji/': {'reception_schedule': '1 PM\r\nto 10 PM'}})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            gb.write(root, build(get, {}, NOW))
            before = gb.read(root)
            gb.write(root, build(get, gb.read(root), LATER))
            self.assertEqual(gb.read(root), before)

    def test_writes_files_and_deletes_stale_ones(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'wayfarer').mkdir()
            (root / 'wayfarer' / 'shin.md').write_text('stale')
            gb.write(root, {'index.md': 'i\n', 'kabin/koji.md': 'k\n'}, allow_removals=True)
            self.assertEqual((root / 'kabin' / 'koji.md').read_text(), 'k\n')
            self.assertFalse((root / 'wayfarer' / 'shin.md').exists())
            self.assertEqual(gb.read(root), {'index.md': 'i\n', 'kabin/koji.md': 'k\n'})


if __name__ == '__main__':
    unittest.main()
