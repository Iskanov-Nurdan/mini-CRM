from sqlalchemy.orm import Session
import models, schemas
from typing import List, Optional

def create_operator(db: Session, op_in: schemas.OperatorCreate) -> models.Operator:
    op = models.Operator(name=op_in.name, active=op_in.active, max_active_leads=op_in.max_active_leads)
    db.add(op)
    db.commit()
    db.refresh(op)
    return op

def list_operators(db: Session) -> List[models.Operator]:
    return db.query(models.Operator).all()

def get_operator(db: Session, operator_id: int) -> Optional[models.Operator]:
    return db.query(models.Operator).filter(models.Operator.id == operator_id).first()

def update_operator(db: Session, operator: models.Operator, **fields):
    for k, v in fields.items():
        setattr(operator, k, v)
    db.add(operator)
    db.commit()
    db.refresh(operator)
    return operator

def create_source(db: Session, src_in: schemas.SourceCreate) -> models.Source:
    src = models.Source(name=src_in.name)
    db.add(src)
    db.commit()
    db.refresh(src)
    return src

def get_source_by_name(db: Session, name: str) -> Optional[models.Source]:
    return db.query(models.Source).filter(models.Source.name == name).first()

def list_sources(db: Session):
    return db.query(models.Source).all()

def assign_operator_to_source(db: Session, source: models.Source, operator: models.Operator, weight: int):
    existing = db.query(models.OperatorSource).filter_by(operator_id=operator.id, source_id=source.id).first()
    if existing:
        existing.weight = weight
    else:
        os = models.OperatorSource(operator_id=operator.id, source_id=source.id, weight=weight)
        db.add(os)
    db.commit()

def get_operator_sources_for_source(db: Session, source: models.Source):
    return db.query(models.OperatorSource).filter_by(source_id=source.id).all()

def get_or_create_lead(db: Session, external_id: str, name: Optional[str] = None):
    lead = db.query(models.Lead).filter_by(external_id=external_id).first()
    if lead:
        return lead
    lead = models.Lead(external_id=external_id, name=name)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead

def list_leads(db: Session):
    return db.query(models.Lead).all()

def create_contact(db: Session, lead: models.Lead, source: Optional[models.Source], operator: Optional[models.Operator], payload: Optional[str]):
    c = models.Contact(lead_id=lead.id, source_id=source.id if source else None, operator_id=operator.id if operator else None, payload=payload, active=True)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

def list_contacts(db: Session):
    return db.query(models.Contact).all()

def operator_active_load(db: Session, operator: models.Operator) -> int:
    return db.query(models.Contact).filter_by(operator_id=operator.id, active=True).count()
