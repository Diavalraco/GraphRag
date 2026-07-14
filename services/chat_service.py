from sqlalchemy.ext.asyncio import AsyncSession

from graph.graph_service import GraphService
from llm.groq_client import GroqClient
from schemas import ChatRequest
from schemas import ChatResponse


class ChatService:
    def __init__(self, session: AsyncSession):
        self.graph_service = GraphService(session)
        self.llm = GroqClient()

    async def chat(self, payload: ChatRequest) -> ChatResponse:
        context, matched_provider_id, matched_providers = await self.graph_service.context_for_question(payload.message, payload.provider_id)
        answer = await self.llm.answer(payload.message, context)
        return ChatResponse(
            answer=answer,
            context=context,
            provider_id=matched_provider_id,
            matched_providers=matched_providers,
        )
