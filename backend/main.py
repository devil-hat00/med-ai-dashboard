from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3, csv, io, json, random, os

DB = Path(__file__).with_name("med_ai.db")
app = FastAPI(title="MED-AI Community Intelligence API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://med-ai-dashboard-delta.vercel.app"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
class SampleIn(BaseModel):
    site_id: str
    site_name: str
    sampled_at: Optional[str] = None
    ph: float = Field(ge=0, le=14)
    tds: float = Field(ge=0)
    turbidity: float = Field(ge=0)
    temperature: float
    dissolved_oxygen: float = Field(ge=0)
    chlorine: Optional[float] = None
    notes: Optional[str] = ""

class IncidentUpdate(BaseModel):
    status: str

class TelemetryIn(BaseModel):
    device_id: str
    site_id: str
    site_name: str
    sampled_at: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    ph: float = Field(ge=0, le=14)
    tds: float = Field(ge=0)
    turbidity: float = Field(ge=0)
    temperature: float
    dissolved_oxygen: float = Field(ge=0)
    chlorine: Optional[float] = None
    source: str = "ESP32"
    notes: Optional[str] = "Live device telemetry"

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS samples(
      id INTEGER PRIMARY KEY AUTOINCREMENT, site_id TEXT NOT NULL, site_name TEXT NOT NULL,
      sampled_at TEXT NOT NULL, ph REAL NOT NULL, tds REAL NOT NULL, turbidity REAL NOT NULL,
      temperature REAL NOT NULL, dissolved_oxygen REAL NOT NULL, chlorine REAL, notes TEXT,
      status TEXT NOT NULL DEFAULT 'Normal', score REAL NOT NULL DEFAULT 100, flags TEXT NOT NULL DEFAULT '[]'
    );
    CREATE TABLE IF NOT EXISTS device_events(
      id INTEGER PRIMARY KEY AUTOINCREMENT, device_id TEXT NOT NULL, site_id TEXT NOT NULL,
      received_at TEXT NOT NULL, latitude REAL, longitude REAL, source TEXT, payload TEXT
    );
    CREATE TABLE IF NOT EXISTS incidents(
      id INTEGER PRIMARY KEY AUTOINCREMENT, sample_id INTEGER, site_name TEXT, title TEXT,
      severity TEXT, status TEXT DEFAULT 'Open', created_at TEXT, details TEXT
    );
    """)
    count = con.execute("SELECT COUNT(*) FROM samples").fetchone()[0]
    if count == 0:
        random.seed(17)
        sites = [("MW-001","North Community Well"),("MW-002","Central Tank"),("MW-003","Riverside Point"),
                 ("MW-004","East Ward Supply"),("MW-005","School Campus"),("MW-006","Market Borewell"),
                 ("MW-007","South Reservoir"),("MW-008","Clinic Supply"),("MW-009","Hilltop Tank"),("MW-010","Lake Outlet")]
        now = datetime.now()
        for i in range(29):
            sid, name = sites[i % len(sites)]
            ph = round(random.uniform(6.7,8.4),2)
            tds = round(random.uniform(180,650),1)
            turb = round(random.uniform(.3,4.8),2)
            if i in (4,17): turb = round(random.uniform(7,10),2)
            if i == 12: ph = 9.1
            temp = round(random.uniform(19,31),1)
            do = round(random.uniform(4.8,8.5),1)
            chlorine = round(random.uniform(.1,.7),2)
            dt = (now - timedelta(hours=i*5)).isoformat(timespec="minutes")
            con.execute("""INSERT INTO samples(site_id,site_name,sampled_at,ph,tds,turbidity,temperature,dissolved_oxygen,chlorine,notes)
              VALUES(?,?,?,?,?,?,?,?,?,?)""",(sid,name,dt,ph,tds,turb,temp,do,chlorine,"Synthetic demonstration record"))
        con.commit()
        rows = con.execute("SELECT * FROM samples").fetchall()
        for row in rows:
            result = analyze(dict(row))
            con.execute("UPDATE samples SET status=?,score=?,flags=? WHERE id=?",
                        (result["status"],result["score"],json.dumps(result["flags"]),row["id"]))
            if result["status"] == "Critical":
                con.execute("INSERT INTO incidents(sample_id,site_name,title,severity,status,created_at,details) VALUES(?,?,?,?,?,?,?)",
                    (row["id"],row["site_name"],"Water-quality signal requires review","Critical","Open",row["sampled_at"],", ".join(result["flags"])))
        con.commit()
    con.close()

def analyze(s):
    flags=[]
    # Illustrative screening bands only; not a regulatory determination.
    if not 6.5 <= float(s["ph"]) <= 8.5: flags.append("pH outside illustrative 6.5–8.5 band")
    if float(s["tds"]) > 500: flags.append("TDS above illustrative 500 mg/L trigger")
    if float(s["turbidity"]) > 5: flags.append("Turbidity above illustrative 5 NTU trigger")
    if float(s["dissolved_oxygen"]) < 5: flags.append("Dissolved oxygen below illustrative 5 mg/L trigger")
    if s.get("chlorine") is not None and float(s["chlorine"]) < .2: flags.append("Residual chlorine below illustrative 0.2 mg/L trigger")
    critical = any(("pH" in f or "Turbidity" in f) for f in flags)
    score = max(0, round(100 - len(flags)*17 - max(0,float(s["turbidity"])-5)*2 - max(0,float(s["tds"])-500)/30, 1))
    return {"status":"Critical" if critical else ("Watch" if flags else "Normal"),"score":score,"flags":flags}

@app.on_event("startup")
def startup(): init_db()

@app.get("/api/health")
def health(): return {"status":"ok","service":"MED-AI API","database":"SQLite"}

@app.get("/api/dashboard")
def dashboard():
    con=db()
    rows=[dict(r) for r in con.execute("SELECT * FROM samples ORDER BY sampled_at DESC").fetchall()]
    sites=con.execute("SELECT COUNT(DISTINCT site_id) FROM samples").fetchone()[0]
    incidents=con.execute("SELECT COUNT(*) FROM incidents WHERE status!='Resolved'").fetchone()[0]
    con.close()
    if not rows: return {"kpis":{},"trend":[],"status_mix":[],"sites":[],"recent":[]}
    avg=round(sum(r["score"] for r in rows)/len(rows),1)
    mix={k:sum(1 for r in rows if r["status"]==k) for k in ["Normal","Watch","Critical"]}
    site_map={}
    for r in rows:
        site_map.setdefault(r["site_id"],{"site_id":r["site_id"],"site_name":r["site_name"],"count":0,"score_total":0,"critical":0})
        x=site_map[r["site_id"]]; x["count"]+=1; x["score_total"]+=r["score"]; x["critical"]+=r["status"]=="Critical"
    site_list=[{**v,"avg_score":round(v["score_total"]/v["count"],1)} for v in site_map.values()]
    trend=[]
    for r in reversed(rows[:14]):
        trend.append({"time":r["sampled_at"][5:16],"score":r["score"],"ph":r["ph"],"turbidity":r["turbidity"]})
    return {"kpis":{"avg_score":avg,"samples":len(rows),"flagged":sum(1 for r in rows if r["status"]!="Normal"),
        "critical_sites":sum(1 for x in site_list if x["critical"]>0),"sites":sites,"open_incidents":incidents},
        "trend":trend,"status_mix":[{"name":k,"value":v} for k,v in mix.items()],
        "sites":site_list,"recent":rows[:6]}

@app.get("/api/samples")
def get_samples(search: str="", status: str="All", site: str="All"):
    con=db(); rows=[dict(r) for r in con.execute("SELECT * FROM samples ORDER BY sampled_at DESC").fetchall()]; con.close()
    if search:
        q=search.lower(); rows=[r for r in rows if q in r["site_name"].lower() or q in r["site_id"].lower() or q in str(r["id"])]
    if status!="All": rows=[r for r in rows if r["status"]==status]
    if site!="All": rows=[r for r in rows if r["site_id"]==site]
    return rows

@app.post("/api/samples")
def create_sample(payload: SampleIn):
    data=payload.model_dump()
    data["sampled_at"]=data["sampled_at"] or datetime.now().isoformat(timespec="minutes")
    result=analyze(data)
    con=db(); cur=con.execute("""INSERT INTO samples(site_id,site_name,sampled_at,ph,tds,turbidity,temperature,dissolved_oxygen,chlorine,notes,status,score,flags)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",(data["site_id"],data["site_name"],data["sampled_at"],data["ph"],data["tds"],data["turbidity"],data["temperature"],data["dissolved_oxygen"],data["chlorine"],data["notes"],result["status"],result["score"],json.dumps(result["flags"])))
    sid=cur.lastrowid
    if result["status"]=="Critical":
        con.execute("INSERT INTO incidents(sample_id,site_name,title,severity,status,created_at,details) VALUES(?,?,?,?,?,?,?)",
          (sid,data["site_name"],"New critical sample flag","Critical","Open",data["sampled_at"],", ".join(result["flags"])))
    con.commit(); row=dict(con.execute("SELECT * FROM samples WHERE id=?",(sid,)).fetchone()); con.close()
    return row

@app.post("/api/samples/{sample_id}/analyze")
def analyze_sample(sample_id:int):
    con=db(); row=con.execute("SELECT * FROM samples WHERE id=?",(sample_id,)).fetchone()
    if not row: con.close(); raise HTTPException(404,"Sample not found")
    result=analyze(dict(row))
    con.execute("UPDATE samples SET status=?,score=?,flags=? WHERE id=?",(result["status"],result["score"],json.dumps(result["flags"]),sample_id))
    con.commit(); updated=dict(con.execute("SELECT * FROM samples WHERE id=?",(sample_id,)).fetchone()); con.close()
    return updated

@app.get("/api/incidents")
def get_incidents():
    con=db(); rows=[dict(r) for r in con.execute("SELECT * FROM incidents ORDER BY created_at DESC").fetchall()]; con.close(); return rows

@app.patch("/api/incidents/{incident_id}")
def update_incident(incident_id:int, payload:IncidentUpdate):
    if payload.status not in ["Open","Investigating","Resolved"]: raise HTTPException(400,"Invalid status")
    con=db(); cur=con.execute("UPDATE incidents SET status=? WHERE id=?",(payload.status,incident_id)); con.commit()
    if cur.rowcount==0: con.close(); raise HTTPException(404,"Incident not found")
    row=dict(con.execute("SELECT * FROM incidents WHERE id=?",(incident_id,)).fetchone()); con.close(); return row

@app.get("/api/sites")
def get_sites():
    con=db(); rows=[dict(r) for r in con.execute("SELECT site_id,site_name,COUNT(*) samples,ROUND(AVG(score),1) avg_score FROM samples GROUP BY site_id,site_name ORDER BY site_id").fetchall()]; con.close(); return rows

@app.get("/api/export")
def export_csv():
    con=db(); rows=con.execute("SELECT * FROM samples ORDER BY sampled_at DESC").fetchall(); con.close()
    out=io.StringIO(); writer=csv.writer(out); writer.writerow(rows[0].keys() if rows else ["id","site_id","site_name","sampled_at","ph","tds","turbidity","temperature","dissolved_oxygen","chlorine","notes","status","score","flags"])
    for r in rows: writer.writerow(list(r))
    from fastapi.responses import StreamingResponse
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=med-ai-samples.csv"})

@app.post("/api/import")
async def import_csv(file:UploadFile=File(...)):
    if not file.filename.lower().endswith(".csv"): raise HTTPException(400,"Upload a .csv file")
    content=(await file.read()).decode("utf-8-sig")
    reader=csv.DictReader(io.StringIO(content)); required={"site_id","site_name","ph","tds","turbidity","temperature","dissolved_oxygen"}
    if not required.issubset(set(reader.fieldnames or [])): raise HTTPException(400,"CSV missing required columns: "+", ".join(sorted(required)))
    added=0
    for r in reader:
        try:
            data={"site_id":r["site_id"],"site_name":r["site_name"],"sampled_at":r.get("sampled_at") or datetime.now().isoformat(timespec="minutes"),
              "ph":float(r["ph"]),"tds":float(r["tds"]),"turbidity":float(r["turbidity"]),"temperature":float(r["temperature"]),
              "dissolved_oxygen":float(r["dissolved_oxygen"]),"chlorine":float(r["chlorine"]) if r.get("chlorine") else None,"notes":r.get("notes","")}
            result=analyze(data); con=db()
            con.execute("""INSERT INTO samples(site_id,site_name,sampled_at,ph,tds,turbidity,temperature,dissolved_oxygen,chlorine,notes,status,score,flags)
              VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",(data["site_id"],data["site_name"],data["sampled_at"],data["ph"],data["tds"],data["turbidity"],data["temperature"],data["dissolved_oxygen"],data["chlorine"],data["notes"],result["status"],result["score"],json.dumps(result["flags"])))
            con.commit(); con.close(); added+=1
        except (ValueError,KeyError): continue
    return {"imported":added}


@app.post("/api/telemetry")
def receive_telemetry(payload: TelemetryIn, x_device_key: Optional[str] = None):
    """
    Receives a reading from the ESP32 or simulator.
    For a classroom demo, MEDAI_DEVICE_KEY may be left unset.
    For deployment, set MEDAI_DEVICE_KEY and send it as X-Device-Key.
    """
    expected = os.getenv("MEDAI_DEVICE_KEY")
    if expected and x_device_key != expected:
        raise HTTPException(401, "Invalid device key")
    data = payload.model_dump()
    sampled_at = data["sampled_at"] or datetime.now().isoformat(timespec="seconds")
    result = analyze(data)
    notes = (data.get("notes") or "") + f" | device={data['device_id']} | source={data['source']} | GPS={data.get('latitude')},{data.get('longitude')}"
    con = db()
    cur = con.execute("""INSERT INTO samples(site_id,site_name,sampled_at,ph,tds,turbidity,temperature,dissolved_oxygen,chlorine,notes,status,score,flags)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (data["site_id"],data["site_name"],sampled_at,data["ph"],data["tds"],data["turbidity"],
       data["temperature"],data["dissolved_oxygen"],data["chlorine"],notes,result["status"],result["score"],json.dumps(result["flags"])))
    sample_id = cur.lastrowid
    con.execute("""INSERT INTO device_events(device_id,site_id,received_at,latitude,longitude,source,payload)
      VALUES(?,?,?,?,?,?,?)""",
      (data["device_id"],data["site_id"],datetime.now().isoformat(timespec="seconds"),
       data["latitude"],data["longitude"],data["source"],json.dumps(data)))
    if result["status"] == "Critical":
        con.execute("""INSERT INTO incidents(sample_id,site_name,title,severity,status,created_at,details)
          VALUES(?,?,?,?,?,?,?)""",
          (sample_id,data["site_name"],"Incoming device reading requires review","Critical","Open",sampled_at,", ".join(result["flags"])))
    con.commit()
    row = dict(con.execute("SELECT * FROM samples WHERE id=?",(sample_id,)).fetchone())
    con.close()
    return {"accepted": True, "sample": row, "analysis": result}

@app.get("/api/devices")
def list_devices():
    con = db()
    rows = [dict(r) for r in con.execute("""
      SELECT device_id, site_id, MAX(received_at) AS last_seen, COUNT(*) AS packets
      FROM device_events GROUP BY device_id, site_id ORDER BY last_seen DESC
    """).fetchall()]
    con.close()
    return rows
