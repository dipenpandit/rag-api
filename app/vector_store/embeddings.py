from sentence_transformers import SentenceTransformer

_embeddings_cached = None
    
# Check if Embeddings model is already loaded to prevent frequent loading
def get_cached_embeddings():
    global _embeddings_cached
    if _embeddings_cached is None:
        _embeddings_cached = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    return _embeddings_cached 


_embedding_size = None

def get_embedding_size():
    global _embedding_size 
    if _embedding_size is None:
        model = get_cached_embeddings()
        _embedding_size = model.get_sentence_embedding_dimension()
    return _embedding_size