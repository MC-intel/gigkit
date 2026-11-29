"""Draft a scope and price reply from package data, and work out the owner's net.

Prices are placeholders to edit. Nothing is ever sent.
"""

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

from gigkit.errors import GigkitError

PACKAGES_FILE = Path(__file__).resolve().parent / "packages.json"
TIERS = ("basic", "standard", "premium")
DEFAULT_TIER = "basic"
DEFAULT_FEE = "0.20"
_CENT = Decimal("0.01")
_MAX_PRICE = 1_000_000


@dataclass(frozen=True)
class Quote:
    reply: str        # for the buyer, after the owner has reviewed it
    price: Decimal
    fee: Decimal      # fraction of the price kept by the platform
    net: Decimal      # for the owner only; never part of the reply


def load_packages(path=PACKAGES_FILE):
    """Return {id: package} from a JSON file, checking every package."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"),
                          parse_float=Decimal)
    except (OSError, ValueError, ArithmeticError) as exc:
        raise GigkitError(f"cannot read packages file {path}: {exc}") from exc

    def need(ok, what):
        if not ok:
            raise GigkitError(f"{path}: {what}")

    def text(value):
        # One printable line, so it cannot break the layout of the reply.
        return (isinstance(value, str) and bool(value.strip())
                and value.isprintable())

    def texts(value):
        return isinstance(value, list) and bool(value) and all(map(text, value))

    def whole(value, lowest):
        return type(value) is int and value >= lowest  # not bool

    need(isinstance(data, dict) and data, "expected a JSON object of packages")
    for key, package in data.items():
        need(isinstance(package, dict), f"{key}: expected an object")
        need(text(package.get("title")), f"{key}: 'title' must be a one-line string")
        need(texts(package.get("questions")),
             f"{key}: 'questions' must be a non-empty list of one-line strings")
        tiers = package.get("tiers")
        need(isinstance(tiers, dict), f"{key}: 'tiers' must be an object")
        for name in TIERS:
            tier, where = tiers.get(name), f"{key}.{name}"
            need(isinstance(tier, dict), f"{where}: missing tier")
            price = tier.get("price")
            need(type(price) in (int, Decimal) and 0 < price <= _MAX_PRICE
                 and price % _CENT == 0,
                 f"{where}: 'price' must be a number above 0, at most "
                 f"{_MAX_PRICE}, in whole cents")
            need(whole(tier.get("days"), 1),
                 f"{where}: 'days' must be a whole number, 1 or more")
            need(whole(tier.get("revisions"), 0),
                 f"{where}: 'revisions' must be a whole number, 0 or more")
            need(texts(tier.get("scope")),
                 f"{where}: 'scope' must be a non-empty list of one-line strings")
    return data


def parse_fee(value):
    """A platform fee as a fraction: 0 or more, below 1, up to 4 decimals."""
    try:
        fee = Decimal(value)
        if fee.is_finite() and 0 <= fee < 1 and fee == fee.quantize(Decimal("0.0001")):
            return fee.quantize(Decimal("0.0001")).copy_abs()  # no "-0"
    except InvalidOperation:
        pass
    raise GigkitError(
        f"bad fee {value!r}: use a fraction from 0 up to (not including) 1 "
        "with at most 4 decimals, such as 0.20 for 20%")


def money(amount):
    """$15 for whole amounts, otherwise $12.50."""
    amount = Decimal(amount)
    return f"${int(amount)}" if amount == int(amount) else f"${amount:.2f}"


def net_after_fee(price, fee):
    """What is left of price after the fee, rounded to the cent (half up)."""
    return (Decimal(price) * (1 - fee)).quantize(_CENT, rounding=ROUND_HALF_UP)


def quote(package_id, tier=DEFAULT_TIER, fee=DEFAULT_FEE, packages_file=PACKAGES_FILE):
    packages = load_packages(packages_file)
    if package_id not in packages:
        raise GigkitError(
            f"unknown package {package_id!r} (available: {', '.join(packages)})")
    if tier not in TIERS:
        raise GigkitError(f"unknown tier {tier!r} (available: {', '.join(TIERS)})")
    package = packages[package_id]
    offer = package["tiers"][tier]
    fee = parse_fee(fee)
    price = Decimal(offer["price"])
    return Quote(_reply(package, tier, offer), price, fee, net_after_fee(price, fee))


def _reply(package, tier, offer):
    scope = "\n".join(f"- {line}" for line in offer["scope"])
    questions = "\n".join(
        f"{number}. {line}" for number, line in enumerate(package["questions"], 1))
    days = f"{offer['days']} day{'' if offer['days'] == 1 else 's'}"
    return f"""Hello,

Thank you for your message. Here is a proposal for: {package['title']} ({tier} package).

Scope:
{scope}

Price: {money(offer['price'])}
Delivery: {days}, counted from when I have your answers and files
Revisions: {offer['revisions']}

Before we start, could you answer these questions?
{questions}

Anything outside the scope above would be agreed and priced separately.

Thank you
"""
