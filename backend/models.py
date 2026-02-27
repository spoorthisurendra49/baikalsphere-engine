from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from database import Base

class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True) # Maker, Checker, Admin

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(200))
    role_id = Column(Integer, ForeignKey("roles.id"))
    is_active = Column(Boolean, default=True)

    role = relationship("Role")

class Policy(Base):
    __tablename__ = "policies"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True)
    product = Column(String(100), index=True)
    status = Column(String(50), default="Draft") # Draft, Submitted, Approved, Rejected
    start_date = Column(DateTime)
    created_by_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User")
    sections = relationship("PolicySection", back_populates="policy", cascade="all, delete-orphan")
    versions = relationship("PolicyVersion", back_populates="policy", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="policy", cascade="all, delete-orphan")

class PolicySection(Base):
    __tablename__ = "policy_sections"
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id"))
    parent_id = Column(Integer, ForeignKey("policy_sections.id"), nullable=True) # Self-referential for Sub-tabs
    name = Column(String(255))
    order_index = Column(Integer, default=0)

    policy = relationship("Policy", back_populates="sections")
    fields = relationship("PolicyField", back_populates="section", cascade="all, delete-orphan")

class PolicyField(Base):
    __tablename__ = "policy_fields"
    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("policy_sections.id"))
    name = Column(String(255))
    field_type = Column(String(50)) # String, Number, Boolean, Select
    options = Column(JSON, nullable=True) # For Select type
    value = Column(String(255), nullable=True) # Current default value
    logic = Column(Text, nullable=True)
    note = Column(Text, nullable=True)

    section = relationship("PolicySection", back_populates="fields")

class PolicyVersion(Base):
    __tablename__ = "policy_versions"
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id"))
    version_number = Column(Integer)
    mongo_rule_tree_id = Column(String(50)) # Reference to MongoDB
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by_id = Column(Integer, ForeignKey("users.id"))

    policy = relationship("Policy", back_populates="versions")
    creator = relationship("User")

class Approval(Base):
    __tablename__ = "approvals"
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id"))
    checker_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String(50)) # Approved, Rejected
    comments = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    policy = relationship("Policy", back_populates="approvals")
    checker = relationship("User")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(255))
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
