import unittest

from cod_order_check.core import (check_orders, confirmation_message,
                                  is_valid_pk_mobile, normalize_phone,
                                  parse_orders)

GOOD = {"order_id": "1", "name": "Ayesha Khan", "phone": "0300-1234567",
        "address": "House 12, Street 4, Block C, Gulberg III",
        "city": "Lahore", "product": "Jhumka", "amount": "2450",
        "quantity": "1", "confirmed": "yes", "previous_delivered": "3"}


class PhoneTests(unittest.TestCase):
    def test_normalize_formats(self):
        self.assertEqual(normalize_phone("0300-1234567"), "923001234567")
        self.assertEqual(normalize_phone("+92 300 1234567"), "923001234567")
        self.assertEqual(normalize_phone("0092 300 1234567"), "923001234567")
        self.assertEqual(normalize_phone("3001234567"), "923001234567")

    def test_valid_and_invalid(self):
        self.assertTrue(is_valid_pk_mobile("0345-1112223"))
        self.assertFalse(is_valid_pk_mobile("0300123"))
        self.assertFalse(is_valid_pk_mobile("021-34567890"))  # landline
        self.assertFalse(is_valid_pk_mobile(""))


class ScoringTests(unittest.TestCase):
    def test_good_confirmed_order_ships(self):
        [r] = check_orders([GOOD])
        self.assertEqual(r.verdict, "SHIP")
        self.assertEqual(r.score, 0)

    def test_fake_order_holds(self):
        bad = {"name": "test", "phone": "123", "address": "abc", "city": "",
               "amount": "15000", "quantity": "5", "previous_refusals": "1"}
        [r] = check_orders([bad])
        self.assertEqual(r.verdict, "HOLD")
        self.assertGreaterEqual(r.score, 55)

    def test_vague_address_confirms_first(self):
        order = dict(GOOD, confirmed="", previous_delivered="0",
                     address="near masjid", name="Ali")
        [r] = check_orders([order])
        self.assertEqual(r.verdict, "CONFIRM FIRST")
        self.assertTrue(r.whatsapp_link.startswith("https://wa.me/923001234567"))

    def test_buyer_said_no_always_holds(self):
        [r] = check_orders([dict(GOOD, confirmed="no")])
        self.assertEqual(r.verdict, "HOLD")

    def test_repeat_phone_in_batch_adds_risk(self):
        orders = [dict(GOOD, confirmed="", previous_delivered="0",
                       order_id=str(i)) for i in range(3)]
        results = check_orders(orders)
        self.assertTrue(all(any("same phone" in x for x in r.reasons)
                            for r in results))

    def test_previous_refusal_is_heavy(self):
        [r] = check_orders([dict(GOOD, confirmed="", previous_delivered="0",
                                 previous_refusals="2")])
        self.assertGreaterEqual(r.score, 40)

    def test_score_capped_0_to_100(self):
        bad = {"name": "", "phone": "", "address": "", "city": "",
               "amount": "99999", "quantity": "9", "previous_refusals": "5"}
        [r] = check_orders([bad])
        self.assertLessEqual(r.score, 100)

    def test_every_point_is_explained(self):
        [r] = check_orders([dict(GOOD, confirmed="", address="near masjid")])
        self.assertTrue(r.reasons)
        self.assertTrue(all(x[0] in "+-" or x.startswith("buyer")
                            for x in r.reasons))


class CsvAndMessageTests(unittest.TestCase):
    def test_flexible_column_names(self):
        text = ("Order ID,Customer Name,Mobile,Full Address,City,Item,Total\n"
                "7,Sana Iqbal,0333-5551234,House 3 Street 9 Model Town,"
                "Lahore,Bracelet,1999\n")
        [order] = parse_orders(text)
        self.assertEqual(order["name"], "Sana Iqbal")
        self.assertEqual(order["amount"], "1999")

    def test_empty_csv(self):
        self.assertEqual(parse_orders(""), [])

    def test_message_languages(self):
        self.assertIn("YES", confirmation_message(GOOD, "roman-urdu"))
        self.assertIn("confirm", confirmation_message(GOOD, "en").lower())
        self.assertIn("Rs 2,450", confirmation_message(GOOD, "en"))

    def test_results_sorted_riskiest_first(self):
        bad = {"name": "test", "phone": "1", "address": "x", "city": ""}
        results = check_orders([GOOD, bad])
        self.assertEqual(results[0].verdict, "HOLD")


if __name__ == "__main__":
    unittest.main()
