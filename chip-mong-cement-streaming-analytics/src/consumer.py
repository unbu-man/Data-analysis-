"""One durable database transaction before each explicit offset acknowledgement."""

import argparse
from collections import Counter

from kafka import KafkaConsumer, TopicPartition
from kafka.structs import OffsetAndMetadata
from storage import PROD, SALES, connection, ingest


def handle(db, consumer, msg):
    status = ingest(db, msg.value, msg.topic)
    tp = TopicPartition(msg.topic, msg.partition)
    consumer.commit({tp: OffsetAndMetadata(msg.offset + 1, "", -1)})
    return status


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--broker", default="127.0.0.1:9092")
    p.add_argument("--group", default="cement-lab-v2")
    p.add_argument("--limit", type=int, default=0, help="0 to keep listening")
    args = p.parse_args()
    c = KafkaConsumer(
        PROD,
        SALES,
        bootstrap_servers=args.broker,
        group_id=args.group,
        enable_auto_commit=False,
        auto_offset_reset="earliest",
        consumer_timeout_ms=45000 if args.limit else float("inf"),
    )
    db = connection()
    counts = Counter()
    try:
        for msg in c:
            status = handle(db, c, msg)
            counts[status] += 1
            if status != "inserted":
                print(msg.topic, msg.partition, msg.offset, status)
            if args.limit and sum(counts.values()) >= args.limit:
                break
    finally:
        c.close()
        db.close()
        print(dict(counts))
    if args.limit and sum(counts.values()) < args.limit:
        raise SystemExit("Incomplete batch. Check topic, producer and group offsets.")


if __name__ == "__main__":
    main()
