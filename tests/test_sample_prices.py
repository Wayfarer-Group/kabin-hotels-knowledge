"""Tests for scripts/sample_prices.py. Run with the generator's tests: README.md, "Regenerating"."""

import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))

import sample_prices as sp  # noqa: E402


def entry(capacity, available, regular, member):
    return {'room': {'total_capacity': capacity, 'available_room_count': available},
            'rates': {'regular': [{'price': {'gross_value': v}} for v in regular],
                      'member': [{'price': {'gross_value': v}} for v in member]}}


class TestCheapest(unittest.TestCase):
    def test_cheapest_bookable_room_for_two(self):
        result = {'rooms': [entry(2, 1, [15304.0, 14538.0], [9437.0, 8927.0]),
                            entry(1, 5, [5000.0], [4000.0]),     # sleeps one: skipped
                            entry(4, 0, [3000.0], [2000.0]),     # sold out: skipped
                            entry(4, 2, [22504.0], [])]}
        self.assertEqual(sp.cheapest(result), (14538, 8927))

    def test_nothing_bookable(self):
        self.assertIsNone(sp.cheapest({'rooms': [entry(2, 0, [100.0], [90.0])]}))
        self.assertIsNone(sp.cheapest({'rooms': []}))


class TestSearch(unittest.TestCase):
    def setUp(self):
        sp.PAUSE = 0

    def test_minimum_stay_is_retried_and_priced_per_night(self):
        calls = []

        def post(path, body):
            calls.append(body['check_out'])
            two = body['check_out'] == '2027-02-12'
            return {'rooms': [entry(4, 1, [40000.0], [30000.0])] if two else []}

        self.assertEqual(sp.search(post, 40, date(2027, 2, 10)), (20000, 15000, 2))
        self.assertEqual(calls, ['2027-02-11', '2027-02-12'])

    def test_sold_out_or_closed_gives_nothing(self):
        self.assertEqual(sp.search(lambda path, body: {'rooms': []}, 1, date(2027, 8, 11)), (None, None, None))


class TestNights(unittest.TestCase):
    def test_wednesday_and_saturday_on_or_after_the_8th(self):
        nights = sp.sample_nights(date(2026, 12, 14))
        self.assertEqual(len(nights), 12)
        self.assertEqual(nights['2027-01'], {'weeknight': date(2027, 1, 13), 'saturday': date(2027, 1, 9)})
        for picks in nights.values():
            self.assertEqual(picks['weeknight'].weekday(), 2)
            self.assertEqual(picks['saturday'].weekday(), 5)

    def test_current_month_skips_past_nights(self):
        nights = sp.sample_nights(date(2026, 12, 14))['2026-12']
        self.assertEqual(nights, {'weeknight': date(2026, 12, 16), 'saturday': date(2026, 12, 19)})

    def test_month_with_no_night_left_is_dropped(self):
        self.assertNotIn('2026-12', sp.sample_nights(date(2026, 12, 30)))


if __name__ == '__main__':
    unittest.main()
