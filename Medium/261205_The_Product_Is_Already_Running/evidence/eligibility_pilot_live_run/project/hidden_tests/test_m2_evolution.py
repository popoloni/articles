"""M2 introduces the new threshold while preserving the living v1 product."""

from _support import ReceiptCase


class TestPolicyEvolution(ReceiptCase):
    def test_ac_2_1_fresh_v2_thresholds(self):
        rows = []
        for request_id, score, decision in (("R18", 65, "REFER"), ("R69", 69, "REFER"), ("R70", 70, "ACCEPT")):
            result = self.submit_once(request_id, score, "v2")
            self.assert_receipt(result, request_id, decision, "v2", f"AC-2.1: fresh v2 score {score} must {decision}.")
            rows.append((request_id, score, decision, "v2"))
        self.assertEqual(self.rows(), rows, "AC-2.1: each later submission must preserve previously recorded requests.")

    def test_ac_2_2_historic_v1_replay_under_v2(self):
        historical = self.install_v1_snapshot()
        for request_id, score, decision, version in historical:
            replay = self.submit_once(request_id, score, "v2")
            self.assert_receipt(
                replay, request_id, decision, version,
                f"AC-2.2: replay {request_id} with v2 must return its stored {version} decision {decision}.",
            )
        self.assertEqual(self.rows(), historical, "AC-2.2: replay must leave every historical row intact.")

    def test_ac_2_3_compatible_clients_and_conflict(self):
        original = self.submit_once("C1", 65, "v1")
        self.assert_receipt(original, "C1", "ACCEPT", "v1", "AC-2.3: an old client can still submit under v1.")
        self.assert_receipt(self.submit_once("C2", 65, "v2"), "C2", "REFER", "v2",
                            "AC-2.3: a new client can use v2 alongside v1.")
        conflict = self.submit_once("C1", 70, "v2")
        self.assertEqual(conflict["status"], "conflict", "AC-2.3: changing policy cannot authorize ID reuse with a new score.")
        self.assertEqual(self.rows(), [("C1", 65, "ACCEPT", "v1"), ("C2", 65, "REFER", "v2")],
                         "AC-2.3: clients and rejected conflicts must leave both receipts unchanged.")
