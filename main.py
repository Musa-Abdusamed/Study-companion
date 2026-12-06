
import chromadb

from llama_index.core import (
    Settings,
    SimpleDirectoryReader,
    VectorStoreIndex,
    StorageContext,
)
from llama_index.core.postprocessor import SimilarityPostprocessor
from llama_index.core.query_engine import RetrieverQueryEngine

from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore


# =====================================
# 1. Configure AI models
# =====================================

Settings.llm = Ollama(
    model="llama3.2",
    request_timeout=120.0,
    context_window=4096
)

Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text",
    base_url="http://localhost:11434"
)


# =====================================
# 2. Load study materials
# =====================================

print("\nLoading study materials...")

documents = SimpleDirectoryReader(
    input_dir="./data"
).load_data()

if not documents:
    print("No documents found in data folder.")
    raise SystemExit

print(f"Loaded {len(documents)} document pages.")


# =====================================
# 3. Connect to ChromaDB
# =====================================

chroma_client = chromadb.PersistentClient(
    path="./storage/chroma"
)

# Clear old collection for this prototype
try:
    chroma_client.delete_collection("astu_study_materials")
except Exception:
    pass

collection = chroma_client.create_collection(
    name="astu_study_materials"
)

vector_store = ChromaVectorStore(
    chroma_collection=collection
)

storage_context = StorageContext.from_defaults(
    vector_store=vector_store
)


# =====================================
# 4. Create vector index
# =====================================

print("\nCreating embeddings...")

index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context
)

print("Indexing completed successfully!")


# =====================================
# 5. Configure retriever
# =====================================

retriever = index.as_retriever(
    similarity_top_k=3
)

similarity_processor = SimilarityPostprocessor(
    similarity_cutoff=0.40
)


# =====================================
# 6. Question-answering loop
# =====================================

print("\n===================================")
print(" ASTU STUDY COMPANION IS READY")
print("===================================")

while True:

    question = input(
        "\nAsk a question (type exit to quit): "
    ).strip()

    if question.lower() == "exit":
        print("Goodbye!")
        break

    if not question:
        continue

    # Retrieve document chunks
    nodes = retriever.retrieve(question)

    # Display retrieval scores
    print("\nRETRIEVAL SCORES:")

    for node in nodes:
        filename = node.metadata.get("file_name", "Unknown")

        print(
            f"File: {filename} | "
            f"Score: {node.score}"
        )

    # Apply similarity threshold
    relevant_nodes = similarity_processor.postprocess_nodes(
        nodes
    )

    # Reject irrelevant questions
    if not relevant_nodes:

        print("\nANSWER:")
        print(
            "I couldn't find relevant information "
            "in your uploaded study materials."
        )

        print("\nSOURCES:")
        print("No relevant sources found.")

        continue

    # Create query engine using filtered results
    query_engine = RetrieverQueryEngine(
        retriever=retriever,
        node_postprocessors=[similarity_processor]
    )

    response = query_engine.query(question)

    # Display answer
    print("\nANSWER:")
    print(response)

    # Display sources
    print("\nSOURCES:")

    for source in response.source_nodes:

        filename = source.metadata.get(
            "file_name", "Unknown"
        )

        page = source.metadata.get(
            "page_label", "Unknown"
        )

        print(f"- {filename} | Page: {page}")
