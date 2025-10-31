import pdfplumber
from langchain.text_splitter import RecursiveCharacterTextSplitter
# from sentence_transformers import SentenceTransformer
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from transformers import pipeline #type: ignore
import logging
from functools import lru_cache


#models # Load once globally
embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
llm_pipeline = pipeline("text2text-generation", model="google/flan-t5-base")

#prompt template
prompt_template = """
You are an assistant that answers questions based only on the provided context.

Context:
{context}

Question:
{query}

Answer (use only the context, if answer is missing say 'Not found in the document'):
"""


@lru_cache(maxsize=5)
def get_vector_store(path: str) -> FAISS:
    return FAISS.load_local(path, embedding_model, allow_dangerous_deserialization=True)


# === Day 1-2: Read and display PDF content ===
# path = "/home/aditya/Downloads/Resume_Aditya Narayan Jena_IGIT Sarang.pdf"

def indexing(path: str, savepath: str):
    complete = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            
            text = page.extract_text()
            if text:
                complete += text + "\n"   # ✅ safer concatenation
            
            tables = page.extract_tables()
            if tables:
                for table_number, table in enumerate(tables):
                    print(f"\nTable {table_number + 1}:")
                    for row in table:
                        print(row)
    if not complete.strip():
        raise ValueError("No text could be extracted from the PDF.")

# === Day 3: Split text into chunks ===
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,  # characters (~150–200 words)
        chunk_overlap=100,  # ~30–40 words overlap
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_text(complete)
    logging.info(f"Chunks created: {len(chunks)}")

# ==== Day 4: Embedding and Vector Store ====
    vector_store = FAISS.from_texts(chunks, embedding_model) #type: ignore
    vector_store.save_local(savepath)
    logging.info("Vector store saved locally as 'faiss_index'.")
    
# ==== Querying the vector store ====
def search(query: str, savepath: str, k: int = 3):

    vector_store = get_vector_store(savepath) #type: ignore
    docs = vector_store.similarity_search(query, k=k) #type: ignore
    if not docs:
        return {"answer": "No relevant information found in the document."}

    context = "\n\n".join([doc.page_content for doc in docs])
    return llm(query, context)

# llm functionality
def llm(query: str, context: str):
    # Use flan-t5-base for text2text-generation
    if len(context.strip())>3000:
        context = context[:3000]  # Truncate context to first 3000 characters

    prompt = prompt_template.format(context=context, query=query)

    response = llm_pipeline(prompt, max_length=200, do_sample=False)
    return {"answer": response[0]['generated_text']}



