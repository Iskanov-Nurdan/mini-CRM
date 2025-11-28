from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import database, models, schemas, crud, distribution
from typing import List
import uvicorn

app = FastAPI(title="Mini CRM - Lead distribution")

models.Base.metadata.create_all(bind=database.engine)

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/operators", response_model=schemas.OperatorRead)
def create_operator(op_in: schemas.OperatorCreate, db: Session = Depends(get_db)):
    exists = db.query(models.Operator).filter_by(name=op_in.name).first()
    if exists:
        raise HTTPException(status_code=400, detail="operator with this name exists")
    return crud.create_operator(db, op_in)

@app.get("/operators", response_model=List[schemas.OperatorRead])
def list_operators(db: Session = Depends(get_db)):
    return crud.list_operators(db)

@app.patch("/operators/{operator_id}", response_model=schemas.OperatorRead)
def patch_operator(operator_id: int, op_in: schemas.OperatorCreate, db: Session = Depends(get_db)):
    op = crud.get_operator(db, operator_id)
    if not op:
        raise HTTPException(status_code=404, detail="operator not found")
    return crud.update_operator(db, op, name=op_in.name, active=op_in.active, max_active_leads=op_in.max_active_leads)

@app.post("/sources", response_model=schemas.SourceRead)
def create_source(src_in: schemas.SourceCreate, db: Session = Depends(get_db)):
    exists = crud.get_source_by_name(db, src_in.name)
    if exists:
        raise HTTPException(status_code=400, detail="source exists")
    return crud.create_source(db, src_in)

@app.get("/sources", response_model=List[schemas.SourceRead])
def list_sources(db: Session = Depends(get_db)):
    return crud.list_sources(db)

@app.post("/sources/{source_name}/assign")
def assign_operator(source_name: str, assign: schemas.OperatorSourceAssign, db: Session = Depends(get_db)):
    source = crud.get_source_by_name(db, source_name)
    if not source:
        raise HTTPException(status_code=404, detail="source not found")
    operator = crud.get_operator(db, assign.operator_id)
    if not operator:
        raise HTTPException(status_code=404, detail="operator not found")
    crud.assign_operator_to_source(db, source, operator, assign.weight)
    return {"ok": True}

@app.post("/contacts", response_model=schemas.ContactRead)
def register_contact(c_in: schemas.ContactCreate, db: Session = Depends(get_db)):
    lead = crud.get_or_create_lead(db, c_in.external_id)
    source = crud.get_source_by_name(db, c_in.source_name)
    if not source:
        source = crud.create_source(db, schemas.SourceCreate(name=c_in.source_name))

    operator = distribution.pick_operator_for_source(db, source)
    contact = crud.create_contact(db, lead, source, operator, c_in.payload)
    return contact

@app.get("/leads", response_model=List[schemas.LeadRead])
def list_leads(db: Session = Depends(get_db)):
    return crud.list_leads(db)

@app.get("/contacts", response_model=List[schemas.ContactRead])
def list_contacts(db: Session = Depends(get_db)):
    return crud.list_contacts(db)

@app.get("/stats")
def stats(db: Session = Depends(get_db)):
    ops = crud.list_operators(db)
    data = []
    for op in ops:
        load = crud.operator_active_load(db, op)
        data.append({"operator_id": op.id, "name": op.name, "active_load": load, "max": op.max_active_leads})
    return {"operators": data}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
