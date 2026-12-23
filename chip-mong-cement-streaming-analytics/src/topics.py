from kafka.admin import KafkaAdminClient, NewTopic
from storage import PROD, SALES

if __name__ == "__main__":
    admin = KafkaAdminClient(bootstrap_servers="127.0.0.1:9092")
    try:
        existing = set(admin.list_topics())
        for topic in (PROD, SALES):
            if topic not in existing:
                admin.create_topics([NewTopic(topic, 2, 1)])
        print("Topics ready:", PROD, SALES)
    finally:
        admin.close()
