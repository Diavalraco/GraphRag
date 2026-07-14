import asyncio
from datetime import date, timedelta

from database import AsyncSessionLocal, engine
from models import Base
from models import CredentialingStatus
from models import CredentialingTimelineEvent
from models import GraphRelationship
from models import Hospital
from models import Insurance
from models import License
from models import NPDBRecord
from models import OIGRecord
from models import Provider
from models import ProviderHospital
from models import ProviderInsurance
from models import ProviderSpecialty
from models import Specialty


first_names = [
    "John",
    "Maya",
    "Avery",
    "Sofia",
    "Ethan",
    "Priya",
    "Noah",
    "Lena",
    "Owen",
    "Amara",
    "Daniel",
    "Iris",
    "Samuel",
    "Nina",
    "Caleb",
    "Elena",
    "Julian",
    "Zara",
    "Marcus",
    "Hannah",
    "Ravi",
    "Grace",
    "Miles",
    "Leah",
    "Victor",
    "Anika",
    "Adrian",
    "Mina",
    "Oscar",
    "Tara",
    "Felix",
    "Keira",
    "Arjun",
    "Diana",
    "Mateo",
    "Chloe",
    "Isaac",
    "Sara",
    "Theo",
    "Laila",
    "Nolan",
    "Meera",
    "Jonah",
    "Rhea",
    "Elias",
    "Camila",
    "Nikhil",
    "Naomi",
    "Wesley",
    "Aisha",
]

last_names = [
    "Smith",
    "Patel",
    "Morgan",
    "Rivera",
    "Chen",
    "Shah",
    "Brooks",
    "Khan",
    "Bennett",
    "Okafor",
    "Kim",
    "Lopez",
    "Reed",
    "Das",
    "Hughes",
    "Garcia",
    "Price",
    "Ali",
    "Coleman",
    "Nguyen",
    "Rao",
    "Bell",
    "Murphy",
    "Kapoor",
    "Foster",
    "Menon",
    "Hayes",
    "Iyer",
    "Warren",
    "Sethi",
    "Ross",
    "Gill",
    "Nair",
    "Stone",
    "Vega",
    "Young",
    "Ford",
    "Bose",
    "Grant",
    "Malik",
    "West",
    "Pillai",
    "Fox",
    "Sen",
    "Ward",
    "Silva",
    "Mehta",
    "Page",
    "Blake",
    "Hassan",
]


async def reset_database() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


async def seed() -> None:
    await reset_database()
    async with AsyncSessionLocal() as session:
        hospitals = [
            Hospital(name="Sunrise Hospital", city="Las Vegas", state="NV"),
            Hospital(name="Mesa View Medical", city="Phoenix", state="AZ"),
            Hospital(name="Pacific Care Center", city="San Diego", state="CA"),
            Hospital(name="Lone Star General", city="Austin", state="TX"),
            Hospital(name="Hudson Health", city="New York", state="NY"),
            Hospital(name="Desert Springs", city="Henderson", state="NV"),
            Hospital(name="Rocky Mountain Clinic", city="Denver", state="CO"),
            Hospital(name="Willamette Regional", city="Portland", state="OR"),
        ]
        specialties = [
            Specialty(name="Cardiology"),
            Specialty(name="Internal Medicine"),
            Specialty(name="Family Medicine"),
            Specialty(name="Pediatrics"),
            Specialty(name="Orthopedics"),
            Specialty(name="Neurology"),
            Specialty(name="Oncology"),
            Specialty(name="Radiology"),
        ]
        insurances = [
            Insurance(name="Aetna", payer_id="AETNA-100"),
            Insurance(name="Cigna", payer_id="CIGNA-200"),
            Insurance(name="Humana", payer_id="HUMANA-300"),
            Insurance(name="UnitedHealthcare", payer_id="UHC-400"),
            Insurance(name="Blue Cross", payer_id="BCBS-500"),
            Insurance(name="Kaiser", payer_id="KAISER-600"),
            Insurance(name="Molina", payer_id="MOLINA-700"),
            Insurance(name="Anthem", payer_id="ANTHEM-800"),
        ]
        session.add_all(hospitals + specialties + insurances)
        await session.flush()
        today = date.today()
        rejected_ids = {0, 7, 18, 29, 41}
        pending_ids = {3, 11, 22, 35, 46}
        expired_license_ids = {0, 5, 16, 27, 38}
        suspended_license_ids = {7, 24, 43}
        oig_flag_ids = {0, 18, 33, 41}
        npdb_report_ids = {0, 9, 18, 29, 37, 41}
        providers: list[Provider] = []
        for index in range(50):
            state = ["NV", "CA", "TX", "FL", "NY", "AZ", "CO", "OR"][index % 8]
            provider = Provider(
                name=f"Dr. {first_names[index]} {last_names[index]}",
                npi=f"18{index + 10000000}",
                state=state,
                email=f"{first_names[index].lower()}.{last_names[index].lower()}@credentialing.local",
                phone=f"+1-555-{200 + index:03d}-{7000 + index:04d}",
            )
            providers.append(provider)
            session.add(provider)
        await session.flush()
        for index, provider in enumerate(providers):
            hospital = hospitals[index % len(hospitals)]
            specialty = specialties[index % len(specialties)]
            secondary_insurance = insurances[(index + 3) % len(insurances)]
            primary_insurance = insurances[index % len(insurances)]
            if index in suspended_license_ids:
                license_status = "Suspended"
                expiration_date = today + timedelta(days=240)
            elif index in expired_license_ids:
                license_status = "Expired"
                expiration_date = today - timedelta(days=30 + index)
            else:
                license_status = "Active"
                expiration_date = today + timedelta(days=180 + index * 7)
            if index in rejected_ids:
                credentialing_status = "Rejected"
            elif index in pending_ids:
                credentialing_status = "Pending"
            else:
                credentialing_status = "Approved"
            oig_status = "Flagged" if index in oig_flag_ids else "Clear"
            npdb_status = "Reports Found" if index in npdb_report_ids else "Clear"
            report_count = 2 if index in {0, 18, 41} else 1 if index in npdb_report_ids else 0
            license_record = License(
                provider_id=provider.id,
                number=f"{provider.state}-MD-{90000 + index}",
                state=provider.state,
                board=f"{provider.state} Medical Board",
                status=license_status,
                issue_date=today - timedelta(days=1800 + index * 15),
                expiration_date=expiration_date,
            )
            oig_record = OIGRecord(
                provider_id=provider.id,
                status=oig_status,
                verification_date=today - timedelta(days=10 + index),
                details="Matched exclusion screening record requiring committee review." if oig_status == "Flagged" else "No exclusion record found in OIG screening.",
            )
            npdb_record = NPDBRecord(
                provider_id=provider.id,
                status=npdb_status,
                report_count=report_count,
                last_report_date=today - timedelta(days=220 + index) if report_count else None,
                details="Malpractice or adverse action report requires credentialing committee review." if report_count else "No NPDB reports found.",
            )
            if credentialing_status == "Rejected":
                reason = "Rejected because one or more verification checkpoints failed."
                summary = f"License {license_status}, OIG {oig_status}, NPDB {npdb_status}."
            elif credentialing_status == "Pending":
                reason = "Application is waiting for final committee review."
                summary = f"Primary source verification complete with license {license_status}, OIG {oig_status}, NPDB {npdb_status}."
            else:
                reason = "Approved after all required credentialing checks were completed."
                summary = f"License {license_status}, OIG {oig_status}, NPDB {npdb_status}."
            credentialing_record = CredentialingStatus(
                provider_id=provider.id,
                status=credentialing_status,
                decision_reason=reason,
                verification_summary=summary,
            )
            session.add_all(
                [
                    license_record,
                    ProviderHospital(provider_id=provider.id, hospital_id=hospital.id, role="Attending Physician", start_date=today - timedelta(days=900 + index * 6)),
                    ProviderSpecialty(provider_id=provider.id, specialty_id=specialty.id, board_certified="Yes" if index % 5 else "No"),
                    ProviderInsurance(provider_id=provider.id, insurance_id=primary_insurance.id, network_status="In Network"),
                    ProviderInsurance(provider_id=provider.id, insurance_id=secondary_insurance.id, network_status="Delegated Review" if index in pending_ids else "In Network"),
                    oig_record,
                    npdb_record,
                    credentialing_record,
                    CredentialingTimelineEvent(provider_id=provider.id, event_date=today - timedelta(days=45), title="Application Received", description="Credentialing packet was submitted for review."),
                    CredentialingTimelineEvent(provider_id=provider.id, event_date=today - timedelta(days=30), title="Primary Source Verification", description="License, OIG, NPDB, hospital, specialty, and payer records were checked."),
                    CredentialingTimelineEvent(provider_id=provider.id, event_date=today - timedelta(days=7), title=f"Credentialing {credentialing_status}", description=reason),
                ]
            )
            await session.flush()
            relationships = [
                GraphRelationship(source_type="provider", source_id=provider.id, source_label=provider.name, relationship_type="HAS_LICENSE", target_type="license", target_id=license_record.id, target_label=f"{license_record.number} {license_status}"),
                GraphRelationship(source_type="provider", source_id=provider.id, source_label=provider.name, relationship_type="AFFILIATED_WITH", target_type="hospital", target_id=hospital.id, target_label=hospital.name),
                GraphRelationship(source_type="provider", source_id=provider.id, source_label=provider.name, relationship_type="PRACTICES", target_type="specialty", target_id=specialty.id, target_label=specialty.name),
                GraphRelationship(source_type="provider", source_id=provider.id, source_label=provider.name, relationship_type="ACCEPTS", target_type="insurance", target_id=primary_insurance.id, target_label=primary_insurance.name),
                GraphRelationship(source_type="provider", source_id=provider.id, source_label=provider.name, relationship_type="ACCEPTS", target_type="insurance", target_id=secondary_insurance.id, target_label=secondary_insurance.name),
                GraphRelationship(source_type="provider", source_id=provider.id, source_label=provider.name, relationship_type="SCREENED_BY", target_type="oig", target_id=oig_record.id, target_label=f"OIG {oig_status}"),
                GraphRelationship(source_type="provider", source_id=provider.id, source_label=provider.name, relationship_type="CHECKED_IN", target_type="npdb", target_id=npdb_record.id, target_label=f"NPDB {npdb_status}"),
                GraphRelationship(source_type="provider", source_id=provider.id, source_label=provider.name, relationship_type="HAS_CREDENTIALING_STATUS", target_type="credentialing", target_id=credentialing_record.id, target_label=credentialing_status),
            ]
            session.add_all(relationships)
        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed())
