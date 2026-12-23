"""Reproduce the complete ingestion flow without Kafka."""
from producer import generate
from storage import connection,ingest

def main():
    db=connection()
    events=generate(60)
    statuses=[ingest(db,e) for e in events]
    duplicate=ingest(db,events[0])
    bad=ingest(db,{**events[0],"event_id":"bad-demo","tonnes":-3})
    print("Inserted:",statuses.count("inserted"),"Already present:",statuses.count("duplicate"))
    print("Replay of first event:",duplicate,"Invalid example:",bad)
    print("Stored rows:",db.execute("SELECT COUNT(*) FROM readings").fetchone()[0])
    db.close()
if __name__=="__main__": main()
