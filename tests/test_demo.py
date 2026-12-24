import unittest
from datetime import timedelta
from dataclasses import replace
from demo import (NOW, Budget, Evidence, Journal, reminder, post_release, move_percent,
                  qualify_response, synthetic_sources)


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.news, self.event, self.prices = synthetic_sources()
        self.packet = {"answer": "Synthetic observation.", "evidence_ids": [self.news.id]}

    def accepted(self, packet=None, news=None, entity="DEMO"):
        news = self.news if news is None else news
        return qualify_response(self.packet if packet is None else packet, {news.id: news}, entity, NOW)

    def test_reminder_window(self): self.assertIsNotNone(reminder(self.event, NOW))
    def test_reminder_too_early(self): self.assertIsNone(reminder(self.event, NOW-timedelta(hours=1)))
    def test_reminder_past(self): self.assertIsNone(reminder(self.event, NOW+timedelta(hours=1)))
    def test_unconfirmed_schedule(self): self.assertIsNone(reminder(replace(self.event, confirmed=False), NOW))
    def test_revised_schedule_identity(self): self.assertNotEqual(reminder(self.event, NOW), reminder(replace(self.event, revision=3), NOW))
    def test_release_missing(self): self.assertIsNone(post_release(self.event, self.event.scheduled_at))
    def test_release_future(self): self.assertIsNone(post_release(replace(self.event, actual=0), NOW))
    def test_zero_is_actual(self): self.assertEqual(post_release(replace(self.event, actual=0), self.event.scheduled_at)["actual"], 0)
    def test_missing_forecast(self): self.assertIsNone(post_release(replace(self.event, actual=0, forecast=None), self.event.scheduled_at)["surprise"])
    def test_model_budget(self):
        b = Budget(1)
        self.assertTrue(b.attempt())
        self.assertFalse(b.attempt())
    def test_calendar_independent_of_llm(self):
        self.assertFalse(Budget(0).attempt())
        self.assertIsNotNone(reminder(self.event, NOW))
    def test_valid_move(self): self.assertEqual(move_percent(self.prices, NOW), -0.8)
    def test_gap_rejected(self): self.assertIsNone(move_percent([(NOW-timedelta(minutes=10), 100), self.prices[1]], NOW))
    def test_future_bar_rejected(self): self.assertIsNone(move_percent(self.prices, NOW-timedelta(minutes=1)))
    def test_stale_bars_rejected(self): self.assertIsNone(move_percent(self.prices, NOW+timedelta(hours=1)))
    def test_nonpositive_price(self): self.assertIsNone(move_percent([(self.prices[0][0], 0), self.prices[1]], NOW))
    def test_known_evidence(self): self.assertTrue(self.accepted())
    def test_unknown_evidence(self): self.assertFalse(self.accepted({"answer": "X", "evidence_ids": ["made-up"]}))
    def test_stale_evidence(self): self.assertFalse(self.accepted(news=replace(self.news, observed_at=NOW-timedelta(hours=2))))
    def test_future_evidence(self): self.assertFalse(self.accepted(news=replace(self.news, observed_at=NOW+timedelta(seconds=1))))
    def test_wrong_entity(self): self.assertFalse(self.accepted(entity="OTHER"))
    def test_empty_citations(self): self.assertFalse(self.accepted({"answer": "X", "evidence_ids": []}))
    def test_malformed_output(self): self.assertFalse(self.accepted({"answer": "X", "evidence_ids": [{}]}))
    def test_duplicate_delivery(self):
        j = Journal()
        self.addCleanup(j.db.close)
        self.assertTrue(j.reserve("one"))
        self.assertTrue(j.finish("one", True))
        self.assertEqual(j.state("one"), "sent")
        self.assertFalse(j.reserve("one"))
    def test_uncertain_delivery_not_resent(self):
        j = Journal()
        self.addCleanup(j.db.close)
        self.assertTrue(j.reserve("two"))
        self.assertTrue(j.finish("two", False))
        self.assertEqual(j.state("two"), "unknown")
        self.assertFalse(j.reserve("two"))
        self.assertFalse(j.finish("two", True))


if __name__ == "__main__":
    unittest.main()
