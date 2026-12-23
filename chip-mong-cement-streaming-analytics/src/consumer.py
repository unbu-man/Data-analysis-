"""Kafka consumer -> validated SQLite sink. Commit offsets only after ingestion."""
import argparse, json
from kafka import KafkaConsumer
from storage import connection,ingest

def main():
    p=argparse.ArgumentParser();p.add_argument("--broker",default="localhost:9092");p.add_argument("--group",default="cement-demo-v1")
    args=p.parse_args()
    db=connection()
    consumer=KafkaConsumer("cement.production.v1",bootstrap_servers=args.broker,group_id=args.group,
     enable_auto_commit=False,auto_offset_reset="earliest",value_deserializer=lambda b:json.loads(b.decode("utf-8")))
    print("Listening for synthetic cement events. Ctrl+C to stop.")
    try:
        for msg in consumer:
            result=ingest(db,msg.value)
            consumer.commit()
            print(msg.offset,msg.value.get("event_id"),result)
    except KeyboardInterrupt: pass
    finally:consumer.close();db.close()
if __name__=="__main__":main()
