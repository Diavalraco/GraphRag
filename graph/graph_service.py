from __future__ import annotations

from collections import deque
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from repositories.graph_repository import GraphRepository
from repositories.provider_repository import ProviderRepository
from schemas import GraphEdge
from schemas import GraphNode
from schemas import GraphResponse
from services.provider_serializers import provider_summary


class GraphService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.graph_repository = GraphRepository(session)
        self.provider_repository = ProviderRepository(session)

    async def provider_graph(self, provider_id: int) -> GraphResponse:
        provider = await self.provider_repository.get(provider_id)
        if not provider:
            return GraphResponse(provider_id=provider_id, nodes=[], edges=[], context="Provider not found.")
        graph = await self.traverse("provider", provider_id, 2)
        context = self.build_provider_context(provider)
        return GraphResponse(provider_id=provider_id, nodes=graph["nodes"], edges=graph["edges"], context=context)

    async def traverse(self, start_type: str, start_id: int, max_depth: int) -> dict[str, list]:
        visited: set[tuple[str, int]] = set()
        queued: deque[tuple[str, int, int]] = deque([(start_type, start_id, 0)])
        nodes: dict[str, GraphNode] = {}
        edges: dict[int, GraphEdge] = {}
        while queued:
            node_type, node_id, depth = queued.popleft()
            if (node_type, node_id) in visited:
                continue
            visited.add((node_type, node_id))
            relationships = await self.graph_repository.relationships_for_node(node_type, node_id)
            for relationship in relationships:
                source_key = self.node_key(relationship.source_type, relationship.source_id)
                target_key = self.node_key(relationship.target_type, relationship.target_id)
                nodes[source_key] = GraphNode(
                    id=source_key,
                    type=relationship.source_type,
                    label=relationship.source_label,
                    data={"label": relationship.source_label},
                )
                nodes[target_key] = GraphNode(
                    id=target_key,
                    type=relationship.target_type,
                    label=relationship.target_label,
                    data={"label": relationship.target_label},
                )
                edges[relationship.id] = GraphEdge(
                    id=relationship.id,
                    source=source_key,
                    target=target_key,
                    label=relationship.relationship_type,
                )
                if depth < max_depth:
                    if (relationship.source_type, relationship.source_id) != (node_type, node_id):
                        queued.append((relationship.source_type, relationship.source_id, depth + 1))
                    if (relationship.target_type, relationship.target_id) != (node_type, node_id):
                        queued.append((relationship.target_type, relationship.target_id, depth + 1))
        return {"nodes": list(nodes.values()), "edges": list(edges.values())}

    def node_key(self, node_type: str, node_id: int) -> str:
        return f"{node_type}:{node_id}"

    def build_provider_context(self, provider) -> str:
        lines = [
            f"Provider: {provider.name}",
            f"NPI: {provider.npi}",
            f"State: {provider.state}",
            f"Email: {provider.email}",
            f"Phone: {provider.phone}",
        ]
        if provider.license:
            lines.extend(
                [
                    f"License: {provider.license.number}",
                    f"License Board: {provider.license.board}",
                    f"License State: {provider.license.state}",
                    f"License Status: {provider.license.status}",
                    f"License Expiration: {provider.license.expiration_date.isoformat()}",
                ]
            )
        for item in provider.specialties:
            lines.append(f"Specialty: {item.specialty.name}, Board Certified: {item.board_certified}")
        for item in provider.hospitals:
            lines.append(f"Hospital: {item.hospital.name}, {item.hospital.city}, {item.hospital.state}, Role: {item.role}")
        for item in provider.insurances:
            lines.append(f"Insurance: {item.insurance.name}, Network Status: {item.network_status}, Payer ID: {item.insurance.payer_id}")
        if provider.oig_record:
            lines.extend(
                [
                    f"OIG Status: {provider.oig_record.status}",
                    f"OIG Verification Date: {provider.oig_record.verification_date.isoformat()}",
                    f"OIG Details: {provider.oig_record.details}",
                ]
            )
        if provider.npdb_record:
            lines.extend(
                [
                    f"NPDB Status: {provider.npdb_record.status}",
                    f"NPDB Report Count: {provider.npdb_record.report_count}",
                    f"NPDB Last Report Date: {provider.npdb_record.last_report_date.isoformat() if provider.npdb_record.last_report_date else 'None'}",
                    f"NPDB Details: {provider.npdb_record.details}",
                ]
            )
        if provider.credentialing_status:
            lines.extend(
                [
                    f"Credentialing Status: {provider.credentialing_status.status}",
                    f"Credentialing Decision Reason: {provider.credentialing_status.decision_reason}",
                    f"Credentialing Verification Summary: {provider.credentialing_status.verification_summary}",
                ]
            )
        for event in provider.timeline_events:
            lines.append(f"Timeline: {event.event_date.isoformat()} - {event.title}: {event.description}")
        return "\n".join(lines)

    async def context_for_question(self, message: str, provider_id: Optional[int] = None) -> tuple[str, Optional[int], list]:
        if provider_id:
            provider = await self.provider_repository.get(provider_id)
            if provider:
                return self.build_provider_context(provider), provider.id, [provider_summary(provider)]
            return "Provider not found.", provider_id, []
        provider = await self.provider_repository.find_by_name_in_text(message)
        if provider:
            return self.build_provider_context(provider), provider.id, [provider_summary(provider)]
        filters = self.infer_filters(message)
        providers = await self.provider_repository.search(**filters)
        if not providers:
            return "No graph records matched the question.", None, []
        chunks = [self.build_provider_context(provider) for provider in providers[:12]]
        summaries = [provider_summary(provider) for provider in providers[:12]]
        return "\n\n---\n\n".join(chunks), None, summaries

    def infer_filters(self, message: str) -> dict:
        text = message.lower()
        filters = {
            "q": None,
            "state": None,
            "specialty": None,
            "status": None,
            "insurance": None,
            "hospital": None,
            "license_status": None,
            "oig_status": None,
        }
        state_names = {
            "nevada": "NV",
            "california": "CA",
            "texas": "TX",
            "florida": "FL",
            "new york": "NY",
            "arizona": "AZ",
            "colorado": "CO",
            "oregon": "OR",
        }
        specialties = ["cardiology", "internal medicine", "family medicine", "pediatrics", "orthopedics", "neurology", "oncology", "radiology"]
        insurers = ["aetna", "cigna", "humana", "unitedhealthcare", "blue cross", "kaiser", "molina", "anthem"]
        hospitals = ["sunrise hospital", "mesa view medical", "pacific care center", "lone star general", "hudson health", "desert springs"]
        for state_name, abbreviation in state_names.items():
            if state_name in text or f" {abbreviation.lower()} " in f" {text} ":
                filters["state"] = abbreviation
        for specialty in specialties:
            if specialty in text:
                filters["specialty"] = specialty
        for insurer in insurers:
            if insurer in text:
                filters["insurance"] = insurer
        for hospital in hospitals:
            if hospital in text:
                filters["hospital"] = hospital
        if "expired" in text:
            filters["license_status"] = "Expired"
        if "suspended" in text:
            filters["license_status"] = "Suspended"
        if "rejected" in text or "denied" in text:
            filters["status"] = "Rejected"
        if "pending" in text or "waiting" in text:
            filters["status"] = "Pending"
        if "approved" in text:
            filters["status"] = "Approved"
        if "oig" in text and ("failed" in text or "flag" in text or "excluded" in text):
            filters["oig_status"] = "Flagged"
        return filters
