"""Command line interface for COD Order Check."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .core import check_orders, parse_orders

ICON = {"SHIP": "[SHIP]", "CONFIRM FIRST": "[CONFIRM FIRST]", "HOLD": "[HOLD]"}


def render_text(results, courier_fee):
    lines = []
    for r in results:
        lines.append(f"{ICON[r.verdict]} Order {r.order_id} - {r.name} ({r.city}) "
                     f"- risk {r.score}/100")
        lines.append(f"  {r.product} | Rs {r.amount:,.0f} | phone {r.phone}")
        for why in r.reasons:
            lines.append(f"  {why}")
        if r.verdict != "SHIP":
            lines.append(f"  Money at risk if refused: about Rs {r.money_at_risk:,.0f} "
                         f"(courier both ways at Rs {courier_fee:,.0f}; estimate only)")
        if r.verdict == "CONFIRM FIRST" and r.whatsapp_link:
            lines.append(f"  Confirm on WhatsApp: {r.whatsapp_link}")
        lines.append("")
    ship = sum(1 for r in results if r.verdict == "SHIP")
    confirm = sum(1 for r in results if r.verdict == "CONFIRM FIRST")
    hold = sum(1 for r in results if r.verdict == "HOLD")
    lines.append(f"Summary: {len(results)} orders - {ship} ship, "
                 f"{confirm} confirm first, {hold} hold.")
    lines.append("Scores are a checklist, not proof of fraud. Confirm before "
                 "you judge a buyer.")
    return "\n".join(lines)


def render_markdown(results, courier_fee):
    lines = ["# COD Order Check report", "",
             "| Order | Buyer | City | Amount | Risk | Verdict |",
             "|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r.order_id} | {r.name} | {r.city} | Rs {r.amount:,.0f} "
                     f"| {r.score}/100 | {r.verdict} |")
    lines.append("")
    for r in results:
        lines.append(f"## Order {r.order_id} - {r.verdict} (risk {r.score}/100)")
        lines += [f"- {why}" for why in r.reasons] or ["- No risk signals found."]
        if r.verdict == "CONFIRM FIRST" and r.whatsapp_link:
            lines.append(f"- [Confirm on WhatsApp]({r.whatsapp_link})")
        lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="cod-order-check",
        description="Score cash-on-delivery orders before dispatch: "
                    "SHIP, CONFIRM FIRST, or HOLD.")
    parser.add_argument("csv_file", help="orders CSV (see examples/sample-orders.csv)")
    parser.add_argument("--courier-fee", type=float, default=350,
                        help="your one-way courier fee in Rs (default 350)")
    parser.add_argument("--high-amount", type=float, default=10000,
                        help="order value you count as high (default 10000)")
    parser.add_argument("--lang", choices=["roman-urdu", "en"],
                        default="roman-urdu",
                        help="confirmation message language")
    parser.add_argument("--format", choices=["text", "json", "markdown"],
                        default="text")
    args = parser.parse_args(argv)
    text = Path(args.csv_file).read_text(encoding="utf-8-sig")
    orders = parse_orders(text)
    if not orders:
        print("No orders found. Check the CSV header row.", file=sys.stderr)
        return 2
    results = check_orders(orders, args.courier_fee, args.high_amount, args.lang)
    if args.format == "json":
        print(json.dumps([asdict(r) for r in results], indent=2, ensure_ascii=False))
    elif args.format == "markdown":
        print(render_markdown(results, args.courier_fee))
    else:
        print(render_text(results, args.courier_fee))
    return 1 if any(r.verdict == "HOLD" for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
