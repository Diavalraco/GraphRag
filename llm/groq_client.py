from groq import AsyncGroq

from config import get_settings


class GroqClient:
    def __init__(self):
        self.settings = get_settings()
        self.client = AsyncGroq(api_key=self.settings.groq_api_key) if self.settings.groq_api_key else None

    async def answer(self, message: str, context: str) -> str:
        if not self.client:
            return "Groq API key is not configured. Add GROQ_API_KEY to your environment to enable AI answers. The graph context was retrieved successfully."
        completion = await self.client.chat.completions.create(
            model=self.settings.groq_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a Healthcare Credentialing Assistant. Answer ONLY using the supplied graph context. Never hallucinate. If information is unavailable, clearly state that.",
                },
                {
                    "role": "user",
                    "content": f"Graph context:\n{context}\n\nQuestion:\n{message}",
                },
            ],
            temperature=0.1,
            max_tokens=700,
        )
        return completion.choices[0].message.content or "No answer returned."
