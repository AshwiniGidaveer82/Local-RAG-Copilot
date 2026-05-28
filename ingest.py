from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
import os

documents = []

folder = "docs"

for file in os.listdir(folder):

    print(f"Found file: {file}")

    path = os.path.join(folder, file)

    try:

        if file.endswith(".pdf"):
            print(f"Loading PDF: {file}")
            loader = PyPDFLoader(path)

        elif file.endswith(".txt"):
            print(f"Loading TXT: {file}")
            loader = TextLoader(path)

        elif file.endswith(".md"):
            print(f"Loading Markdown: {file}")
            loader = TextLoader(path)

        else:
            print(f"Skipping unsupported file: {file}")
            continue

        loaded_docs = loader.load()

        print(f"Pages loaded: {len(loaded_docs)}")

        documents.extend(loaded_docs)

    except Exception as e:
        print(f"Error loading {file}")
        print(e)


print("\nTotal loaded documents:", len(documents))


splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = splitter.split_documents(documents)

print("Total chunks created:", len(chunks))


embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)


db = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="vector_db"
)

print("\nDocuments stored successfully in vector_db")