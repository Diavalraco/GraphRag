from __future__ import annotations

from datetime import date, datetime
from typing import Optional, Union

from pydantic import BaseModel, Field


class LicenseRead(BaseModel):
    id: int
    number: str
    state: str
    board: str
    status: str
    issue_date: date
    expiration_date: date

    model_config = {"from_attributes": True}


class HospitalRead(BaseModel):
    id: int
    name: str
    city: str
    state: str
    role: Optional[str] = None
    start_date: Optional[date] = None


class SpecialtyRead(BaseModel):
    id: int
    name: str
    board_certified: Optional[str] = None


class InsuranceRead(BaseModel):
    id: int
    name: str
    payer_id: str
    network_status: Optional[str] = None


class OIGRecordRead(BaseModel):
    id: int
    status: str
    verification_date: date
    details: str

    model_config = {"from_attributes": True}


class NPDBRecordRead(BaseModel):
    id: int
    status: str
    report_count: int
    last_report_date: Optional[date]
    details: str

    model_config = {"from_attributes": True}


class CredentialingStatusRead(BaseModel):
    id: int
    status: str
    decision_reason: str
    verification_summary: str
    updated_at: datetime

    model_config = {"from_attributes": True}


class CredentialingTimelineEventRead(BaseModel):
    id: int
    event_date: date
    title: str
    description: str

    model_config = {"from_attributes": True}


class ProviderSummary(BaseModel):
    id: int
    name: str
    npi: str
    state: str
    license_status: Optional[str]
    credentialing_status: Optional[str]
    primary_specialty: Optional[str]
    primary_hospital: Optional[str]
    oig_status: Optional[str]
    npdb_status: Optional[str]


class ProviderDetail(BaseModel):
    id: int
    name: str
    npi: str
    state: str
    email: str
    phone: str
    created_at: datetime
    license: Optional[LicenseRead]
    hospitals: list[HospitalRead]
    specialties: list[SpecialtyRead]
    insurances: list[InsuranceRead]
    oig_record: Optional[OIGRecordRead]
    npdb_record: Optional[NPDBRecordRead]
    credentialing_status: Optional[CredentialingStatusRead]
    timeline_events: list[CredentialingTimelineEventRead]


class GraphNode(BaseModel):
    id: str
    type: str
    label: str
    data: dict[str, Optional[Union[str, int]]]


class GraphEdge(BaseModel):
    id: int
    source: str
    target: str
    label: str


class GraphResponse(BaseModel):
    provider_id: int
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    context: str


class CredentialingResponse(BaseModel):
    provider_id: int
    status: Optional[CredentialingStatusRead]
    timeline: list[CredentialingTimelineEventRead]


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=1000)
    provider_id: Optional[int] = None


class ChatResponse(BaseModel):
    answer: str
    context: str
    provider_id: Optional[int] = None
    matched_providers: list[ProviderSummary]
