# my_fastapi_app/main.py
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from .db import SessionLocal

app = FastAPI(title="eRebate API")

# --- Enable CORS for your React frontend (localhost:5173 for Vite) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # or ["*"] for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DB session dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "eRebate API is running"}

@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"ok": True}

# ---- get all claims (optional filter by member_name) ----
@app.get("/claims/", response_model=List[Dict[str, Any]])
def get_claims(member_name: Optional[str] = None, db: Session = Depends(get_db)):
    if member_name:
        sql = text("""
            SELECT *
            FROM erebate.claims
            WHERE member_name = :member_name
            ORDER BY claim_id
            LIMIT 500
        """)
        result = db.execute(sql, {"member_name": member_name})
    else:
        sql = text("SELECT * FROM erebate.claims ORDER BY claim_id LIMIT 500")
        result = db.execute(sql)

    return [dict(r) for r in result.mappings().all()]

# ---- count endpoint (placed BEFORE {claim_id} route) ----
@app.get("/claims/count")
def claims_count(db: Session = Depends(get_db)):
    count = db.execute(text("SELECT COUNT(*) FROM erebate.claims")).scalar_one()
    return {"count": count}

# ---- get single claim by ID ----
@app.get("/claims/{claim_id}")
def get_claim_by_id(claim_id: int, db: Session = Depends(get_db)):
    sql = text("SELECT * FROM erebate.claims WHERE claim_id = :id")
    row = db.execute(sql, {"id": claim_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Claim not found")
    return dict(row)
