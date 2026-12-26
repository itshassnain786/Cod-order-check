# COD Order Check report

| Order | Buyer | City | Amount | Risk | Verdict |
|---|---|---|---|---|---|
| 1003 | test | - | Rs 15,000 | 100/100 | HOLD |
| 1002 | Ali | Karachi | Rs 1,800 | 50/100 | CONFIRM FIRST |
| 1007 | Usman Tariq | Faisalabad | Rs 6,100 | 26/100 | HOLD |
| 1005 | Usman Tariq | Faisalabad | Rs 3,200 | 20/100 | SHIP |
| 1006 | Usman Tariq | Faisalabad | Rs 2,900 | 20/100 | SHIP |
| 1001 | Ayesha Khan | Lahore | Rs 2,450 | 0/100 | SHIP |
| 1004 | Fatima Noor | Karachi | Rs 4,200 | 0/100 | SHIP |

## Order 1003 - HOLD (risk 100/100)
- +35 phone '0300123' is not a valid Pakistan mobile (03xx...)
- +15 name looks fake or missing
- +20 address is too short for a rider to find the house
- +12 address has no house/street/block number
- +15 city is missing
- +12 high order value (Rs 15,000) - bigger loss if refused
- +10 quantity 5 in one COD order
- +25 this buyer refused 1 parcel(s) before
- +5 ordered late at night (impulse orders refuse more often)

## Order 1002 - CONFIRM FIRST (risk 50/100)
- +5 only one name given
- +20 address is too short for a rider to find the house
- +12 address has no house/street/block number
- +8 address starts with a landmark only ('near...')
- +5 ordered late at night (impulse orders refuse more often)
- [Confirm on WhatsApp](https://wa.me/923219876543?text=Assalam%20o%20Alaikum%20Ali%2C%20aap%20ke%20cash-on-delivery%20order%20%231002%20ki%20confirmation%20hai%3A%20Bracelet%2C%20total%20Rs%201%2C800%20delivery%20par%20pay%20karne%20hain.%20Please%20YES%20likh%20kar%20confirm%20karein%20ya%20NO%20likh%20kar%20cancel%20karein.%20Apna%20mukammal%20address%20%28ghar%20number%20aur%20qareebi%20mashhoor%20jagah%29%20bhi%20confirm%20kar%20dein.%20Shukriya%21)

## Order 1007 - HOLD (risk 26/100)
- +20 same phone appears on 3 orders in this batch
- +6 order value Rs 6,100 is above your usual range
- buyer said NO / cancelled - do not dispatch

## Order 1005 - SHIP (risk 20/100)
- +20 same phone appears on 3 orders in this batch

## Order 1006 - SHIP (risk 20/100)
- +20 same phone appears on 3 orders in this batch

## Order 1001 - SHIP (risk 0/100)
- -20 repeat buyer: 3 parcels delivered before
- -30 buyer already confirmed on WhatsApp/call

## Order 1004 - SHIP (risk 0/100)
- No risk signals found.

