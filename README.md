# COD Order Check

**Ship, confirm first, or hold?** A free checker for cash-on-delivery
orders, built for small sellers who take orders on WhatsApp, Instagram,
Facebook, or a simple store — no Shopify, no server, no monthly fee.

In Pakistan most online orders are paid in cash at the door, and a large
share of parcels come back refused: fake names, vague addresses
("near masjid"), phones that never pick up, buyers who changed their
mind. Every refused parcel costs you courier charges both ways. The
fix sellers already know — confirm before dispatch — only works if you
know *which* orders to confirm first when 50 orders land in one day.

COD Order Check reads your orders CSV and gives one verdict per order,
with every risk point explained in plain words:

| Verdict | Meaning |
|---|---|
| **SHIP** | No serious risk signals. Pack it. |
| **CONFIRM FIRST** | Risky signs (vague address, repeat phone, high value...). A ready WhatsApp confirmation link + message is included — send it, ship after a YES. |
| **HOLD** | Do not dispatch: invalid phone, fake-looking details, past refusals, or the buyer already said NO. |

The scoring is scripted Python (standard library only), not an AI
guess, and it runs fully offline — customer names, phones and addresses
never leave your machine. It also ships with an agent skill
(`skills/cod-order-check/SKILL.md`) so Claude Code / Codex / other
skill hosts can run it for you.

## Quick start (60 seconds)

Python 3.10+. No install, no API keys.

```bash
git clone https://github.com/itshassnain786/cod-order-check.git
cd cod-order-check
python3 -m cod_order_check examples/sample-orders.csv
```

Output (sample data):

```
[HOLD] Order 1003 - test (-) - risk 100/100
  Necklace Set | Rs 15,000 | phone 0300123
  +35 phone '0300123' is not a valid Pakistan mobile (03xx...)
  +15 name looks fake or missing
  +20 address is too short for a rider to find the house
  +15 city is missing
  +25 this buyer refused 1 parcel(s) before
  ...

[CONFIRM FIRST] Order 1002 - Ali (Karachi) - risk 50/100
  Bracelet | Rs 1,800 | phone 0321-9876543
  +20 address is too short for a rider to find the house
  +8 address starts with a landmark only ('near...')
  +5 ordered late at night (impulse orders refuse more often)
  Confirm on WhatsApp: https://wa.me/923219876543?text=Assalam%20o%20Alaikum...

Summary: 7 orders - 4 ship, 1 confirm first, 2 hold.
```

Full sample report: [`examples/sample-report.md`](examples/sample-report.md)

## Use your own orders

Make a CSV (from your sheet, store export, or by hand) with columns
like the sample — names are matched flexibly (`Mobile`, `Customer
Name`, `Total` all work):

```csv
order_id,name,phone,address,city,product,amount,quantity,confirmed,previous_refusals,previous_delivered,order_time
1001,Ayesha Khan,0300-1234567,"House 12, Street 4, Block C, Gulberg III",Lahore,Jhumka Earrings,2450,1,yes,0,3,14:20
```

Only `name`, `phone`, `address`, `city`, `amount` really matter; the
rest sharpen the score when you have them. Then:

```bash
python3 -m cod_order_check my-orders.csv --courier-fee 350
python3 -m cod_order_check my-orders.csv --lang en --format markdown
python3 -m cod_order_check my-orders.csv --format json
```

Exit code is `1` when any order is HOLD, so you can gate a dispatch
script on it.

## How the score works

Every point is printed with its reason. Main signals:

- **+35** phone missing or not a valid Pakistan mobile (`03xx`, `+92`,
  `0092` forms all understood)
- **+25 each** past refused parcel from this buyer (capped at +40)
- **+20** address too short for a rider; **+12** no house/street
  number; **+8** landmark-only address; **+15** city missing
- **+20** same phone on 3+ orders in one batch (duplicate/prank flood)
- **+12** high order value (`--high-amount`, default Rs 10,000);
  **+10** quantity 4+; **+15** fake-looking name; **+5** late-night order
- **−30** buyer already confirmed; **−20** repeat buyer with 2+
  delivered parcels

Verdicts: risk **< 25 SHIP**, **25–54 CONFIRM FIRST**, **55+ HOLD**.
A buyer who already said NO is always HOLD. "Money at risk" is a
simple estimate: risk % × courier fee both ways — a planning number,
not a prediction.

**Honest limit:** a score is a checklist, not proof of fraud. A real
buyer can have a short address; a prankster can write a perfect one.
That is why the middle verdict is *confirm first* — the WhatsApp YES
is the real test, this tool just tells you where to spend it.

## Confirmation messages

CONFIRM FIRST orders include a `wa.me` link with the message already
typed, in Roman Urdu (default) or English (`--lang en`):

> Assalam o Alaikum Ali, aap ke cash-on-delivery order #1002 ki
> confirmation hai: Bracelet, total Rs 1,800 delivery par pay karne
> hain. Please YES likh kar confirm karein ya NO likh kar cancel
> karein. Apna mukammal address (ghar number aur qareebi mashhoor
> jagah) bhi confirm kar dein. Shukriya!

## Tests

```bash
python3 -m unittest discover -s tests -v   # 14 tests
```

## Roadmap

- India / Bangladesh / UAE phone rules as separate validators
- Read a Google Sheet export directly; write verdicts back as a column
- Courier-wise return tracking (which city/courier eats your profit)
- Optional blacklist file of phones that refused before

## License

MIT — free for every seller, including commercial use.
