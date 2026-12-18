#file to create chromaDB database. It is a vector database. For RAG, indexing-> chunking ->retrieval
import os

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

CHROMA_PATH = os.environ.get("CHROMA_PATH", "./chroma_db")

_client = None
_embedder = DefaultEmbeddingFunction() #default embedding function that uses chroma DB's all-MiniLM-L6-v2 that produces 384 vector dimensional embeddings


def get_collections():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH) #this shows that this chroma db is stored in disk rather than memory.So even if the python process stops, the database can be re-loaded
        try:  # remove the old collection if an earlier index still has it
            _client.delete_collection("personal_history")
        except Exception:
            pass
    journal = _client.get_or_create_collection("journal", embedding_function=_embedder)
    knowledge = _client.get_or_create_collection("knowledge_base", embedding_function=_embedder)
    return journal, knowledge