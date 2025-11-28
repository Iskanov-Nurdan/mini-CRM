from sqlalchemy import (
    Column, Integer, String, Boolean, ForeignKey, Table, UniqueConstraint
)
from sqlalchemy.orm import relationship
from database import Base


class OperatorSource(Base):
    __tablename__ = "operator_source"
    id = Column(Integer, primary_key=True, index=True)
    operator_id = Column(Integer, ForeignKey("operators.id", ondelete="CASCADE"))
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="CASCADE"))
    weight = Column(Integer, default=0)

class Operator(Base):
    __tablename__ = "operators"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    active = Column(Boolean, default=True)
    max_active_leads = Column(Integer, default=5)

   
    operator_sources = relationship("OperatorSource", backref="operator", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="operator")

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, index=True)  
    name = Column(String, nullable=True)

    __table_args__ = (UniqueConstraint("external_id", name="uq_lead_external"),)

    contacts = relationship("Contact", back_populates="lead")

class Source(Base):
    __tablename__ = "sources"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)

    operator_sources = relationship("OperatorSource", backref="source", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="source")

class Contact(Base):
    __tablename__ = "contacts"
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"))
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="SET NULL"), nullable=True)
    operator_id = Column(Integer, ForeignKey("operators.id", ondelete="SET NULL"), nullable=True)
    payload = Column(String, nullable=True)  
    active = Column(Boolean, default=True) 

    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")
