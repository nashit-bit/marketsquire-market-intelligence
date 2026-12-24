"""Offline integration-contract illustration; all inputs and model outputs are synthetic."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import sqlite3

UTC = timezone.utc
NOW = datetime(2026, 1, 1, 12, tzinfo=UTC)


@dataclass(frozen=True)
class Evidence:
    id: str
    kind: str
    entity: str
    observed_at: datetime
    detail: str


@dataclass(frozen=True)
class Release:
    id: str
    revision: int
    scheduled_at: datetime
    forecast: float | None
    previous: float | None
    actual: float | None = None
    confirmed: bool = True


class Journal:
    """Illustration of a unique delivery key and ambiguous delivery state."""

    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE delivery (key TEXT PRIMARY KEY, state TEXT NOT NULL)")

    def reserve(self, key):
        with self.db:
            result = self.db.execute(
                "INSERT OR IGNORE INTO delivery VALUES (?, 'reserved')", (key,)
            )
        return result.rowcount == 1

    def finish(self, key, confirmed):
        with self.db:
            return self.db.execute(
                "UPDATE delivery SET state=? WHERE key=? AND state='reserved'",
                ("sent" if confirmed else "unknown", key),
            ).rowcount == 1

    def state(self, key):
        row = self.db.execute("SELECT state FROM delivery WHERE key=?", (key,)).fetchone()
        return row[0] if row else None


@dataclass
class Budget:
    remaining: int

    def attempt(self):
        if self.remaining <= 0:
            return False
        self.remaining -= 1
        return True


def reminder(release, now, lead=timedelta(minutes=10)):
    if release.confirmed and release.actual is None and timedelta(0) < release.scheduled_at - now <= lead:
        return f"calendar:{release.id}:{release.revision}:ahead"
    return None


def post_release(release, now):
    if not release.confirmed or release.actual is None or now < release.scheduled_at:
        return None
    surprise = None if release.forecast is None else release.actual - release.forecast
    return {"key": f"calendar:{release.id}:{release.revision}:released",
            "actual": release.actual, "forecast": release.forecast,
            "previous": release.previous, "surprise": surprise}


def move_percent(bars, now, interval=timedelta(minutes=5)):
    """Two aligned completed synthetic bars; no interpolation across a gap."""
    if len(bars) != 2:
        return None
    (t0, p0), (t1, p1) = bars
    if t1 - t0 != interval or t1 > now or now - t1 > interval or p0 <= 0 or p1 <= 0:
        return None
    return round(100 * (p1 / p0 - 1), 4)


def qualify_response(packet, evidence, entity, now, max_age=timedelta(hours=1)):
    """Validate only a simple evidence contract; not the truth of generated prose."""
    refs = packet.get("evidence_ids")
    answer = packet.get("answer")
    if not isinstance(answer, str) or not answer.strip() or not isinstance(refs, list) or not refs:
        return False
    if any(not isinstance(ref, str) for ref in refs) or len(set(refs)) != len(refs):
        return False
    for ref in refs:
        item = evidence.get(ref)
        if item is None or item.entity != entity or not timedelta(0) <= now - item.observed_at <= max_age:
            return False
    return True


def synthetic_sources():
    # Three fixture adapters stand in for separate external API integrations.
    news = Evidence("E-news", "news", "DEMO", NOW - timedelta(minutes=5),
                    "Fictional report: new policy details pending")
    calendar = Release("demo-release", 2, NOW + timedelta(minutes=5), 0.4, 0.0)
    prices = [(NOW - timedelta(minutes=5), 100.0), (NOW, 99.2)]
    return news, calendar, prices


def run():
    news, event, prices = synthetic_sources()
    journal = Journal()
    budget = Budget(1)
    key = reminder(event, NOW)
    if key and journal.reserve(key):
        journal.finish(key, True)
        print(f"Upcoming event: {event.id} | forecast={event.forecast} | previous={event.previous}")
    actual = Release(event.id, event.revision, event.scheduled_at, event.forecast, event.previous, actual=0.0)
    released = post_release(actual, event.scheduled_at)
    if released and journal.reserve(released["key"]):
        journal.finish(released["key"], True)
        print(f"Release: actual={released['actual']} | surprise={released['surprise']:+.1f}")
    move = move_percent(prices, NOW)
    print(f"Market observation: fictional DEMO {move:+.2f}% | cause unconfirmed")
    if budget.attempt():
        # A canned stand-in for structured LLM output; never calls an AI service.
        packet = {"answer": "Policy details are pending; market impact remains uncertain.",
                  "evidence_ids": ["E-news"]}
        if qualify_response(packet, {news.id: news}, "DEMO", NOW):
            print("Evidence-aware research:", packet["answer"], packet["evidence_ids"])
    print("Duplicate reminder admitted:", journal.reserve(key))
    print("Further model attempt admitted:", budget.attempt())
    journal.db.close()


if __name__ == "__main__":
    run()
