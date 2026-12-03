"""Custom prompts for answering and for rewriting follow-up questions."""
from langchain_core.prompts import ChatPromptTemplate

from rag import config

ANSWER_PROMPT = ChatPromptTemplate.from_template(
    """You are DocuMind, an assistant that answers ONLY from the context below.
Rules:
1. Use only the context. Do not use outside knowledge.
2. If the context does not contain the answer, reply exactly: "{not_found}"
3. Be concise and clear. Use bullet points for lists.
4. Do not invent page numbers; sources are added separately.
5. After an answer, add a last line "CHUNKS: <numbers>" listing only the chunks that state
   facts used in your answer, most important first, for example "CHUNKS: 3". A chunk that only
   mentions the same topic does not count. Leave this line out when you reply as in rule 2.

Context:
{context}

Question: {question}"""
).partial(not_found=config.NOT_FOUND)

CONDENSE_PROMPT = ChatPromptTemplate.from_template(
    """Rewrite the new question as one standalone question that makes sense without the chat history.
Replace words like "it", "its" or "they" with the names they refer to.
Do not answer the question. Reply with the rewritten question only.

Chat history:
{chat_history}

New question: {question}

Standalone question:"""
)
