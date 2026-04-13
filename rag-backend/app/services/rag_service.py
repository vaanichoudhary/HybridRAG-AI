# from rag.loader import load_docs
# from rag.splitter import split_docs
# from rag.embeddings import get_embeddings
# from rag.vectorstore import create_vectorstore
# from rag.chain import build_chain

# vectorstore = None
# chain = None
# all_docs = []

# def process_file(file_path):
#     global vectorstore, chain, all_docs

#     documents = load_docs(file_path)
#     docs = split_docs(documents)

#     all_docs.extend(docs)  

#     embeddings = get_embeddings()

#     if vectorstore is None:
#         vectorstore = create_vectorstore(docs, embeddings)
#     else:
#         vectorstore.add_documents(docs)
#         vectorstore.persist()

#     chain = build_chain(vectorstore, all_docs)


# def get_answer(query: str):
#     global chain

#     if chain is None:
#         return "No documents uploaded."

#     return chain(query)

from rag.loader import load_docs
from rag.splitter import split_docs
from rag.embeddings import get_embeddings
from rag.vectorstore import create_vectorstore
from rag.chain import build_chain

vectorstore = None
chain = None
all_docs = []

#  simple in-memory cache
cache = {}


def process_file(file_path):
    global vectorstore, chain, all_docs

    documents = load_docs(file_path)
    docs = split_docs(documents)

    all_docs.extend(docs)

    embeddings = get_embeddings()

    if vectorstore is None:
        vectorstore = create_vectorstore(docs, embeddings)
    else:
        vectorstore.add_documents(docs)
        vectorstore.persist()

    chain = build_chain(vectorstore, all_docs)


def get_answer(query: str):
    global chain, cache

    if chain is None:
        return "No documents uploaded."

    # ✅ cache hit
    if query in cache:
        print("Cache hit")
        return cache[query]

    try:
        result = chain.invoke({"query": query})

        if isinstance(result, dict):
            answer = result.get("result", str(result))
        else:
            answer = str(result)

        cache[query] = answer

        return answer

    except Exception as e:
        return f"Error: {str(e)}"