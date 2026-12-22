"""Regression tests: booking-URL safety, tax-inclusive price handling, disappearance logic.

Run from the repository root:  python3 -m unittest discover -s tests -v
"""
import os
import sys
import unittest
import urllib.parse
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("MANUAL_RUN", "1")
import monitor  # noqa: E402


class BookingUrlTests(unittest.TestCase):
    def test_trusted_urls_are_accepted(self):
        for url in ("https://router.feizhu.com/ws/4ATjQx", "https://m.tb.cn/h.abc",
                    "https://a.fliggy.com/x", "https://www.taobao.com/x", "https://feizhu.com/x"):
            with self.subTest(url=url):
                self.assertTrue(monitor._is_trusted_booking_url(urllib.parse.urlsplit(url)))

    def test_untrusted_url_never_reaches_network(self):
        with patch("http.client.HTTPSConnection") as conn:
            for url in ("http://m.tb.cn/test", "https://evil.example/test",
                        "https://m.tb.cn.evil.example/test", "https://evil-tb.cn/test",
                        "https://127.0.0.1/test", "https://m.tb.cn:444/test",
                        "https://user@m.tb.cn/test", "ftp://m.tb.cn/x", ""):
                with self.subTest(url=url):
                    self.assertIsNone(monitor._fetch_total_price(url))
            conn.assert_not_called()


class PricingTests(unittest.TestCase):
    def flight(self):
        return {"flight_numbers": "TEST1", "base_price": 4800, "direction": "outbound",
                "jump_url": "https://router.feizhu.com/ws/abc"}

    def test_total_price_is_used_when_plausible(self):
        f = self.flight()
        with patch.object(monitor, "_fetch_total_price", return_value=6000):
            monitor.apply_total_price(f)
        self.assertEqual(f["price"], 6000)

    def test_missing_total_price_falls_back_to_base(self):
        f = self.flight()
        with patch.object(monitor, "_fetch_total_price", return_value=None):
            monitor.apply_total_price(f)
        self.assertEqual(f["price"], 4800)

    def test_implausible_total_price_falls_back_to_base(self):
        f = self.flight()
        with patch.object(monitor, "_fetch_total_price", return_value=30000):
            monitor.apply_total_price(f)
        self.assertEqual(f["price"], 4800)


class DiffTests(unittest.TestCase):
    KEY = "outbound|economy|TEST|2026-12-20 10:00"

    def prev(self, miss=1):
        return {self.KEY: {"price": 5500, "dep_date": "2026-12-20", "direction": "outbound",
                           "seat_category": "economy", "miss_count": miss}}

    def test_date_not_queried_this_run_does_not_disappear(self):
        prev = self.prev()
        _, _, gone = monitor.diff_flights([], prev, successful_queries=set())
        self.assertEqual(gone, [])
        self.assertEqual(prev[self.KEY]["miss_count"], 1)

    def test_failed_query_does_not_disappear(self):
        prev = self.prev()
        _, _, gone = monitor.diff_flights([], prev, unqueried={"outbound|2026-12-20"},
                                          successful_queries={"outbound|2026-12-20"})
        self.assertEqual(gone, [])
        self.assertEqual(prev[self.KEY]["miss_count"], 1)

    def test_successful_empty_query_marks_disappearance(self):
        _, _, gone = monitor.diff_flights([], self.prev(), successful_queries={"outbound|2026-12-20"})
        self.assertEqual(len(gone), 1)

    def test_single_miss_is_not_reported_yet(self):
        prev = self.prev(miss=0)
        _, _, gone = monitor.diff_flights([], prev, successful_queries={"outbound|2026-12-20"})
        self.assertEqual(gone, [])
        self.assertEqual(prev[self.KEY]["miss_count"], 1)

    def test_other_direction_same_date_is_independent(self):
        prev = self.prev()
        _, _, gone = monitor.diff_flights([], prev, successful_queries={"return|2026-12-20"})
        self.assertEqual(gone, [])


if __name__ == "__main__":
    unittest.main()


class RoundTripFilterTests(unittest.TestCase):
    NOBAG = monitor.DEFAULT_NO_CHECKED_BAG_AIRLINES

    def leg(self, direction, price, airline, date, arr=None, dep=None):
        return {"direction": direction, "price": price, "seat_category": "economy",
                "airlines": [airline], "dep_date": date,
                "arr_time": arr or date + " 20:00:00", "dep_time": dep or date + " 10:00:00"}

    def pairs(self, flights, **kw):
        args = dict(min_nights=8, max_nights=17, max_total=5000, require_ret_bag=True,
                    prefer_out_bag=True, no_bag_airlines=self.NOBAG)
        args.update(kw)
        return monitor.pair_round_trips(flights, "economy", **args)

    def test_total_price_cap(self):
        fl = [self.leg("outbound", 2600, "法航", "2026-12-24"), self.leg("return", 2600, "国航", "2027-01-05")]
        self.assertEqual(self.pairs(fl), [])
        fl[1]["price"] = 2400
        self.assertEqual(len(self.pairs(fl)), 1)

    def test_return_without_checked_bag_is_excluded(self):
        fl = [self.leg("outbound", 2000, "法航", "2026-12-24"), self.leg("return", 2000, "酷航", "2027-01-05")]
        self.assertEqual(self.pairs(fl), [])
        self.assertEqual(len(self.pairs(fl, require_ret_bag=False)), 1)

    def test_outbound_without_bag_is_allowed_but_ranked_after(self):
        fl = [self.leg("outbound", 2000, "酷航", "2026-12-24"), self.leg("outbound", 2000, "法航", "2026-12-25"),
              self.leg("return", 2000, "国航", "2027-01-08")]
        res = self.pairs(fl)
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0]["out"]["airlines"], ["法航"])

    def test_cheaper_bagless_return_does_not_hide_bag_return_same_day(self):
        fl = [self.leg("outbound", 2000, "法航", "2026-12-24"),
              self.leg("return", 1500, "亚航", "2027-01-05"), self.leg("return", 2500, "国航", "2027-01-05")]
        res = self.pairs(fl)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["ret"]["airlines"], ["国航"])


class OutboundBaggageTests(RoundTripFilterTests):
    def test_outbound_bag_required_when_configured(self):
        fl = [self.leg("outbound", 2000, "酷航", "2026-12-24"), self.leg("return", 2000, "国航", "2027-01-05")]
        self.assertEqual(self.pairs(fl, require_out_bag=True), [])
        self.assertEqual(len(self.pairs(fl, require_out_bag=False)), 1)
