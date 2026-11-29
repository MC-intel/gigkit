import copy
import io
import json
import re
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from decimal import Decimal
from pathlib import Path

from gigkit import cli, quote
from gigkit.errors import GigkitError

PRICES = {
    "script": (15, 45, 100),
    "csv-automation": (30, 75, 150),
    "desktop-gui": (25, 60, 125),
    "landing-page": (80, 150, 200),
}
TIER = {"price": 10, "days": 1, "revisions": 0, "scope": ["Thing"]}
CUSTOM = {"mine": {"title": "Mine", "questions": ["Why?"],
                   "tiers": {name: TIER for name in quote.TIERS}}}


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cli.main(["quote", *argv])
    return code, out.getvalue(), err.getvalue()


class FileCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "packages.json"

    def save(self, data):
        text = data if isinstance(data, str) else json.dumps(data)
        self.file.write_text(text, encoding="utf-8")
        return str(self.file)


class MathsTests(unittest.TestCase):
    def test_default_fee(self):
        result = quote.quote("script")
        self.assertEqual((result.price, result.fee, result.net),
                         (15, Decimal("0.2"), Decimal("12.00")))

    def test_net(self):
        for price, fee, net in (
                (100, "0", "100.00"), (45, "0.20", "36.00"),
                (15, "0.055", "14.18"),  # 14.175 rounds half up
                ("0.05", "0.5", "0.03"), (125, "0.1", "112.50"),
                (100, "0.9999", "0.01")):
            with self.subTest(price=price, fee=fee):
                self.assertEqual(
                    quote.net_after_fee(Decimal(price), quote.parse_fee(fee)),
                    Decimal(net))

    def test_negative_zero_fee(self):
        self.assertEqual(str(quote.parse_fee("-0")), "0.0000")

    def test_bad_fees(self):
        for fee in ("1", "20", "-0.1", "nan", "inf", "sNaN", "", "20%",
                    "0.00001", "1e-999999999", "1e999999999"):
            with self.subTest(fee=fee), self.assertRaises(GigkitError):
                quote.parse_fee(fee)

    def test_money(self):
        self.assertEqual(quote.money(150), "$150")
        self.assertEqual(quote.money(Decimal("12.5")), "$12.50")


class DataTests(unittest.TestCase):
    def test_every_package_and_tier(self):
        packages = quote.load_packages()
        self.assertEqual(set(packages), set(PRICES))
        for package_id, prices in PRICES.items():
            for tier, price in zip(quote.TIERS, prices):
                with self.subTest(package=package_id, tier=tier):
                    result = quote.quote(package_id, tier)
                    offer = packages[package_id]["tiers"][tier]
                    self.assertEqual(result.price, price)
                    self.assertEqual(result.net, Decimal(price) * Decimal("0.8"))
                    for expected in (
                            f"({tier} package)", f"Price: ${price}\n",
                            f"Delivery: {offer['days']} days",
                            f"Revisions: {offer['revisions']}\n",
                            *offer["scope"], *packages[package_id]["questions"]):
                        self.assertIn(expected, result.reply)

    def test_no_experience_claims_or_net_in_replies(self):
        claims = re.compile(
            r"\b(experienced?|years|expert|portfolio|clients?|previous(ly)?|"
            r"i have (built|made|done|worked)|net|fee)\b", re.IGNORECASE)
        for package_id in PRICES:
            for tier in quote.TIERS:
                with self.subTest(package=package_id, tier=tier):
                    self.assertIsNone(
                        claims.search(quote.quote(package_id, tier).reply))

    def test_unknown_ids(self):
        with self.assertRaisesRegex(GigkitError, "unknown package 'nope'.*script"):
            quote.quote("nope")
        with self.assertRaisesRegex(GigkitError, "unknown tier 'gold'"):
            quote.quote("script", "gold")


class OverrideTests(FileCase):
    def test_replaces_built_in_data(self):
        path = self.save(CUSTOM)
        result = quote.quote("mine", packages_file=path)
        self.assertIn("Delivery: 1 day,", result.reply)
        self.assertIn("Revisions: 0\n", result.reply)
        with self.assertRaisesRegex(GigkitError, r"available: mine\)"):
            quote.quote("script", packages_file=path)

    def test_decimal_price(self):
        data = copy.deepcopy(CUSTOM)
        data["mine"]["tiers"] = {name: {**TIER, "price": 19.99}
                                 for name in quote.TIERS}
        result = quote.quote("mine", packages_file=self.save(data))
        self.assertIn("Price: $19.99\n", result.reply)
        self.assertEqual(result.net, Decimal("15.99"))

    def test_bad_files(self):
        def tier(**change):
            data = copy.deepcopy(CUSTOM)
            data["mine"]["tiers"]["premium"] = {**TIER, **change}
            return data

        bad = ["{", "[]", "{}", {"mine": 1},
               {"mine": {**CUSTOM["mine"], "title": " "}},
               {"mine": {**CUSTOM["mine"], "questions": []}},
               {"mine": {**CUSTOM["mine"], "tiers": {"basic": TIER}}},
               tier(price=0), tier(price="10"), tier(price=True),
               tier(price=1.005), tier(price=float("nan")),
               tier(price=float("inf")), tier(price=10**7),
               tier(days=0), tier(days=1.5), tier(revisions=-1),
               tier(scope="Thing"), tier(scope=[""]), tier(scope=["a\nb"]),
               tier(scope=["\ud800"])]
        for data in bad:
            with self.subTest(data=data), self.assertRaises(GigkitError):
                quote.load_packages(self.save(data))

    def test_missing_file(self):
        with self.assertRaisesRegex(GigkitError, "cannot read packages file"):
            quote.load_packages(self.file)


class CliTests(FileCase):
    def test_reply_on_stdout_and_net_on_stderr(self):
        code, out, err = run("landing-page", "--tier", "premium", "--fee", "0.10")
        self.assertEqual(code, 0)
        self.assertIn("Price: $200\n", out)
        self.assertNotIn("180", out)
        self.assertIn("Owner only", err)
        self.assertIn("platform fee 10%, your net $180.00", err)

    def test_packages_option(self):
        code, out, err = run("mine", "--packages", self.save(CUSTOM))
        self.assertEqual(code, 0)
        self.assertIn("Mine (basic package)", out)
        self.assertIn("platform fee 20%, your net $8.00", err)

    def test_errors_print_no_draft(self):
        for argv in (["nope"], ["script", "--fee", "2"],
                     ["script", "--packages", str(self.file)]):
            with self.subTest(argv=argv):
                code, out, err = run(*argv)
                self.assertEqual((code, out), (1, ""))
                self.assertIn("gigkit: error:", err)

    def test_unknown_tier_is_a_usage_error(self):
        with self.assertRaises(SystemExit) as caught:
            run("script", "--tier", "gold")
        self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
