"""Tests for scripts/generate_bundle.py. Run: uv run --with pyyaml python -m unittest discover -s tests"""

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


class TestBuild(unittest.TestCase):
    def setUp(self):
        self.files = gb.build(fixture_get, {}, NOW)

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
        self.assertIn('- **Nearest station:** 6 min. from Kawaramachi Station\n', body)
        self.assertIn('- **Reception:** 1 PM to 10 PM\n', body)
        self.assertIn('- **Price range:** ¥8,000 - ¥40,000 per night (indicative)\n', body)
        self.assertIn('# Neighborhood - Kawaramachi\n', body)

    def test_address_without_street_or_with_city_already_in_it(self):
        _, taka = split(self.files['kabin/taka.md'])
        self.assertIn('- **Address:** Kyoto, 600-8055, Japan\n', taka)
        _, ikebukuro = split(self.files['ori/ikebukuro.md'])
        self.assertIn('- **Address:** 1 Chome-12-7 Minamiikebukuro, Toshima City, Tokyo, 171-0022, Japan\n', ikebukuro)

    def test_rooms_carry_size_guests_and_beds(self):
        _, body = split(self.files['kabin/koji.md'])
        self.assertIn('- **Essential 20Q** - 20 m², up to 2 guests, beds: Queen. A room for two travelers', body)

    def test_amenities_split_by_kind_and_on_request_not_listed_as_standard(self):
        _, koji = split(self.files['kabin/koji.md'])
        self.assertIn('# Amenities\n\n- Workspace\n', koji)
        self.assertIn('# Shared facilities nearby\n\n- Self-service Luggage Storage\n', koji)
        self.assertIn('# On request\n\n- Humidifier\n', koji)
        _, shiro = split(self.files['kabin/shiro.md'])
        amenities = shiro.split('# Amenities\n')[1].split('\n# ')[0]
        self.assertNotIn('Baby Bed', amenities)
        self.assertIn('- Baby Bed\n', shiro.split('# On request\n')[1])

    def test_indexes_link_every_concept(self):
        root = self.files['index.md']
        front, _ = split(root)
        self.assertEqual(front, {'okf_version': '0.2'})
        self.assertIn('* [KABIN Shiro, Regale Collection](kabin/shiro.md) - Osaka. ', root)
        self.assertIn('* [ORI Ikebukuro](ori/ikebukuro.md) - Tokyo. ', root)
        self.assertIn('* [KABIN Koji](koji.md) - Kyoto. Kabin Koji is a short walk from downtown Kyoto.\n',
                      self.files['kabin/index.md'])

    def test_rerun_with_no_api_change_is_identical(self):
        again = gb.build(fixture_get, self.files, LATER)
        self.assertEqual(again, self.files)

    def test_changed_concept_gets_new_timestamp_and_log_entry(self):
        def changed_get(path):
            data = fixture_get(path)
            if path == '/hotels/26/details/':
                data['checkout_time'] = '10:00'
            return data

        again = gb.build(changed_get, self.files, LATER)
        self.assertEqual(split(again['kabin/koji.md'])[0]['generated']['at'], LATER)
        self.assertEqual(split(again['kabin/taka.md'])[0]['generated']['at'], NOW)
        self.assertIn('## 2026-12-06\n* **Updated**: [KABIN Koji](/kabin/koji.md)\n', again['log.md'])

    def test_log_keeps_history_and_records_removals(self):
        existing = dict(self.files, **{'log.md': '# Bundle Update Log\n\n## 2026-06-17\n* **Initialization**: old.\n',
                                       'wayfarer/shin.md': '---\ntype: Hotel\ntitle: WAYFARER Shin\n---\n'})
        again = gb.build(fixture_get, existing, LATER)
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

    def test_empty_brand_guide_refuses_to_wipe_the_bundle(self):
        with self.assertRaises(SystemExit):
            gb.build(lambda path: {'brands': []}, self.files, LATER)


class TestWrite(unittest.TestCase):
    def test_writes_files_and_deletes_stale_ones(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'wayfarer').mkdir()
            (root / 'wayfarer' / 'shin.md').write_text('stale')
            gb.write(root, {'index.md': 'i\n', 'kabin/koji.md': 'k\n'})
            self.assertEqual((root / 'kabin' / 'koji.md').read_text(), 'k\n')
            self.assertFalse((root / 'wayfarer' / 'shin.md').exists())
            self.assertEqual(gb.read(root), {'index.md': 'i\n', 'kabin/koji.md': 'k\n'})


if __name__ == '__main__':
    unittest.main()
