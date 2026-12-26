"""COD Order Check core logic.

Scores cash-on-delivery orders before dispatch so a small seller can
decide: SHIP, CONFIRM FIRST, or HOLD. Every point is explained in plain
words. Standard library only, no network, no customer data leaves the
machine.
"""
from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field
from urllib.parse import quote

FAKE_NAMES = {"test", "testing", "abc", "xyz", "asdf", "qwerty", "none",
              "null", "customer", "unknown", "xxx", "aaa", "name"}
LANDMARK_ONLY = ("near ", "opposite ", "behind ", "samne", "paas", "qareeb")

ALIASES = {
    "order_id": ("order_id", "order id", "id", "order", "order no", "order number"),
    "name": ("name", "customer", "customer name", "buyer", "full name"),
    "phone": ("phone", "mobile", "whatsapp", "contact", "phone number", "number"),
    "address": ("address", "full address", "delivery address", "street"),
    "city": ("city", "town"),
    "product": ("product", "item", "items", "product name"),
    "amount": ("amount", "total", "price", "cod amount", "order value", "value"),
    "quantity": ("quantity", "qty", "pieces", "units"),
    "confirmed": ("confirmed", "confirmation", "whatsapp confirmed", "verified"),
    "previous_refusals": ("previous_refusals", "previous refusals", "refusals",
                          "past refusals", "returned before"),
    "previous_delivered": ("previous_delivered", "previous delivered",
                           "delivered before", "past orders delivered"),
    "order_time": ("order_time", "order time", "time", "placed at", "created at"),
}


def _norm_key(key: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (key or "").strip().lower()).strip()


def normalize_phone(raw: str) -> str:
    """Return digits in international form without '+', e.g. 923001234567."""
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("0092"):
        digits = digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        digits = "92" + digits[1:]
    elif len(digits) == 10 and digits.startswith("3"):
        digits = "92" + digits
    return digits


def is_valid_pk_mobile(raw: str) -> bool:
    return bool(re.fullmatch(r"923\d{9}", normalize_phone(raw)))


def _num(value, default=0.0):
    try:
        return float(re.sub(r"[^0-9.\-]", "", str(value or "")) or default)
    except ValueError:
        return default


def _truthy(value) -> bool | None:
    text = str(value or "").strip().lower()
    if text in ("yes", "y", "true", "1", "confirmed", "done"):
        return True
    if text in ("no", "n", "false", "0", "cancelled", "canceled", "refused"):
        return False
    return None


@dataclass
class OrderResult:
    order_id: str
    name: str
    phone: str
    city: str
    product: str
    amount: float
    score: int
    verdict: str  # SHIP | CONFIRM FIRST | HOLD
    reasons: list = field(default_factory=list)
    money_at_risk: float = 0.0
    whatsapp_link: str = ""
    message: str = ""


def confirmation_message(order: dict, lang: str = "roman-urdu") -> str:
    name = order.get("name") or "Customer"
    product = order.get("product") or "your order"
    amount = _num(order.get("amount"))
    oid = order.get("order_id") or ""
    total = f"Rs {amount:,.0f}" if amount else "the total amount"
    if lang == "en":
        return (f"Hello {name}, this is to confirm your cash-on-delivery order"
                f"{' #' + oid if oid else ''}: {product}, total {total} to pay "
                f"at delivery. Please reply YES to confirm or NO to cancel. "
                f"Also please confirm your full address with house number and "
                f"nearest landmark. Thank you!")
    return (f"Assalam o Alaikum {name}, aap ke cash-on-delivery order"
            f"{' #' + oid if oid else ''} ki confirmation hai: {product}, "
            f"total {total} delivery par pay karne hain. Please YES likh kar "
            f"confirm karein ya NO likh kar cancel karein. Apna mukammal "
            f"address (ghar number aur qareebi mashhoor jagah) bhi confirm "
            f"kar dein. Shukriya!")


def score_order(order: dict, phone_counts: dict, courier_fee: float = 350,
                high_amount: float = 10000, lang: str = "roman-urdu") -> OrderResult:
    score = 0
    reasons = []

    def add(points, why):
        nonlocal score
        score += points
        reasons.append(f"+{points} {why}")

    phone_raw = str(order.get("phone") or "")
    phone = normalize_phone(phone_raw)
    if not phone_raw.strip():
        add(35, "no phone number - courier cannot call the buyer")
    elif not is_valid_pk_mobile(phone_raw):
        add(35, f"phone '{phone_raw}' is not a valid Pakistan mobile (03xx...)")
    repeats = phone_counts.get(phone, 1) if phone else 1
    if repeats >= 3:
        add(20, f"same phone appears on {repeats} orders in this batch")
    elif repeats == 2:
        add(8, "same phone appears on 2 orders in this batch")

    name = str(order.get("name") or "").strip()
    if not name or name.lower() in FAKE_NAMES:
        add(15, "name looks fake or missing")
    elif len(name.split()) == 1:
        add(5, "only one name given")

    address = str(order.get("address") or "").strip()
    if len(address) < 25:
        add(20, "address is too short for a rider to find the house")
    if address and not re.search(r"\d", address):
        add(12, "address has no house/street/block number")
    if address.lower().startswith(LANDMARK_ONLY):
        add(8, "address starts with a landmark only ('near...')")
    if not str(order.get("city") or "").strip():
        add(15, "city is missing")

    amount = _num(order.get("amount"))
    if amount >= high_amount:
        add(12, f"high order value (Rs {amount:,.0f}) - bigger loss if refused")
    elif amount >= high_amount / 2:
        add(6, f"order value Rs {amount:,.0f} is above your usual range")
    qty = _num(order.get("quantity"), 1)
    if qty >= 4:
        add(10, f"quantity {qty:.0f} in one COD order")

    refusals = int(_num(order.get("previous_refusals")))
    if refusals:
        add(min(40, 25 * refusals),
            f"this buyer refused {refusals} parcel(s) before")
    delivered = int(_num(order.get("previous_delivered")))
    if delivered >= 2:
        score -= 20
        reasons.append(f"-20 repeat buyer: {delivered} parcels delivered before")

    time_text = str(order.get("order_time") or "")
    match = re.search(r"\b([01]?\d|2[0-3]):[0-5]\d\b", time_text)
    if match and (int(match.group(1)) >= 23 or int(match.group(1)) <= 4):
        add(5, "ordered late at night (impulse orders refuse more often)")

    confirmed = _truthy(order.get("confirmed"))
    if confirmed is True:
        score -= 30
        reasons.append("-30 buyer already confirmed on WhatsApp/call")
    score = max(0, min(100, score))

    if confirmed is False:
        verdict = "HOLD"
        reasons.append("buyer said NO / cancelled - do not dispatch")
    elif score >= 55:
        verdict = "HOLD"
    elif score >= 25:
        verdict = "CONFIRM FIRST"
    else:
        verdict = "SHIP"

    # Estimate only: if refused you typically pay courier both ways.
    money = round(score / 100 * courier_fee * 2)
    message = confirmation_message(order, lang)
    link = ""
    if is_valid_pk_mobile(phone_raw):
        link = f"https://wa.me/{phone}?text={quote(message)}"
    return OrderResult(
        order_id=str(order.get("order_id") or "-"), name=name or "-",
        phone=phone_raw or "-", city=str(order.get("city") or "-"),
        product=str(order.get("product") or "-"), amount=amount,
        score=score, verdict=verdict, reasons=reasons,
        money_at_risk=money, whatsapp_link=link, message=message)


def parse_orders(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return []
    mapping = {}
    for raw in reader.fieldnames:
        key = _norm_key(raw)
        for canonical, aliases in ALIASES.items():
            if key == _norm_key(canonical) or key in aliases:
                mapping[raw] = canonical
                break
    orders = []
    for row in reader:
        order = {mapping[k]: (v or "").strip() for k, v in row.items()
                 if k in mapping}
        if any(order.values()):
            orders.append(order)
    return orders


def check_orders(orders: list[dict], courier_fee: float = 350,
                 high_amount: float = 10000,
                 lang: str = "roman-urdu") -> list[OrderResult]:
    counts: dict = {}
    for order in orders:
        phone = normalize_phone(str(order.get("phone") or ""))
        if phone:
            counts[phone] = counts.get(phone, 0) + 1
    results = [score_order(o, counts, courier_fee, high_amount, lang)
               for o in orders]
    return sorted(results, key=lambda r: -r.score)
