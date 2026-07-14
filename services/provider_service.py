from __future__ import annotations

from typing import Optional

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from repositories.provider_repository import ProviderRepository
from schemas import CredentialingResponse
from schemas import ProviderDetail
from schemas import ProviderSummary
from services.provider_serializers import provider_detail
from services.provider_serializers import provider_summary


class ProviderService:
    def __init__(self, session: AsyncSession):
        self.repository = ProviderRepository(session)

    async def list_providers(self) -> list[ProviderSummary]:
        providers = await self.repository.list()
        return [provider_summary(provider) for provider in providers]

    async def get_provider(self, provider_id: int) -> ProviderDetail:
        provider = await self.repository.get(provider_id)
        if not provider:
            raise HTTPException(status_code=404, detail="Provider not found")
        return provider_detail(provider)

    async def get_credentialing_status(self, provider_id: int) -> CredentialingResponse:
        provider = await self.repository.get(provider_id)
        if not provider:
            raise HTTPException(status_code=404, detail="Provider not found")
        return CredentialingResponse(provider_id=provider.id, status=provider.credentialing_status, timeline=provider.timeline_events)

    async def search(
        self,
        q: Optional[str],
        state: Optional[str],
        specialty: Optional[str],
        status: Optional[str],
        insurance: Optional[str],
        hospital: Optional[str],
        license_status: Optional[str],
        oig_status: Optional[str],
    ) -> list[ProviderSummary]:
        providers = await self.repository.search(q, state, specialty, status, insurance, hospital, license_status, oig_status)
        return [provider_summary(provider) for provider in providers]
