# Local RAG Copilot (Ollama + Chroma + LangChain)

A minimal, local Retrieval-Augmented Generation (RAG) application.

- **Ingestion pipeline**: loads documents from `docs/`, splits them into chunks, embeds them with **Ollama embeddings**, and stores vectors in a **persistent Chroma** database.
- **Chat pipeline**: runs an interactive terminal prompt, retrieves the most relevant chunks via **vector similarity search**, and asks **Ollama (llama3)** to generate an answer grounded in the retrieved context.

> This project is intentionally small and “all-in-one” (two scripts + a tiny in-memory store) to make the RAG flow easy to understand.

---

## Project Structure

```
.
├─ chat.py
├─ ingest.py
├─ memory.py
├─ requirements.txt
├─ docs/
│  ├─ docker.txt
│  └─ notes.md
└─ vector_db/                       # created/updated by ingest.py
   ├─ chroma.sqlite3
   └─ <collection-id>/...           # Chroma persisted files
```

### Key Files

- **`ingest.py`**: Builds the vector index in `vector_db/`.
- **`chat.py`**: Interactive RAG loop (retrieve → prompt → generate → print).
- **`memory.py`**: Simple in-memory dictionary for storing last retrieved sources/context.
- **`docs/`**: Input documents used for indexing. Supports:
  - `.pdf` (via `PyPDFLoader`)
  - `.txt` (via `TextLoader`)
  - `.md` (via `TextLoader`)
- **`vector_db/`**: Chroma persistent storage.

---

## Dependencies

See `requirements.txt`:

- `langchain`
- `langchain-community`
- `langchain-chroma`
- `chromadb`
- `sentence-transformers`
- `pypdf`
- `markdown`
- `ollama`

Additionally, the code imports:

- `langchain_text_splitters` (used in `ingest.py`)
- `langchain_ollama` (used in `ingest.py`)

---

## Configuration / Assumptions

### Embedding model

Used for vectorization in both scripts:

- `model="nomic-embed-text"`

### LLM model

Used to generate answers in `chat.py`:

- `model="llama3"`

### Vector database directory

- `persist_directory="vector_db"`

### Document source folder

- `folder = "docs"`

---

## End-to-End Execution Flow

## 1) Ingest (Build the Vector Index)

Run:

```bash
python ingest.py
```

### What `ingest.py` does (step-by-step)

1. **Enumerates files** in `docs/`.
2. For each file, chooses a loader:
   - `.pdf` → `PyPDFLoader`
   - `.txt` → `TextLoader`
   - `.md` → `TextLoader`
   - otherwise → skipped
3. **Loads documents** (returns LangChain `Document` objects).
4. **Splits loaded documents into chunks** using `RecursiveCharacterTextSplitter`:
   - `chunk_size = 500`
   - `chunk_overlap = 100`
5. **Creates embeddings** with Ollama embeddings (`nomic-embed-text`).
6. **Persists vectors** into Chroma using:
   - `Chroma.from_documents(..., persist_directory="vector_db")`

### Output

- Prints counts: files found, pages loaded per file, total documents, total chunks.
- Writes/updates `vector_db/`.

---

## 2) Chat (Retrieve Relevant Chunks + Generate)

Run:

```bash
python chat.py
```

### What `chat.py` does (step-by-step)

1. Initializes embedding function:
   - `OllamaEmbeddings(model="nomic-embed-text")`
2. Loads the **persistent** Chroma index from `vector_db/`.
3. Enters an infinite interactive loop:

#### User input handling

- `exit` → terminates.
- `/show_sources` → prints previously saved `sources` from `memory.py`.
- Any other text → treated as a question.

#### Retrieval

- Executes vector similarity search:
  - `docs = db.similarity_search(question, k=3)`
- For each retrieved document `d`:
  - Appends `d.page_content` into a `context` string
  - Collects `d.metadata` into a `source` list

> `d.metadata` typically includes information such as source filename/page (depending on loader behavior).

#### Prompt construction

Builds a single prompt string:

- Includes:
  - `Context:` (concatenated retrieved chunks)
  - `Question:` (user input)
  - `Answer:` (left for the model to complete)

#### Generation

Calls Ollama chat:

- `ollama.chat(model="llama3", messages=[{role:"user", content:prompt}])`

#### Output

- Prints the model’s answer.

#### Memory updates

Stores results in a global in-memory dict:

- `save_memory("sources", source)`
- `save_memory("last_context", context)`

> Note: this “memory” resets when the program exits.

---

## In-Memory Store (`memory.py`)

- `memory = {}`
- `save_memory(key, value)` stores values in the dict.
- `get_memory(key)` retrieves stored values (or `None`).

This is used only to support `/show_sources` during the chat session.

---

## Notes on Quality / Behavior

- The chat answers are generated from a **single prompt** containing retrieved chunks.
- Chunking strategy is simple (`500` chars with `100` overlap). For larger or more structured documents, you may want to adjust chunking to match headings/sections.
- No explicit “citation formatting” is implemented; metadata is collected, but only raw metadata is displayed via `/show_sources`.

---

## Quick Start

1. Ensure Ollama is installed and the required models are available:
   - embedding model: `nomic-embed-text`
   - chat model: `llama3`
2. Install dependencies:

```bash
pip install -r requirements.txt
```

1. Ingest documents:

```bash
python ingest.py
```

1. Start the chat:

```bash
python chat.py
```

Commands:

- Type a question → get an answer.
- Type `/show_sources` → see retrieved chunk metadata.
- Type `exit` → quit.

---

## Extending the Project (Optional)

Common improvements you can add later:

- Add an explicit “answer must use provided context” instruction.
- Return citations (e.g., `filename`, `page`) with each chunk.
- Persist chat history and retrieved context across sessions.
- Add configurable `k`, chunk sizing, and model names via CLI args or environment variables.
