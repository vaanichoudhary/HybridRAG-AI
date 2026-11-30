from langchain_postgres import PGVector

from app.config import DATABASE_URL


def get_vectorstore(embeddings, collection_name: str) -> PGVector:
    return PGVector(
        embeddings=embeddings,
        collection_name=collection_name,
        connection=DATABASE_URL,
        use_jsonb=True,
    )
