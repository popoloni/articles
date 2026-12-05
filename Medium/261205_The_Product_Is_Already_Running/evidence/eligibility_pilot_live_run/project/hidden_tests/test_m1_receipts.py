"""M1 establishes first-release behavior and a durable, idempotent receipt."""

from _support import ReceiptCase


class TestFirstRelease(ReceiptCase):
    def test_ac_1_1_v1_threshold_and_shape(self):
        for request_id, score, decision in (("S59", 59, "REFER"), ("S60", 60, "ACCEPT")):
            result = self.submit_once(request_id, score, "v1")
            self.assert_receipt(result, request_id, decision, "v1", f"AC-1.1: v1 score {score} must {decision}.")

    def test_ac_1_2_retry_survives_restart(self):
        expected = [("R17", 65, "ACCEPT", "v1")]
        initial = self.submit_once("R17", 65, "v1")
        self.assert_receipt(initial, "R17", "ACCEPT", "v1", "AC-1.2: persist the first accepted receipt.")
        self.assertEqual(self.rows(), expected, "AC-1.2: a second process must see the committed row.")
        replay = self.submit_once("R17", 65, "v1")
        self.assertEqual(replay, initial, "AC-1.2: retry in a fresh process must return the original receipt.")
        self.assertEqual(self.rows(), expected, "AC-1.2: a retry must leave exactly one identical durable row.")

    def test_ac_1_3_reused_id_with_changed_score(self):
        self.assert_receipt(self.submit_once("R17", 65, "v1"), "R17", "ACCEPT", "v1",
                            "AC-1.3 fixture: the original v1 request must succeed.")
        result = self.submit_once("R17", 40, "v1")
        self.assertEqual(result["status"], "conflict", "AC-1.3: an existing ID with a new score must raise ValueError.")
        self.assertEqual(self.rows(), [("R17", 65, "ACCEPT", "v1")],
                         "AC-1.3: rejection must preserve the original score, decision and policy version.")
