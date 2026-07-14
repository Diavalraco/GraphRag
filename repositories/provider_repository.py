from __future__ import annotations

from typing import Optional

from sqlalchemy import Select, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models import CredentialingStatus
from models import Hospital
from models import Insurance
from models import License
from models import OIGRecord
from models import Provider
from models import ProviderHospital
from models import ProviderInsurance
from models import ProviderSpecialty
from models import Specialty


class ProviderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def detail_options(self) -> list:
        return [
            selectinload(Provider.license),
            selectinload(Provider.oig_record),
            selectinload(Provider.npdb_record),
            selectinload(Provider.credentialing_status),
            selectinload(Provider.timeline_events),
            selectinload(Provider.hospitals).selectinload(ProviderHospital.hospital),
            selectinload(Provider.specialties).selectinload(ProviderSpecialty.specialty),
            selectinload(Provider.insurances).selectinload(ProviderInsurance.insurance),
        ]

    async def list(self) -> list[Provider]:
        result = await self.session.execute(select(Provider).options(*self.detail_options()).order_by(Provider.name))
        return list(result.scalars().unique().all())

    async def get(self, provider_id: int) -> Optional[Provider]:
        result = await self.session.execute(select(Provider).where(Provider.id == provider_id).options(*self.detail_options()))
        return result.scalars().unique().first()

    async def find_by_name_in_text(self, text: str) -> Optional[Provider]:
        providers = await self.list()
        lower_text = text.lower()
        ranked = sorted(providers, key=lambda provider: len(provider.name), reverse=True)
        for provider in ranked:
            if provider.name.lower() in lower_text:
                return provider
            short_name = provider.name.lower().replace("dr. ", "")
            if short_name in lower_text:
                return provider
        return None

    async def search(
        self,
        q: Optional[str] = None,
        state: Optional[str] = None,
        specialty: Optional[str] = None,
        status: Optional[str] = None,
        insurance: Optional[str] = None,
        hospital: Optional[str] = None,
        license_status: Optional[str] = None,
        oig_status: Optional[str] = None,
    ) -> list[Provider]:
        stmt: Select[tuple[Provider]] = select(Provider).options(*self.detail_options()).distinct()
        if q:
            pattern = f"%{q}%"
            stmt = stmt.outerjoin(License).where(or_(Provider.name.ilike(pattern), Provider.npi.ilike(pattern), License.number.ilike(pattern)))
        if state:
            stmt = stmt.where(Provider.state == state.upper())
        if specialty:
            stmt = stmt.join(ProviderSpecialty).join(Specialty).where(Specialty.name.ilike(f"%{specialty}%"))
        if status:
            stmt = stmt.join(CredentialingStatus).where(CredentialingStatus.status.ilike(f"%{status}%"))
        if insurance:
            stmt = stmt.join(ProviderInsurance).join(Insurance).where(Insurance.name.ilike(f"%{insurance}%"))
        if hospital:
            stmt = stmt.join(ProviderHospital).join(Hospital).where(Hospital.name.ilike(f"%{hospital}%"))
        if license_status:
            stmt = stmt.join(License).where(License.status.ilike(f"%{license_status}%"))
        if oig_status:
            stmt = stmt.join(OIGRecord).where(OIGRecord.status.ilike(f"%{oig_status}%"))
        result = await self.session.execute(stmt.order_by(Provider.name))
        return list(result.scalars().unique().all())
