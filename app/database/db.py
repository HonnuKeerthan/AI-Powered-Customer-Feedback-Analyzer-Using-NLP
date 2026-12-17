import os,json,sqlite3
from contextlib import closing
from flask import current_app
SCHEMA=os.path.join(os.path.dirname(__file__),"schema.sql")
def query(sql,args=(),path=None):
    with closing(sqlite3.connect(path or current_app.config["DATABASE"])) as c, c:
        c.row_factory=sqlite3.Row
        cur=c.execute(sql,args)
        return [dict(r) for r in cur.fetchall()],cur.lastrowid
def init(app):
    with open(SCHEMA) as f: query(f.read(),path=app.config["DATABASE"])
def unpack(r): return {**r,"themes":json.loads(r["themes"])}
def save(text,a):
    _,i=query("INSERT INTO reviews(review,sentiment,confidence,score,themes,explanation,suggestion,engine) VALUES(?,?,?,?,?,?,?,?)",
      (text,a["sentiment"],a["confidence"],a["score"],json.dumps(a["themes"]),a["explanation"],a["suggestion"],a["engine"]))
    return unpack(query("SELECT * FROM reviews WHERE id=?",(i,))[0][0])
def all_reviews(): return [unpack(r) for r in query("SELECT * FROM reviews ORDER BY id DESC")[0]]
