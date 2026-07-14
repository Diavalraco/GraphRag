from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from graph.graph_service import GraphService
from schemas import GraphResponse


router = APIRouter(tags=["relationships"])


@router.get("/relationships/{provider_id}", response_model=GraphResponse)
async def relationships(provider_id: int, db: AsyncSession = Depends(get_db)) -> GraphResponse:
    return await GraphService(db).provider_graph(provider_id)
