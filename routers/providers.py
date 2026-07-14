from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from schemas import CredentialingResponse
from schemas import ProviderDetail
from schemas import ProviderSummary
from services.provider_service import ProviderService


router = APIRouter(tags=["providers"])


@router.get("/providers", response_model=list[ProviderSummary])
async def list_providers(db: AsyncSession = Depends(get_db)) -> list[ProviderSummary]:
    return await ProviderService(db).list_providers()


@router.get("/providers/{provider_id}", response_model=ProviderDetail)
async def get_provider(provider_id: int, db: AsyncSession = Depends(get_db)) -> ProviderDetail:
    return await ProviderService(db).get_provider(provider_id)


@router.get("/credentialing-status/{provider_id}", response_model=CredentialingResponse)
async def credentialing_status(provider_id: int, db: AsyncSession = Depends(get_db)) -> CredentialingResponse:
    return await ProviderService(db).get_credentialing_status(provider_id)


@router.get("/search", response_model=list[ProviderSummary])
async def search(
    q: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None, min_length=2, max_length=2),
    specialty: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    insurance: Optional[str] = Query(default=None),
    hospital: Optional[str] = Query(default=None),
    license_status: Optional[str] = Query(default=None),
    oig_status: Optional[str] = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> list[ProviderSummary]:
    return await ProviderService(db).search(q, state, specialty, status, insurance, hospital, license_status, oig_status)
