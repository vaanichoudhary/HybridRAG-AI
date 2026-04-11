from rag.loader import load_docs
from rag.splitter import split_docs
from rag.embeddings import get_embeddings
from rag.vectorstore import create_vectorstore
from rag.chain import build_chain

vectorstore = None
chain = None
all_docs = []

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
    global chain

    if chain is None:
        return "No documents uploaded."

    return chain(query)