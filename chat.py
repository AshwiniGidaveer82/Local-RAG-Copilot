from langchain_chroma import Chroma
from langchain_community.embeddings import OllamaEmbeddings
import ollama
from memory import save_memory,get_memory

embeddings=OllamaEmbeddings(
    model="nomic-embed-text"
)


db=Chroma(
    persist_directory="vector_db",
    embedding_function=embeddings
)


while True:

    question=input("\nAsk: ")

    if question=="exit":
        break


    if question=="/show_sources":

        sources=get_memory("sources")

        print("\nSources:")
        print(sources)

        continue


    docs=db.similarity_search(
        question,
        k=3
    )


    context=""

    source=[]


    for d in docs:

        context += d.page_content+"\n"

        source.append(
            d.metadata
        )


    prompt=f"""
Context:

{context}

Question:

{question}

Answer:
"""


    response=ollama.chat(
        model="llama3",
        messages=[
            {
                "role":"user",
                "content":prompt
            }
        ]
    )


    answer=response["message"]["content"]


    print("\nAnswer:\n")
    print(answer)


    save_memory(
        "sources",
        source
    )

    save_memory(
        "last_context",
        context
    )