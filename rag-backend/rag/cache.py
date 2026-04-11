from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cached_embedding(text, embedding_model):
    return embedding_model.embed_query(text)

response_cache = {}

def get_cached_response(query):
    return response_cache.get(query)

def set_cached_response(query, response):
    response_cache[query] = response