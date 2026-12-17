import csv,io,os
from collections import Counter,defaultdict
from flask import Blueprint,request,jsonify,current_app,Response
from ..database import db
from ..ml.analyzer import analyze
api=Blueprint("api",__name__)
def error(m,c=400): return jsonify(error=m),c
def valid(t): return isinstance(t,str) and 3<=len(t.strip())<=2000
def run(t):
    cf=current_app.config
    return db.save(t.strip(),analyze(t.strip(),cf["API_KEY"],cf["MODEL"]))
@api.post("/analyze")
def one():
    body=request.get_json(silent=True)
    t=body.get("review") if isinstance(body,dict) else None
    return jsonify(run(t)) if valid(t) else error("Enter a review of 3 to 2000 characters.")
@api.post("/upload")
def upload():
    f=request.files.get("file")
    if not f or not f.filename.lower().endswith(".csv"): return error("Choose a .csv file.")
    try: rows=list(csv.DictReader(io.StringIO(f.read().decode("utf-8-sig"))))
    except (UnicodeDecodeError,csv.Error): return error("The file must be a UTF-8 CSV.")
    if not rows or "review" not in rows[0]: return error("The CSV needs a 'review' column with at least one row.")
    if len(rows)>50: return error("Upload at most 50 reviews at a time.")
    good=[r["review"] for r in rows if valid(r["review"])]
    for t in good: run(t)
    return jsonify(saved=len(good),skipped=len(rows)-len(good))
def filtered():
    a=request.args
    q,s,t,d=(a.get(k,"") for k in ("q","sentiment","theme","date"))
    rows=[r for r in db.all_reviews() if q.lower() in r["review"].lower() and (not s or r["sentiment"]==s)
          and (not t or t in r["themes"]) and r["created_at"].startswith(d)]
    if a.get("sort") in ("asc","desc"): rows.sort(key=lambda r:r["score"],reverse=a["sort"]=="desc")
    return rows
@api.get("/reviews")
def reviews():
    rows=filtered(); pages=max(1,(len(rows)+9)//10)
    p=min(pages,max(1,request.args.get("page",1,type=int)))
    return jsonify(items=rows[(p-1)*10:p*10],page=p,pages=pages,total=len(rows))
@api.delete("/reviews/<int:i>")
def delete(i):
    db.query("DELETE FROM reviews WHERE id=?",(i,)); return jsonify(ok=True)
@api.get("/stats")
def stats():
    rows=db.all_reviews(); n=len(rows)
    s=Counter(r["sentiment"] for r in rows); th=defaultdict(list)
    for r in rows:
        for t in r["themes"]: th[t].append(r["score"])
    return jsonify(total=n,sentiments={k:s[k] for k in ("Positive","Negative","Neutral")},
      average=round(sum(r["score"] for r in rows)/n,2) if n else 0,
      top=max(th,key=lambda k:len(th[k])) if th else "None yet",
      themes={k:len(v) for k,v in th.items()},
      theme_scores={k:round(sum(v)/len(v),2) for k,v in th.items()},
      trend=dict(sorted(Counter(r["created_at"][:10] for r in rows).items())))
@api.get("/export")
def export():
    out=io.StringIO(); w=csv.writer(out)
    keys=["id","review","sentiment","confidence","score","themes","explanation","suggestion","engine","created_at"]
    w.writerow(keys)
    for r in filtered():
        r["themes"]="; ".join(r["themes"])
        # stop spreadsheet formula injection
        w.writerow([("'"+v) if isinstance(v,str) and v.startswith(("=","+","-","@")) else v for v in (r[k] for k in keys)])
    return Response(out.getvalue(),mimetype="text/csv",headers={"Content-Disposition":"attachment; filename=reviews.csv"})
