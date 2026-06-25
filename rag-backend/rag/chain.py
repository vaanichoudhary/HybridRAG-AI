from app.config import GROQ_API_KEY
from langchain_groq import ChatGroq
from rag.retriever import HybridRetriever
from rag.reranker import Reranker
from rag.prompt import get_prompt
from rag.memory import get_memory
from rag.evaluation import evaluate_rag


def build_chain(vectorstore, all_docs):

    # Initialize components
    retriever = HybridRetriever(vectorstore, all_docs)
    reranker = Reranker()
    llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    groq_api_key=GROQ_API_KEY
    )

    # Memory
    memory = None

    #Prompt Template
    prompt_template = get_prompt()

    def ask(query: str):

        # Step 1: Hybrid Retrieval
        docs = retriever.hybrid_search(query)

        # Step 2: Reranking
        docs = reranker.rerank(query, docs)

        #  Step 3: Build Context
        context = "\n\n".join([doc.page_content for doc in docs])

        #  Step 4: Get Chat History from Memory
        chat_history = memory.load_memory_variables({}).get("chat_history", "")

        #  Step 5: Format Prompt using PromptTemplate
        final_prompt = prompt_template.format(
            context=context,
            question=query,
            chat_history=chat_history
        )

        print("Calling LLM...")

        #  Step 6: Call LLM
        answer = llm.invoke(final_prompt)
        eval_result = evaluate_rag(query, answer, context)

        #  Step 7: Save to Memory
        memory.save_context(
            {"input": query},
            {"output": answer}
        )

        return answer

    return ask