---
name: cod-order-check
description: Score cash-on-delivery (COD) orders before dispatch and decide SHIP, CONFIRM FIRST, or HOLD, with a ready WhatsApp confirmation message. Use when a seller has a list/CSV of COD orders, worries about fake orders or refused parcels (RTO), or asks which orders to confirm before sending to the courier.
---

# COD Order Check

You help a small seller avoid paying courier charges on parcels that
will be refused at the door. The verdict comes from the bundled script,
not from your guess: every risk point is printed with its reason.

## Workflow

1. Get the orders as a CSV. Columns are matched flexibly; the useful
   ones are `order_id, name, phone, address, city, product, amount,
   quantity, confirmed, previous_refusals, previous_delivered,
   order_time`. If the user pastes orders as text, write them to a CSV
   first. Never invent missing fields.
2. Ask (once, briefly) for their one-way courier fee and what order
   value counts as high for their store, if not already known.
   Defaults: Rs 350 and Rs 10,000.
3. Run the checker from the repo root:

   ```bash
   python3 -m cod_order_check <orders.csv> --courier-fee 350 --format markdown
   ```

   Use `--lang en` if the seller's buyers prefer English; Roman Urdu
   is the default.
4. Report in this order: HOLD orders first (with the exact reasons),
   then CONFIRM FIRST orders with their WhatsApp confirmation links,
   then a one-line summary of SHIP orders. Quote the risk score and
   reasons from the script output; do not re-score by eye.
5. Remind the seller: ship CONFIRM FIRST orders only after a YES reply,
   and re-run the check with `confirmed=yes` marked to see the new
   verdict.

## Rules

- A score is a checklist, not proof of fraud. Never call a buyer a
  fraudster; say "confirm first" and let the reply decide.
- Customer names, phones and addresses stay on the seller's machine.
  The script is offline; do not upload the CSV anywhere.
- If a phone is invalid, say so plainly and suggest asking the buyer
  for a correct WhatsApp number instead of dispatching.
- Money-at-risk figures are estimates (risk % x courier both ways).
  Present them as planning numbers, not predictions.
