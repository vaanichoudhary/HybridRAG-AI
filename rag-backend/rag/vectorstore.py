from langchain_community.vectorstores import Chroma

CHROMA_DIR = "data/chroma"

def create_vectorstore(docs, embeddings):
    vectorstore = Chroma.from_documents(
        docs,
        embeddings,
        persist_directory=CHROMA_DIR
    )
    return vectorstore