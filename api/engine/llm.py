# from transformers import pipeline
# from engine import enigne

# # Use flan-t5-base for text2text-generation
# llm = pipeline("text2text-generation", model="google/flan-t5-base")

# query, context = engine()

# prompt = f"""
# You are an assistant that answers questions based only on the provided context.

# Context:
# {context}

# Question:
# {query}

# Answer (use only the context, if answer is missing say 'Not found in the document'):
# """

# response = llm(prompt, max_length=200, do_sample=False)

# print("\nAnswer:\n", response[0]['generated_text'])
# import os
# print(os.path.join("data", "dfhfashasidg35677tbs", "faiss_index"))




# def engine(path: str, savepath: str):
#     complete = ""
#     with pdfplumber.open(path) as pdf:
#         for page_number, page in enumerate(pdf.pages):
            
#             text = page.extract_text()
#             if text:
#                 complete += text + "\n"   # ✅ safer concatenation
            
#             tables = page.extract_tables()
#             if tables:
#                 for table_number, table in enumerate(tables):
#                     print(f"\nTable {table_number + 1}:")
#                     for row in table:
#                         print(row)

#     # === Day 3: Split text into chunks ===
#     text_splitter = RecursiveCharacterTextSplitter(
#         chunk_size=300,  # characters (~150–200 words)
#         chunk_overlap=50,  # ~30–40 words overlap
#         length_function=len,
#         separators=["\n\n", "\n", " ", ""]
#     )

#     chunks = text_splitter.split_text(complete)

#     # print("\nChunks preview:\n")
#     # for i, chunk in enumerate(chunks[:5]):  # ✅ preview only first 5
#     #     print(f"Chunk {i+1} (Char Count: {len(chunk)}):\n{chunk}\n---")

#     print(f"\nTotal chunks created: {len(chunks)}")

#     # ==== Day 4: Embedding and Vector Store ====
#     # model = SentenceTransformer('all-MiniLM-L6-v2')


#     # embeddings = model.encode(chunks, convert_to_numpy=False)
#     # print(f"Embeddings shape: {len(embeddings)}")
#     # print(chunks,embeddings)


#     model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")

#     vector_store = FAISS.from_texts(chunks, model)
#     vector_store.save_local(savepath)
#     print("Vector store saved locally as 'faiss_index'.")



#     # ==== Day 5: Querying the vector store ====
#     query = "What is the email address i.e. with @ symbol?"
#     docs = vector_store.similarity_search(query, k=3)
#     # print("\nTop 3 similar chunks for the query:\n")
#     # for i, doc in enumerate(docs):
#     #     print(f"Result {i+1}:\n{doc.page_content}\n---")


#     context = "\n\n".join([doc.page_content for doc in docs])

#     # prompt = f"""
#     # You are an assistant that answers questions based only on the provided context.
    
#     # Question: {query}
    
#     # Context: {context}

    

#     # Answer (use only the context, if answer is missing say 'Not found in the document'):
#     # """
#     return query, context