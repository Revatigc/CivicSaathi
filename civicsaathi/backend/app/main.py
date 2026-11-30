from collections import Counter
from datetime import datetime, timezone
from uuid import uuid4
import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from .database import Base, engine, get_db
from .models import Report, ReportEvent
from .schemas import ClassifyRequest, ReportCreate, ReportOut, StatusUpdate

Base.metadata.create_all(bind=engine)
app = FastAPI(title="CivicSaathi API", version="1.0.0", description="Voice-first civic reporting prototype API")
origins = os.getenv("FRONTEND_ORIGIN", "http://localhost:3001").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins + ["http://127.0.0.1:3001"], allow_methods=["*"], allow_headers=["*"])

def seed_demo_reports():
    """Add clearly labelled demonstration records to an empty local database."""
    from .database import SessionLocal
    with SessionLocal() as db:
        if db.scalar(select(Report.id).limit(1)):
            return
        examples = [
            ("Public spitting & sanitation", "Paan stains are building up beside the bus shelter.", "Haveri bus stand", "kn"),
            ("Water & drainage", "A public tap has been leaking near the school entrance.", "Lakshmipur village school", "en"),
            ("Roads & infrastructure", "A pothole is making the crossing difficult for people on foot.", "Jayanagar 4th Block, Bengaluru", "hi"),
        ]
        for index, (category, description, location, language) in enumerate(examples):
            status = "Under review" if index == 1 else "Submitted"
            row = Report(id=f"CS-DEMO-{index + 1:03d}", category=category, description=description, location=location, language=language, status=status)
            row.events.append(ReportEvent(status=status, note="Sample demonstration report; not sent to an authority"))
            db.add(row)
        db.commit()

seed_demo_reports()

CATEGORIES = {
 "Public spitting & sanitation": ["spit", "spitting", "paan", "tobacco", "stain"],
 "Garbage & littering": ["garbage", "litter", "trash", "waste", "dump"],
 "Public facility hygiene": ["toilet", "washroom", "school", "hygiene", "clean"],
 "Water & drainage": ["water", "leak", "tap", "drain", "sewage", "flood"],
 "Roads & infrastructure": ["road", "pothole", "streetlight", "broken", "pavement"],
 "Noise & environment": ["noise", "loud", "pollution", "burn", "smoke"],
 "Safety & accessibility": ["unsafe", "safety", "dark", "accessible", "wheelchair", "danger"],
 "Public spaces": ["park", "facility", "property", "public space", "bus stop"]}

@app.get("/api/health")
def health(): return {"status": "ok", "service": "CivicSaathi API"}

@app.post("/api/classify")
def classify(payload: ClassifyRequest):
    text = payload.text.casefold()
    scores = {name: sum(1 for word in words if word in text) for name, words in CATEGORIES.items()}
    category, score = max(scores.items(), key=lambda item: item[1])
    if score == 0: category = "Public spaces"
    return {"category": category, "confidence": min(0.98, 0.55 + score * 0.1), "needs_location": True, "suggested_prompt": "Where is this issue? Share a nearby landmark or location."}

@app.post("/api/reports", response_model=ReportOut, status_code=201)
def create_report(payload: ReportCreate, db: Session = Depends(get_db)):
    report = Report(id=f"CS-{datetime.now(timezone.utc):%y%m%d}-{uuid4().hex[:6].upper()}", **payload.model_dump())
    report.events.append(ReportEvent(status="Submitted", note="Prototype report received"))
    db.add(report); db.commit(); db.refresh(report)
    return report

@app.get("/api/reports", response_model=list[ReportOut])
def reports(db: Session = Depends(get_db)):
    return list(db.scalars(select(Report).order_by(Report.created_at.desc())))

@app.get("/api/reports/{report_id}", response_model=ReportOut)
def report_detail(report_id: str, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)
    if not report: raise HTTPException(404, "Report not found")
    return report

@app.patch("/api/reports/{report_id}/status", response_model=ReportOut)
def update_status(report_id: str, payload: StatusUpdate, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)
    if not report: raise HTTPException(404, "Report not found")
    report.status = payload.status
    report.events.append(ReportEvent(status=payload.status, note=payload.note))
    db.commit(); db.refresh(report)
    return report

@app.get("/api/analytics")
def analytics(db: Session = Depends(get_db)):
    all_reports = list(db.scalars(select(Report)))
    counts = Counter(r.category for r in all_reports)
    return {"total": len(all_reports), "under_review": sum(r.status == "Under review" for r in all_reports), "resolved": sum(r.status == "Resolved" for r in all_reports), "categories": [{"name": k, "count": v} for k,v in counts.most_common()], "recent": [ReportOut.model_validate(r).model_dump(mode="json") for r in sorted(all_reports, key=lambda r:r.created_at, reverse=True)[:5]]}

@app.get("/api/awareness")
def awareness():
    return [{"title":"Keep shared spaces clean","body":"Use public bins and leave bus stops and parks ready for the next person.","icon":"sparkles"},{"title":"Save every drop","body":"Report leaking taps and use water thoughtfully at home and in public.","icon":"droplet"},{"title":"Make space accessible","body":"Keep pavements and ramps clear for wheelchair users, children and older people.","icon":"accessibility"},{"title":"Care for public facilities","body":"Clean public toilets and schools protect everyone's health and dignity.","icon":"heart"}]
