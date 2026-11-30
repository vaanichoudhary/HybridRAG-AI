from rank_bm25 import BM25Okapi


class HybridRetriever:
    def __init__(self, vectorstore, documents):
        self.vectorstore = vectorstore
        self.documents = documents
        self.bm25 = BM25Okapi([doc.page_content.split() for doc in documents]) if documents else None

    def keyword_search(self, query, k=3):
        if not self.bm25:
            return []

        scores = self.bm25.get_scores(query.split())
        ranked = sorted(zip(self.documents, scores), key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in ranked[:k]]

    def vector_search(self, query, k=5):
        return self.vectorstore.similarity_search(query, k=k)

    def hybrid_search(self, query):
        vector_docs = self.vector_search(query, k=5)
        keyword_docs = self.keyword_search(query, k=5)

        combined = list({doc.page_content: doc for doc in (vector_docs + keyword_docs)}.values())

        return combined
