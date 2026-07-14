from models import Provider
from schemas import ProviderDetail
from schemas import ProviderSummary
from schemas.entities import HospitalRead
from schemas.entities import InsuranceRead
from schemas.entities import SpecialtyRead


def provider_summary(provider: Provider) -> ProviderSummary:
    primary_specialty = provider.specialties[0].specialty.name if provider.specialties else None
    primary_hospital = provider.hospitals[0].hospital.name if provider.hospitals else None
    return ProviderSummary(
        id=provider.id,
        name=provider.name,
        npi=provider.npi,
        state=provider.state,
        license_status=provider.license.status if provider.license else None,
        credentialing_status=provider.credentialing_status.status if provider.credentialing_status else None,
        primary_specialty=primary_specialty,
        primary_hospital=primary_hospital,
        oig_status=provider.oig_record.status if provider.oig_record else None,
        npdb_status=provider.npdb_record.status if provider.npdb_record else None,
    )


def provider_detail(provider: Provider) -> ProviderDetail:
    return ProviderDetail(
        id=provider.id,
        name=provider.name,
        npi=provider.npi,
        state=provider.state,
        email=provider.email,
        phone=provider.phone,
        created_at=provider.created_at,
        license=provider.license,
        hospitals=[
            HospitalRead(
                id=item.hospital.id,
                name=item.hospital.name,
                city=item.hospital.city,
                state=item.hospital.state,
                role=item.role,
                start_date=item.start_date,
            )
            for item in provider.hospitals
        ],
        specialties=[
            SpecialtyRead(id=item.specialty.id, name=item.specialty.name, board_certified=item.board_certified)
            for item in provider.specialties
        ],
        insurances=[
            InsuranceRead(
                id=item.insurance.id,
                name=item.insurance.name,
                payer_id=item.insurance.payer_id,
                network_status=item.network_status,
            )
            for item in provider.insurances
        ],
        oig_record=provider.oig_record,
        npdb_record=provider.npdb_record,
        credentialing_status=provider.credentialing_status,
        timeline_events=provider.timeline_events,
    )
