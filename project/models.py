from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)  # candidate / project_owner
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    profile = relationship("CandidateProfile", back_populates="user", uselist=False)
    requirements = relationship("Requirement", back_populates="owner")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)


class CandidateProfile(Base):
    __tablename__ = "candidate_profile"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    phone = Column(String)
    location = Column(String)

    user = relationship("User", back_populates="profile")
    resume = relationship("Resume", back_populates="candidate", uselist=False)


class Resume(Base):
    __tablename__ = "resume"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidate_profile.id"), unique=True, nullable=False)
    summary = Column(Text)
    education = Column(Text)
    experience_years = Column(Integer)
    projects = Column(Text)
    certifications = Column(Text)

    l1_skills = Column(String, nullable=False)   # CSV of skill_ids
    l2_skills = Column(String)
    l3_skills = Column(String)
    soft_skills = Column(String)

    candidate = relationship("CandidateProfile", back_populates="resume")
    matches = relationship("Match", back_populates="resume")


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

    owner = relationship("User", back_populates="requirements")
    matches = relationship("Match", back_populates="requirement")


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    requirement_id = Column(Integer, ForeignKey("requirements.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resume.id"), nullable=False)

    score = Column(Float, nullable=False)
    status = Column(String, default="pending")  # pending / shortlisted / allocated
    interview_link = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    requirement = relationship("Requirement", back_populates="matches")
    resume = relationship("Resume", back_populates="matches")
