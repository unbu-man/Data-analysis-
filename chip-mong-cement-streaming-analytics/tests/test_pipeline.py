import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from producer import generate
from storage import connection, ingest

def test_replay_and_bad_event(tmp_path):
    db=connection(tmp_path/"test.db")
    event=generate(1)[0]
    assert ingest(db,event)=="inserted"
    assert ingest(db,event)=="duplicate"
    assert ingest(db,{**event,"event_id":"bad","tonnes":-1})=="rejected"
    assert db.execute("SELECT COUNT(*) FROM readings").fetchone()[0]==1
    assert db.execute("SELECT COUNT(*) FROM rejected_events").fetchone()[0]==1
    db.close()
