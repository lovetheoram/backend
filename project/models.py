from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from .database import Base

# ---------------------- User ----------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)  # candidate / project_owner / admin
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    candidateProfile = relationship("CandidateProfile", back_populates="user", uselist=False)
    projectProfile = relationship("ProjectProfile", back_populates="user", uselist=False)
    requirements = relationship("Requirement", back_populates="owner")

# ---------------------- Skill ----------------------
class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

# ---------------------- Candidate Profile ----------------------
class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    phone = Column(String(20))
    location = Column(String(100))
    is_free = Column(Boolean, default=True)  # True if not allocated to a project
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="candidateProfile")
    resume = relationship("Resume", back_populates="candidate", uselist=False)

# ---------------------- Project Profile ----------------------
class ProjectProfile(Base):
    __tablename__ = "project_profiles"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    contact_person = Column(String(100))
    location = Column(String(100))
    is_active = Column(Boolean, default=True)  # Project is active or closed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="projectProfile")

# ---------------------- Resume ----------------------
class Resume(Base):
    __tablename__ = "resume"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidate_profiles.id"), unique=True, nullable=False)
    summary = Column(Text)
    education = Column(Text)
    experience_years = Column(Integer)
    projects = Column(Text)
    certifications = Column(Text)

    l1_skills = Column(String, nullable=False)   # CSV of skill_ids
    l2_skills = Column(String)
    l3_skills = Column(String)
    soft_skills = Column(String)

    # Relationships
    candidate = relationship("CandidateProfile", back_populates="resume")
    matches = relationship("Match", back_populates="resume")

# ---------------------- Requirement ----------------------
class Requirement(Base):
    __tablename__ = "requirements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)

    l1_skills = Column(String, nullable=False)   # CSV of skill_ids
    l2_skills = Column(String)
    l3_skills = Column(String)
    soft_skills = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner = relationship("User", back_populates="requirements")
    matches = relationship("Match", back_populates="requirement")

# ---------------------- Match ----------------------
class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    requirement_id = Column(Integer, ForeignKey("requirements.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resume.id"), nullable=False)

    score = Column(Float, nullable=False)
    status = Column(String, default="pending")  # pending / shortlisted / allocated
    interview_link = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    requirement = relationship("Requirement", back_populates="matches")
    resume = relationship("Resume", back_populates="matches")
