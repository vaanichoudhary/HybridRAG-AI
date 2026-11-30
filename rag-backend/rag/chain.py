from functools import lru_cache

from langchain_groq import ChatGroq

from app.config import GROQ_API_KEY
from rag.prompt import get_prompt
from rag.reranker import get_reranker
from rag.retriever import HybridRetriever


@lru_cache(maxsize=1)
def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        groq_api_key=GROQ_API_KEY,
    )


class RagChain:
    def __init__(self, vectorstore, all_docs):
        self.retriever = HybridRetriever(vectorstore, all_docs)
        self.reranker = get_reranker()
        self.llm = get_llm()
        self.prompt_template = get_prompt()

    def _build_prompt(self, query: str) -> str:
        docs = self.retriever.hybrid_search(query)
        docs = self.reranker.rerank(query, docs)
        context = "\n\n".join(doc.page_content for doc in docs)
        return self.prompt_template.format(context=context, question=query)

    def ask(self, query: str) -> str:
        prompt = self._build_prompt(query)
        response = self.llm.invoke(prompt)
        return response.content

    def stream(self, query: str):
        prompt = self._build_prompt(query)
        for chunk in self.llm.stream(prompt):
            if chunk.content:
                yield chunk.content


def build_chain(vectorstore, all_docs) -> RagChain:
    return RagChain(vectorstore, all_docs)
