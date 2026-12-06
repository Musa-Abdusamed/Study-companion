
from pathlib import Path

import chromadb

from llama_index.core import (
    Settings,
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.vector_stores import (
    MetadataFilter,
    MetadataFilters,
    FilterOperator,
)
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama
from llama_index.vector_stores.chroma import ChromaVectorStore

from backend.app.config import settings


# ==================================================
# CONFIGURATION
# ==================================================

_chroma_client = None
_collection = None
_vector_store = None
_initialized = False


def initialize_rag():

    global _chroma_client
    global _collection
    global _vector_store
    global _initialized

    if _initialized:
        return

    # Configure local Ollama models
    Settings.llm = Ollama(
        model=settings.OLLAMA_LLM_MODEL,
        base_url=settings.OLLAMA_BASE_URL,
        request_timeout=180.0,
        context_window=4096,
    )

    Settings.embed_model = OllamaEmbedding(
        model_name=settings.OLLAMA_EMBED_MODEL,
        base_url=settings.OLLAMA_BASE_URL,
    )

    # Use a separate persistent Chroma directory
    Path(settings.CHROMA_DIR).mkdir(
        parents=True,
        exist_ok=True
    )

    _chroma_client = chromadb.PersistentClient(
        path=str(settings.CHROMA_DIR)
    )

    _collection = _chroma_client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION
    )

    _vector_store = ChromaVectorStore(
        chroma_collection=_collection
    )

    _initialized = True


# ==================================================
# INGEST DOCUMENT
# ==================================================

def ingest_document(
    file_path: str,
    document_id: int,
    course_id: int,
    filename: str,
) -> int:

    initialize_rag()

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    # Extract PDF pages or TXT content
    documents = SimpleDirectoryReader(
        input_files=[str(path)]
    ).load_data()

    if not documents:
        raise ValueError(
            "No readable text was extracted from the document."
        )

    # Attach metadata to every extracted document/page
    for document in documents:

        document.metadata["document_id"] = document_id
        document.metadata["course_id"] = course_id
        document.metadata["filename"] = filename

        document.metadata.setdefault(
            "file_name",
            filename
        )

        document.metadata.setdefault(
            "page_label",
            "N/A"
        )

    # Split content into chunks
    splitter = SentenceSplitter(
        chunk_size=800,
        chunk_overlap=120
    )

    nodes = splitter.get_nodes_from_documents(
        documents
    )

    if not nodes:
        raise ValueError(
            "No text chunks were created from this document."
        )

    # Store embeddings in the course collection
    storage_context = StorageContext.from_defaults(
        vector_store=_vector_store
    )

    VectorStoreIndex(
        nodes,
        storage_context=storage_context,
        embed_model=Settings.embed_model,
        show_progress=False
    )

    return len(nodes)


# ==================================================
# DELETE DOCUMENT VECTORS
# ==================================================

def delete_document_vectors(document_id: int):

    initialize_rag()

    _collection.delete(
        where={
            "document_id": document_id
        }
    )


# ==================================================
# ASK A QUESTION
# ==================================================

def ask_question(question: str):

    initialize_rag()

    # Open the existing persistent index
    index = VectorStoreIndex.from_vector_store(
        vector_store=_vector_store,
        embed_model=Settings.embed_model
    )

    # Search across ALL uploaded study materials
    retriever = index.as_retriever(
        similarity_top_k=4
    )

    nodes = retriever.retrieve(question)

    if not nodes:
        return {
            "answer": (
                "I couldn't find relevant information "
                "in the uploaded study materials."
            ),
            "sources": []
        }

    context_parts = []
    sources = []

    for node in nodes:

        content = node.get_content()
        metadata = node.metadata

        filename = metadata.get(
            "filename",
            metadata.get("file_name", "Unknown")
        )

        page = metadata.get(
            "page_label",
            "N/A"
        )

        context_parts.append(
            f"Source: {filename}, Page: {page}\n{content}"
        )

        source = {
            "filename": filename,
            "page": str(page)
        }

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(context_parts)

    prompt = f"""
You are ASTU Study Companion, an academic study assistant.

Answer the student's question using ONLY the supplied
study material.

If the answer is not supported by the supplied material,
say that you could not find the answer in the uploaded
study materials.

Explain concepts clearly and step by step when appropriate.
Do not invent facts or claim that the material says something
it does not say.

STUDY MATERIAL:
{context}

STUDENT QUESTION:
{question}

ANSWER:
"""

    response = Settings.llm.complete(prompt)

    return {
        "answer": str(response),
        "sources": sources
    }
