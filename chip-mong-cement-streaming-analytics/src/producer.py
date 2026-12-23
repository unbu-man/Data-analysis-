"""Emit fictional cement sensor readings to Kafka. Requires local broker."""
import argparse, json, random, uuid
from datetime import datetime,timezone,timedelta

def generate(count=48,seed=11):
    rng=random.Random(seed)
    start=datetime(2025,10,1,tzinfo=timezone.utc)
    events=[]
    for i in range(count):
        line=["Line-A","Line-B"][i%2]
        tons=round(max(0,rng.gauss(80 if line=="Line-A" else 72,9)),2)
        energy=round(tons*(56 if line=="Line-A" else 62)*rng.uniform(.92,1.10),2)
        if i%17==0:energy=round(energy*1.65,2)
        downtime=round(rng.choice([0,0,0,5,10,18]),2)
        events.append({"event_id":f"demo-{i:05d}","event_ts":(start+timedelta(hours=i//2)).isoformat(),
        "plant":"Demo-Plant-1","line":line,"tonnes":tons,"energy_kwh":energy,
        "downtime_min":downtime,"schema_version":1})
    return events

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--count",type=int,default=60);p.add_argument("--broker",default="localhost:9092")
    args=p.parse_args()
    from kafka import KafkaProducer
    producer=KafkaProducer(bootstrap_servers=args.broker,value_serializer=lambda v:json.dumps(v).encode("utf-8"),
      key_serializer=lambda k:k.encode("utf-8"),acks="all",retries=3)
    for e in generate(args.count):
        producer.send("cement.production.v1",key=e["event_id"],value=e)
    producer.flush();producer.close()
    print(f"Published {args.count} SYNTHETIC events.")
if __name__=="__main__":main()
