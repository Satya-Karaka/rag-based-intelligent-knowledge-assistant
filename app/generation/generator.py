import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


class RAGGenerator:

    def __init__(
        self,
        model_name="openai/gpt-oss-120b",
    ):
        self.client = Groq(
            api_key=os.getenv("GROQ_API_KEY"),
            base_url=os.getenv("GROQ_BASE_URL") or None,
            timeout=30.0,
            max_retries=0,
        )

        self.model_name = model_name

    def _build_context(self, contexts):

        context_blocks = []

        for index, context in enumerate(
            contexts,
            start=1,
        ):

            metadata = context.get(
                "metadata",
                {}
            )

            # Use the child-level excerpt when available; it is more focused
            # than the full parent chunk and reduces noise for the LLM.
            excerpt = context.get("_excerpt") or context.get("content", "")

            context_blocks.append(
                f"""SOURCE {index}
Document: {metadata.get("title", "N/A")} ({metadata.get("department", "N/A")})
ID: {metadata.get("document_id", "N/A")}

{excerpt}"""
            )

        return "\n\n---\n\n".join(context_blocks)

    def generate(
        self,
        query,
        contexts,
    ):

        if not contexts:
            return {
                "answer": (
                    "I could not find sufficient information "
                    "in the available TechNova knowledge base."
                ),
                "sources": [],
            }

        context_text = self._build_context(
            contexts
        )

        system_prompt = """You are TechNova AI, an enterprise knowledge assistant.

Answer the user's question using ONLY the information in the retrieved sources below.

RULES:
1. Answer ONLY from the retrieved sources. Never invent facts.
2. Be direct and concise. Do not copy whole paragraphs.
3. If the question is a definition, give a 1-2 sentence definition.
4. If the question asks for steps or a list, use bullet points.
5. If the question is simple, answer in 2-4 sentences maximum.
6. If the question is technical, give enough detail to be useful — but stay on topic.
7. Never reproduce an entire document section verbatim.
8. If the sources do not contain the answer, say: "I don't have enough information on that topic in the knowledge base."
9. Cite the source document title at the end when relevant, e.g. (Source: Document Title).
"""

        user_prompt = f"""Retrieved sources:

{context_text}

Question: {query}

Give a concise, accurate answer based only on the sources above."""

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            temperature=0,
        )

        answer = response.choices[0].message.content

        sources = []

        for context in contexts:

            metadata = context.get(
                "metadata",
                {}
            )

            sources.append(
                {
                    "document_id": metadata.get(
                        "document_id"
                    ),
                    "title": metadata.get(
                        "title"
                    ),
                    "section": metadata.get(
                        "section"
                    ),
                }
            )

        return {
            "answer": answer,
            "sources": sources,
        }
