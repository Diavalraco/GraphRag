from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models import Base


class Provider(Base):
    __tablename__ = "providers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), index=True)
    npi: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    state: Mapped[str] = mapped_column(String(2), index=True)
    email: Mapped[str] = mapped_column(String(180))
    phone: Mapped[str] = mapped_column(String(40))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    license: Mapped["License"] = relationship(back_populates="provider", uselist=False, cascade="all, delete-orphan")
    oig_record: Mapped["OIGRecord"] = relationship(back_populates="provider", uselist=False, cascade="all, delete-orphan")
    npdb_record: Mapped["NPDBRecord"] = relationship(back_populates="provider", uselist=False, cascade="all, delete-orphan")
    credentialing_status: Mapped["CredentialingStatus"] = relationship(back_populates="provider", uselist=False, cascade="all, delete-orphan")
    hospitals: Mapped[list["ProviderHospital"]] = relationship(back_populates="provider", cascade="all, delete-orphan")
    specialties: Mapped[list["ProviderSpecialty"]] = relationship(back_populates="provider", cascade="all, delete-orphan")
    insurances: Mapped[list["ProviderInsurance"]] = relationship(back_populates="provider", cascade="all, delete-orphan")
    timeline_events: Mapped[list["CredentialingTimelineEvent"]] = relationship(back_populates="provider", cascade="all, delete-orphan", order_by="CredentialingTimelineEvent.event_date")


class License(Base):
    __tablename__ = "licenses"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), unique=True, index=True)
    number: Mapped[str] = mapped_column(String(40), unique=True)
    state: Mapped[str] = mapped_column(String(2), index=True)
    board: Mapped[str] = mapped_column(String(160))
    status: Mapped[str] = mapped_column(String(40), index=True)
    issue_date: Mapped[date] = mapped_column(Date)
    expiration_date: Mapped[date] = mapped_column(Date, index=True)

    provider: Mapped["Provider"] = relationship(back_populates="license")


class Hospital(Base):
    __tablename__ = "hospitals"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    city: Mapped[str] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(2), index=True)

    providers: Mapped[list["ProviderHospital"]] = relationship(back_populates="hospital")


class Specialty(Base):
    __tablename__ = "specialties"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)

    providers: Mapped[list["ProviderSpecialty"]] = relationship(back_populates="specialty")


class Insurance(Base):
    __tablename__ = "insurances"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    payer_id: Mapped[str] = mapped_column(String(40), unique=True)

    providers: Mapped[list["ProviderInsurance"]] = relationship(back_populates="insurance")


class ProviderHospital(Base):
    __tablename__ = "provider_hospitals"
    __table_args__ = (UniqueConstraint("provider_id", "hospital_id", name="uq_provider_hospital"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), index=True)
    hospital_id: Mapped[int] = mapped_column(ForeignKey("hospitals.id"), index=True)
    role: Mapped[str] = mapped_column(String(80))
    start_date: Mapped[date] = mapped_column(Date)

    provider: Mapped["Provider"] = relationship(back_populates="hospitals")
    hospital: Mapped["Hospital"] = relationship(back_populates="providers")


class ProviderSpecialty(Base):
    __tablename__ = "provider_specialties"
    __table_args__ = (UniqueConstraint("provider_id", "specialty_id", name="uq_provider_specialty"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), index=True)
    specialty_id: Mapped[int] = mapped_column(ForeignKey("specialties.id"), index=True)
    board_certified: Mapped[str] = mapped_column(String(10))

    provider: Mapped["Provider"] = relationship(back_populates="specialties")
    specialty: Mapped["Specialty"] = relationship(back_populates="providers")


class ProviderInsurance(Base):
    __tablename__ = "provider_insurances"
    __table_args__ = (UniqueConstraint("provider_id", "insurance_id", name="uq_provider_insurance"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), index=True)
    insurance_id: Mapped[int] = mapped_column(ForeignKey("insurances.id"), index=True)
    network_status: Mapped[str] = mapped_column(String(40), index=True)

    provider: Mapped["Provider"] = relationship(back_populates="insurances")
    insurance: Mapped["Insurance"] = relationship(back_populates="providers")


class OIGRecord(Base):
    __tablename__ = "oig_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(40), index=True)
    verification_date: Mapped[date] = mapped_column(Date)
    details: Mapped[str] = mapped_column(Text)

    provider: Mapped["Provider"] = relationship(back_populates="oig_record")


class NPDBRecord(Base):
    __tablename__ = "npdb_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(40), index=True)
    report_count: Mapped[int] = mapped_column(default=0)
    last_report_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    details: Mapped[str] = mapped_column(Text)

    provider: Mapped["Provider"] = relationship(back_populates="npdb_record")


class CredentialingStatus(Base):
    __tablename__ = "credentialing_statuses"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(40), index=True)
    decision_reason: Mapped[str] = mapped_column(Text)
    verification_summary: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    provider: Mapped["Provider"] = relationship(back_populates="credentialing_status")


class CredentialingTimelineEvent(Base):
    __tablename__ = "credentialing_timeline_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("providers.id"), index=True)
    event_date: Mapped[date] = mapped_column(Date, index=True)
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text)

    provider: Mapped["Provider"] = relationship(back_populates="timeline_events")


class GraphRelationship(Base):
    __tablename__ = "graph_relationships"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_type: Mapped[str] = mapped_column(String(60), index=True)
    source_id: Mapped[int] = mapped_column(index=True)
    source_label: Mapped[str] = mapped_column(String(180), index=True)
    relationship_type: Mapped[str] = mapped_column(String(80), index=True)
    target_type: Mapped[str] = mapped_column(String(60), index=True)
    target_id: Mapped[int] = mapped_column(index=True)
    target_label: Mapped[str] = mapped_column(String(180), index=True)
