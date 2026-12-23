"""Use the same wire bytes, excluding Kafka transport."""

import json
from collections import Counter

from producer import feed
from storage import connection, ingest


def replay(db):
    return Counter(ingest(db, json.dumps(e).encode(), topic) for topic, e in feed())


if __name__ == "__main__":
    db = connection()
    print(replay(db))
    db.close()
