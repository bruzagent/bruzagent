import chromadb
from chromadb.utils import embedding_functions

# persistent storage folder
client = chromadb.Client(
    chromadb.config.Settings(persist_directory="./chroma_db")
)

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = client.get_or_create_collection(
    name="memory",
    embedding_function=embedding_function
)


def save_memory(user, text):
    collection.add(
        documents=[text],
        metadatas=[{"user": user}],
        ids=[f"{user}_{hash(text)}"]
    )


def get_relevant_memory(user, query):
    results = collection.query(
        query_texts=[query],
        n_results=5
    )

    docs = results.get("documents", [[]])[0]

    return "\n".join(docs) if docs else ""
