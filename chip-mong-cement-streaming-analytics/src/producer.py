"""Emit fictional cement readings and invoices to Kafka. Requires local broker."""

import argparse
import json
import random
import time
from datetime import datetime, timedelta, timezone

from storage import PROD, SALES


def generate(count=48, seed=11):
    rng = random.Random(seed)
    start = datetime(2025, 10, 1, tzinfo=timezone.utc)
    events = []
    for i in range(count):
        line = ["Line-A", "Line-B"][i % 2]
        tons = round(max(0, rng.gauss(80 if line == "Line-A" else 72, 9)), 2)
        energy = round(
            tons * (56 if line == "Line-A" else 62) * rng.uniform(0.92, 1.10), 2
        )
        if i % 17 == 0:
            energy = round(energy * 1.65, 2)
        downtime = round(rng.choice([0, 0, 0, 5, 10, 18]), 2)
        events.append(
            {
                "event_id": f"demo-{i:05d}",
                "event_ts": (start + timedelta(hours=i // 2)).isoformat(),
                "plant": "Demo-Plant-1",
                "line": line,
                "tonnes": tons,
                "energy_kwh": energy,
                "downtime_min": downtime,
                "schema_version": 1,
            }
        )
    return events


def dispatches():
    """Two complete Monday-Sunday weeks, one invoice per region/product per day."""
    rng = random.Random(53)
    start = datetime(2025, 9, 29, 3, tzinfo=timezone.utc)
    for day in range(14):
        for region in ["Central", "East", "West"]:
            for product in ["Bag", "Bulk"]:
                promo = region == "East" and day >= 7
                yield dict(
                    event_id=f"sale-{day}-{region}-{product}",
                    schema_version=1,
                    revision=1,
                    event_ts=(start + timedelta(days=day)).isoformat(),
                    region=region,
                    product=product,
                    sold_t=(40 if product == "Bag" else 75)
                    + rng.randint(-6, 6)
                    + (5 if promo else 0),
                    list_cents=9100 if product == "Bag" else 7700,
                    discount_cents=900 if promo else 200,
                    freight_cents=600 if region == "East" else 400,
                )


def feed(count=60):
    sales = list(dispatches())
    readings = generate(count)
    # Feed a mix, then a retry, a delayed correction and a deliberately invalid invoice.
    for i in range(max(count, len(sales))):
        if i < count:
            yield PROD, readings[i]
        if i < len(sales):
            yield SALES, sales[i]
    yield SALES, sales[0]
    yield SALES, dict(sales[0], revision=2, sold_t=sales[0]["sold_t"] + 3)
    yield SALES, dict(sales[-1], event_id="bad-volume", sold_t=-1)


def main():
    from kafka import KafkaProducer

    p = argparse.ArgumentParser()
    p.add_argument("--broker", default="127.0.0.1:9092")
    p.add_argument(
        "--count",
        type=int,
        default=60,
        help="production readings, plus 87 sales messages",
    )
    p.add_argument("--delay", type=float, default=0)
    args = p.parse_args()
    producer = KafkaProducer(bootstrap_servers=args.broker, acks="all", retries=3)
    sent = 0
    try:
        for topic, e in feed(args.count):
            producer.send(
                topic, key=e["event_id"].encode(), value=json.dumps(e).encode()
            ).get(timeout=30)
            sent += 1
            if args.delay:
                time.sleep(args.delay)
        print("Acknowledged", sent, "simulated messages")
    finally:
        producer.close()


if __name__ == "__main__":
    main()
