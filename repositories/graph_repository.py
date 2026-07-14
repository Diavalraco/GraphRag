from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from models import GraphRelationship


class GraphRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def relationships_for_node(self, node_type: str, node_id: int) -> list[GraphRelationship]:
        stmt = select(GraphRelationship).where(
            or_(
                (GraphRelationship.source_type == node_type) & (GraphRelationship.source_id == node_id),
                (GraphRelationship.target_type == node_type) & (GraphRelationship.target_id == node_id),
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def relationships_for_provider(self, provider_id: int) -> list[GraphRelationship]:
        result = await self.session.execute(
            select(GraphRelationship).where(GraphRelationship.source_type == "provider", GraphRelationship.source_id == provider_id)
        )
        return list(result.scalars().all())
