import logging
from collections import OrderedDict

from rag.chain import build_chain
from rag.embeddings import get_embeddings
from rag.loader import load_docs
from rag.splitter import split_docs
from rag.vectorstore import get_vectorstore

logger = logging.getLogger(__name__)

# How many users' chains/BM25 corpora to keep warm in memory at once. Vector
# search always stays correct beyond this limit (it lives in Neon/Postgres);
# only the in-memory BM25 keyword corpus for evicted users is dropped and
# rebuilds empty (vector-search-only) until they upload again.
MAX_CACHED_USERS = 50

_all_docs: dict[int, list] = {}
_chains: "OrderedDict[int, object]" = OrderedDict()


def _collection_name(user_id: int) -> str:
    return f"user_{user_id}"


def _evict_if_needed():
    while len(_chains) > MAX_CACHED_USERS:
        evicted_user_id, _ = _chains.popitem(last=False)
        _all_docs.pop(evicted_user_id, None)


def _refresh_chain(user_id: int):
    embeddings = get_embeddings()
    vectorstore = get_vectorstore(embeddings, _collection_name(user_id))
    chain = build_chain(vectorstore, _all_docs.get(user_id, []))

    _chains[user_id] = chain
    _chains.move_to_end(user_id)
    _evict_if_needed()

    return chain


def process_file(user_id: int, file_path: str) -> None:
    documents = load_docs(file_path)
    docs = split_docs(documents)

    embeddings = get_embeddings()
    vectorstore = get_vectorstore(embeddings, _collection_name(user_id))
    vectorstore.add_documents(docs)

    all_docs = _all_docs.setdefault(user_id, [])
    all_docs.extend(docs)

    _refresh_chain(user_id)


def ask_stream(user_id: int, query: str):
    if user_id in _chains:
        _chains.move_to_end(user_id)
        chain = _chains[user_id]
    else:
        chain = _refresh_chain(user_id)

    try:
        yield from chain.stream(query)
    except Exception:
        logger.exception("RAG stream failed for user_id=%s", user_id)
        yield "\n\nSomething went wrong while generating the answer. Please try again."
