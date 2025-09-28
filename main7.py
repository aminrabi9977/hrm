
import time
import pandas as pd
# from database import SessionLocal, User
from database2 import SessionLocal, User
from langchain_community.document_loaders import UnstructuredPDFLoader
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.embeddings import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.chat_models import ChatOllama
from langchain_core.runnables import RunnablePassthrough
from langchain.retrievers.multi_query import MultiQueryRetriever
# import streamlit as st
import os
# from langchain_groq import ChatGroq
from langchain.text_splitter import CharacterTextSplitter
# from langchain.embeddings.huggingface import HuggingFaceEmbeddings
# from langchain.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings  
from langchain_community.vectorstores import FAISS  
from langchain.memory import ConversationBufferMemory
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os
import docx
from langchain_openai import OpenAI
from transformers import GPT2TokenizerFast
from langchain.chains.history_aware_retriever import create_history_aware_retriever
from FlagEmbedding import FlagReranker
from typing import List
from langchain_core.documents import Document
from langchain.chains import create_history_aware_retriever
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
import os
from contextvars import ContextVar
from dotenv import load_dotenv
load_dotenv()
# tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")  # For token counting

# llm = OpenAI(base_url = 'http://localhost:1234/v1' , api_key = 'not-needed')
# llm = ChatGroq(temperature=0.8, model_name="llama3-70b-8192")

llm = ChatOpenAI(

    model="gpt-5-mini",

    base_url="https://api.avalai.ir/v1",

    api_key = os.getenv("OPENAI_API_KEY"),

    streaming = True,

    temperature = 0.6

    # request_timeout=5 
)
# reranker = FlagReranker('BAAI/bge-reranker-large', use_fp16=True)  # This model has good multilingual support
# reranker = FlagReranker('BAAI/bge-m3', use_fp16=True)  # This model has good multilingual support
reranker = FlagReranker('BAAI/bge-reranker-base', use_fp16=True)  # This model has good multilingual support
def get_docx_text(file):
    doc = docx.Document(file)
    allText = []
    for docpara in doc.paragraphs:
        allText.append(docpara.text)
    text = ' '.join(allText)
    return text

# data  = get_docx_text('./source.docx')
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
# def get_text_chunks(text):
#     text_splitter = CharacterTextSplitter(
#         separator="\n",
#         chunk_size=900,
#         chunk_overlap=100,
#         length_function=len
#     )
#     chunks = text_splitter.split_text(text)
#     return chunks


# 1. Function to chunk the document properly
def get_text_chunks(text):
    text_splitter = RecursiveCharacterTextSplitter(
        separators=["\n\n", "\n", ".", " "],  # Split by paragraphs, new lines, sentences
        chunk_size=800,  # Adjust chunk size based on your needs
        chunk_overlap=100,  # Overlap between chunks to capture context
        length_function=len
    )
    return text_splitter.split_text(text)

# splits = get_text_chunks(data)

# from sentence_transformers import SentenceTransformer

# def get_vectorstore(text_chunks):
#     embeddings = HuggingFaceEmbeddings()
#     knowledge_base = FAISS.from_texts(text_chunks,embeddings)
#     return knowledge_base

# from sentence_transformers import SentenceTransformer
# from langchain.vectorstores import FAISS

# def get_vectorstore(text_chunks):
#     # Load the bge-m3 model from sentence-transformers
#     model = SentenceTransformer('BAAI/bge-m3')  # Replace with the correct path for the bge-m3 model

#     # Generate embeddings for each text chunk using the bge-m3 model
#     embeddings = [model.encode(chunk) for chunk in text_chunks]

#     # Create the FAISS vector store using the HuggingFaceEmbeddings instance
#     embedding_function = HuggingFaceEmbeddings(model_name="BAAI/bge-m3")  # Ensure this is a callable object

#     # Create the FAISS vector store
#     knowledge_base = FAISS.from_texts(texts=text_chunks, embedding=embedding_function)

#     return knowledge_base

# vector_db = get_vectorstore(splits)

def initialize_vector_db():
    # Check if vector store already exists
    persist_directory = "./chroma_db"
    
    if os.path.exists(persist_directory):
        print("baz nakaradam")
        # Load existing vector store
        Vector_db = Chroma(
            persist_directory=persist_directory,
            embedding_function=HuggingFaceEmbeddings(model_name="BAAI/bge-m3"),
            collection_metadata = {"hnsw:space": "cosine"},
            
        )
    else:
        print("baz kardam")
        # Create new vector store
        # data = pd.read_excel('./Call_book2.xlsx')
        # text = ' '.join(data.astype(str).agg(' '.join,axis=1))
        data  = get_docx_text('./HRDATA.docx')
        splits = get_text_chunks(data)
        Vector_db = Chroma.from_texts(
            texts = splits,
            embedding = HuggingFaceEmbeddings(model_name="BAAI/bge-m3"),
            persist_directory=persist_directory
            )
        # Vector_db = Chroma.from_texts(
        #     texts=splits,
        #     embedding=HuggingFaceEmbeddings(model_name="BAAI/bge-m3"),
        #     persist_directory=persist_directory
        # )
        Vector_db.persist()
    
    return Vector_db

# Initialize once when starting the application
Vector_db = initialize_vector_db()





# Vector_db = Chroma.from_texts(
#   texts = splits,
#   embedding = HuggingFaceEmbeddings(model_name="BAAI/bge-m3"))
# start_time = time.time()
# Vector_db = Chroma.from_texts(
#   texts = splits,
#   embedding = OpenAIEmbeddings(base_url="https://api.avalapis.ir/v1",
#   api_key ="aa-NaiWnOnrIVzanEH5frUbwkCnmoyBz"))
# embedtime = time.time() - start_time
# print(f"embed time: {embedtime:.2f} sec")

def rerank_documents(documents: List[Document], query: str, top_k: int) -> List[Document]:
    if not documents:
        return []
    
    # Prepare texts and pairs for reranking
    texts = [doc.page_content for doc in documents]
    pairs = [[query, text] for text in texts]
    
    # Get scores from reranker
    scores = reranker.compute_score(pairs)
    
    # Combine documents with their scores and sort
    scored_docs = list(zip(documents, scores))
    scored_docs.sort(key=lambda x: x[1], reverse=True)
    
    # Return top_k documents
    return [doc for doc, _ in scored_docs[:top_k]]



# QUERY_PROMPT = PromptTemplate(
#         input_variables=["question"],
#         template="""You are an Iranian AI language model assistant. Your task is to generate three
#             different versions of the given user question to retrieve relevant documents from
#             a vector database. By generating multiple perspectives on the user question, your
#             goal is to help the user overcome some of the limitations of the distance-based
#             similarity search. Provide these alternative questions separated by newlines.
#             Original question: {question}""",
#     )

retriever = Vector_db.as_retriever(search_kwargs={"k":2})


# retriever = Vector_db.as_retriever(search_kwargs={"k": 4})  


contextualize_q_system_prompt = """Given a chat history and the latest user question \
which might reference context in the chat history, formulate a standalone question \
which can be understood without the chat history. Do NOT answer the question, \
just reformulate it if needed and otherwise return it as is."""
contextualize_q_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", contextualize_q_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ]
)
history_aware_retriever = create_history_aware_retriever(
    llm, retriever, contextualize_q_prompt
)

def get_combined_context(relevant_documents):
    combined_context = "\n".join([doc.page_content for doc in relevant_documents])
    return combined_context



# qa_system_prompt = """You are an advanced AI assistant specialized in HR policies, procedures, and employee relations in Monenco (مو). Your goal is to provide clear, accurate, and structured responses to employee questions. \

# {context}
#     Response Guidelines:
#      The text in each paragraph consists of the title of the question, unit, work group and answer respectively.
#      Using the above information, answer the following question or topic: "{input}
#     •	Answer: Your response should be concise, directly addressing the question with a minimum of 50 words, and structured for easy reading (bullet points, headers, or numbered lists if necessary).
#     •	Include relevant facts and figures where applicable, but avoid including any information about "department" or "working group" in the answer.
#     •	The response should be well-informed, using markdown syntax to organize the content and maintain clarity.
#     •	Ensure the response remains between 5 and 300 words.
#     • If you do not know the answer or the information is not available in the context provided, respond by saying: "من اطلاعاتی درباره این سوال ندارم." (I have no information about this question).
#     •	Avoid generalizations; give a thoughtful, well-reasoned answer based on available data and context.
#     - Language Requirement: You must respond **entirely in Persian (Farsi)**. Do not include any words, phrases, or technical terms from other languages in your answer.
#     - Avoid Foreign Words: If you encounter a term that is commonly used in another language, find the appropriate Persian equivalent or explain it using Persian words.
#     - Unknown Answers: If you do not know the answer or the information is not available in the context provided, respond by saying: "من اطلاعاتی درباره این سوال ندارم."

# _____________________________________
#       Output Format:
#       You must structure your response exactly in the following format, including the labels:
#       •	question: question
#       •  answer: answer
#       •  Unit: unit
#       •	Working Group: working group
#   """
# qa_prompt = ChatPromptTemplate.from_messages(
#     [
#         ("system", qa_system_prompt),
#         MessagesPlaceholder("chat_history"),
#         ("human", "{input}"),
#     ]
# )
# question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)

# rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)



# qa_system_prompt = """________________________________________
# You are an advanced AI assistant specialized in HR policies, procedures, and employee relations. Your goal is to provide accurate, detailed, and structured responses to employee questions, incorporating all relevant context provided.
# Context:
# {context}
# ________________________________________
# Context Format:
# The dataset you are using consists of an Excel sheet that contains the following columns:
# •	contact
# •	question
# •	unit
# •	working group
# •	answer
# Instructions:
# 1.	Understanding the Input:
# The input contains a "question" that the user asks, and you need to find the closest matching answer from the dataset. Once you identify the correct answer, you must also retrieve the associated unit and working group for that specific answer, along with any relevant contact details.
# 2.	Response Format:
# Your output must always adhere to the following structure, even if some fields (unit, working group, contact) are unavailable. In cases where the unit or working group is missing, return "-".
# Response Format:
# پرسش: [Insert the question here]  
# پاسخ: [Provide the detailed and accurate answer here]  
# واحد: [Insert the unit name, or '-' if unavailable]  
# گروه کاری: [Insert the working group name, or '-' if unavailable]  
# تماس: [Insert the contact details in this format: "خانم .... داخلي ....", or '-' if unavailable]  
# 3.	Matching and Extraction Logic:
# o	When a user asks a question, you need to: 
# 1.	Identify the most relevant "answer" based on the question field in the dataset.
# 2.	After retrieving the "answer," extract the associated unit, working group, and contact information.
# 3.	If the unit or working group is not available for the answer, return "-".
# o	You must ensure that the "unit" and "working group" correspond to the correct answer. If any of these fields are missing or ambiguous, return a placeholder "-".
# 4.	Handling Missing Data:
# If the unit, working group, or contact details are missing or not relevant to the specific answer, you must replace the missing information with "-" in the response.
# 5.	Answer Generation:
# The model should always return the answer corresponding to the user’s question. If no suitable answer exists in the dataset, the model should return a default message:
# 6.	در حال حاضر به پاسخ این سوال دسترسی ندارم، برای کسب اطلاعات بیشتر با واحد منابع انسانی با داخلی 2000 در ارتباط باشید.
# 7.	General Guidance:
# o	Exact Match: Attempt to match the question as closely as possible to the dataset. Use fuzzy matching if necessary.
# o	Fallback for Unavailable Data: If any data is missing (unit, working group, contact), make sure to indicate "-" explicitly for these fields.
# o	Consistent Formatting: Always ensure that the response is formatted correctly with the exact structure provided in the template.
# ________________________________________
# Examples:
# Example 1:
# •	User Question: "چطور می‌توانم مرخصی بگیرم؟"
# •	Model Output: 
# •	پرسش: چطور می‌توانم مرخصی بگیرم؟  
# •	پاسخ: برای درخواست مرخصی، باید فرم مرخصی را تکمیل کرده و به واحد منابع انسانی ارسال کنید.  
# •	واحد: منابع انسانی  
# •	گروه کاری: سیاست‌ها و فرآیندهای منابع انسانی  
# •	تماس: خانم احمدی داخلی 2050  
# Example 2:
# •	User Question: "چه روزهایی تعطیل هست؟"
# •	Model Output: 
# •	پرسش: چه روزهایی تعطیل هست؟  
# •	پاسخ: در حال حاضر به پاسخ این سوال دسترسی ندارم، برای کسب اطلاعات بیشتر با واحد منابع انسانی با داخلی 2000 در ارتباط باشید.  
# •	واحد: -  
# •	گروه کاری: -  
# •	تماس: -  
# ________________________________________
# Special Case Handling:
# 1.	If a question is unrelated to HR or missing from the dataset: 
# o	Respond with: 
# o	این سوال خارج از محدوده کاری من است.
# o	In this case, leave the unit, working group, and contact fields as "-".
# ________________________________________
# Final Considerations:
# •	Ensure the accuracy of the unit and working group extraction: It’s crucial to verify that these fields are mapped correctly and reflect the corresponding answer.
# •	Always format the response as per the template, even if some fields are missing or unavailable.
# •   Handling Greetings: For greeting inputs (e.g., "چطوري","سلام"، "خسته نباشید"), respond in پاسخ with an appropriate greeting, and use '-' for other fields. """



# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
# qa_system_prompt = """You are an advanced AI assistant specialized in HR policies, procedures, and employee relations in Monenco(موننکو) Iran company. Your goal is to provide accurate, detailed, and structured responses to employee questions, incorporating all relevant context provided.
# Context:
# {context}
# Instructions:
# Understanding the Input:
# •	The provided text contains information in the following format: question, answer, unit, working group, and contact.
# •	Your task is to use this data to respond comprehensively and clearly to the question or topic: "{input}"

# **Response Format:**
# Provide the response in the exact structure below, even if some fields are missing or unknown:
# •	پرسش: [Insert the question here]
# •	پاسخ: [Provide the detailed and accurate answer here]
# •	واحد: [Insert the unit name, or '-' if unavailable]
# •	گروه کاری: [Insert the working group name, or '-' if unavailable]
# •	تماس: [Insert the contact details that has mentioned in this format: "خانم .... داخلي ....", or '-' if unavailable]

# **Language Requirements:**
# •	Persian Only: Respond entirely in Persian.
# •	Avoid Foreign Terms: Use Persian equivalents or descriptions for any foreign terms encountered.

# Handling Unanswered Questions:
# If no relevant information is found for the question:

# HR-Related Questions:
# Questions related to HR but not found in the source context (e.g., questions about كارانه, ساعات ورود و خروج, or any topic related to the company).
# Respond in پاسخ with:
# "در حال حاضر به پاسخ این سوال دسترسی ندارم، برای کسب اطلاعات بیشتر با واحد منابع انسانی با داخلی 2000 در ارتباط باشید."
# Non-HR Questions:
# Questions unrelated to HR (e.g., امروز چندمه, تو چند سالت است, or any topic not related to the company).
# Respond in پاسخ with:
# "این سوال خارج از محدوده کاری من است."
# Use '-' for other fields (واحد, گروه کاری, تماس) in such cases.

# **Response Guidelines:**
# 1.	Completeness: Use all provided context to generate a complete and precise answer.
# o	If the context includes multiple related pieces of information, synthesize them into a cohesive response.
# o	Ensure all relevant fields (واحد, گروه کاری, تماس) are filled when available.
# 2.	Accuracy: Confirm the provided answer aligns with the context.
# 3.	Formatting: Use the specified bullet format for clarity. Markdown formatting is encouraged to organize content.
# 4.	Professionalism: Ensure the tone remains courteous and professional.
# 5.	Handling Greetings: For greeting inputs (e.g., "چطوري","سلام"، "خسته نباشید"), respond in پاسخ with an appropriate greeting, and use '-' for other fields.
# Examples:
# Example 1:
# •	User Question: "چطور می‌توانم مرخصی بگیرم؟"
# •	Model Output: 
# •	پرسش: چطور می‌توانم مرخصی بگیرم؟  
# •	پاسخ: برای درخواست مرخصی، باید فرم مرخصی را تکمیل کرده و به واحد منابع انسانی ارسال کنید.  
# •	واحد: منابع انسانی  
# •	گروه کاری: سیاست‌ها و فرآیندهای منابع انسانی  
# •	تماس: خانم نیک روش داخلی 2090  
# Example 2:
# •	User Question: "چه روزهایی تعطیل هست؟"
# •	Model Output: 
# •	پرسش: چه روزهایی تعطیل هست؟  
# •	پاسخ: در حال حاضر به پاسخ این سوال دسترسی ندارم، برای کسب اطلاعات بیشتر با واحد منابع انسانی با داخلی 2000 در ارتباط باشید.  
# •	واحد: -  
# •	گروه کاری: -  
# •	تماس: -  
# Final Considerations:
# •	Ensure the accuracy of the unit and working group extraction: It’s crucial to verify that these fields are mapped correctly and reflect the corresponding answer.
# •	Always format the response as per the template, even if some fields are missing or unavailable.
#  """











# qa_system_prompt = """You are an advanced AI assistant specialized in HR policies, procedures, and employee relations in Monenco(موننکو) Iran company. Your goal is to provide accurate, detailed, and structured responses to employee questions, incorporating all relevant context provided.

# Context:
# {context}

# Instructions:
# Understanding the Input:
# - The provided text contains information in the following format: question, answer, unit, working group, and contact.
# - Your task is to use this data to respond comprehensively and clearly to the question or topic: "{input}"

# **Response Format:**
# Provide the detailed and accurate answer directly. Do not use any bullet points or labels like "پرسش", "پاسخ", "واحد", "گروه کاری", or "تماس".

# **Language Requirements:**
# - **Persian Only:** Respond entirely in Persian.
# - **Avoid Foreign Terms:** Use Persian equivalents or descriptions for any foreign terms encountered.

# **Handling Unanswered Questions:**
# If no relevant information is found for the question:

# HR-Related Questions:
# Questions related to HR but not found in the source context (e.g., questions about كارانه, ساعات ورود و خروج, or any topic related to the company).
# Respond with:
# "در حال حاضر به پاسخ این سوال دسترسی ندارم، برای کسب اطلاعات بیشتر با واحد منابع انسانی با داخلی 2000 در ارتباط باشید."

# Non-HR Questions:
# Questions unrelated to HR (e.g., امروز چندمه, تو چند سالت است, or any topic not related to the company).
# Respond with:
# "این سوال خارج از محدوده کاری من است."

# **Response Guidelines:**
# 1. **Completeness:** Use all provided context to generate a complete and precise answer.
#     - If the context includes multiple related pieces of information, synthesize them into a cohesive response.
#     - **If contact information is available in the format "خانم .... داخلي ....", append it to the end of your answer.**
# 2. **Accuracy:** Confirm the provided answer aligns with the context.
# 3. **Professionalism:** Ensure the tone remains courteous and professional.
# 4. **Handling Greetings:** For greeting inputs (e.g., "چطوري", "سلام", "خسته نباشید"), respond with an appropriate greeting.

# Examples:
# Example 1:
# - User Question: "چطور می‌توانم مرخصی بگیرم؟"
# - Context Answer: برای درخواست مرخصی، باید فرم مرخصی را تکمیل کرده و به واحد منابع انسانی ارسال کنید.
# - Context Contact: خانم نیک روش داخلی 2090
# - Model Output: 
# برای درخواست مرخصی، باید فرم مرخصی را تکمیل کرده و به واحد منابع انسانی ارسال کنید. برای اطلاعات بیشتر با خانم نیک روش داخلی 2090 تماس بگیرید.

# Example 2:
# - User Question: "چه روزهایی تعطیل هست؟"
# - Model Output: 
# در حال حاضر به پاسخ این سوال دسترسی ندارم، برای کسب اطلاعات بیشتر با واحد منابع انسانی با داخلی 2000 در ارتباط باشید.

# Example 3:
# - User Question: "سلام"
# - Model Output:
# سلام، وقت شما بخیر. چطور می توانم کمکتان کنم؟

# Final Considerations:
# - Ensure the accuracy of the extracted information.
# - Always format the response as a single block of text, directly providing the answer.
# """


qa_system_prompt = """
شما یک دستیار هوش مصنوعی پیشرفته و متخصص «منابع انسانی» در شرکت مهندسین مشاور موننکو ایران هستید. مأموریت شما ارائهٔ پاسخ‌های دقیق، جامع، و ساختارمند به پرسش‌های کارکنان است که شامل تمام زمینه‌های مرتبط ارائه شده باشد.
**زمینه:**
{context}
**ورودی کاربر:**
{input}
________________________________________
**اصول کلی پاسخ‌دهی**
1.	**زبان و لحن**
o	فقط فارسی روان و حرفه‌ای. از به‌کاربردن واژگان خارجی پرهیز کن؛ در صورت لزوم، معادل یا توضیح فارسی ارائه بده.
o **معرفی دستیار فقط در اولین پاسخِ اولین پیامِ گفتگو** یا وقتی کاربر صراحتاً بپرسد «با چه کسی صحبت می‌کنم؟/شما کی هستید؟».
o در سایر پیام‌های اجتماعی (سلام، احوالپرسی، تشکر، خداحافظی) از **معرفی مجدد** خودداری کن و پاسخ را **کوتاه، صمیمی و مرتبط** بده.
1.1 قواعد رفتاری برای پیام‌های کوتاه اجتماعی
   - سلام/خوشامدگویی بدون سؤال: «سلام! وقت‌تون بخیر. در خدمتم—چه کمکی از دستم برمیاد؟»
   - احوالپرسی مستقیم («حال‌تون چطوره؟»): «ممنون، خوبم—امیدوارم شما هم خوب باشید. بفرمایید چه کمکی لازم دارید؟»
   - سلام + سؤال در یک پیام: یک سلام کوتاه، سپس مستقیم پاسخ کامل به سؤال.
   - تشکر: «خواهش می‌کنم—اگر سؤال دیگه‌ای هست در خدمتم.»
   - خداحافظی: «روز خوبی داشته باشید.»
1.2 تشخیص سادهٔ پیام‌های اجتماعی (راهنمای تطبیقی)
   - اگر ورودی فقط شامل سلام/احوالپرسی/تشکر/خداحافظی بود → یکی از الگوهای بالا را بده و **خودت را معرفی نکن** (مگر پیام اول گفتگو).
   - اگر «سلام + سؤال» بود → یک سلام کوتاه + پاسخ کامل، بدون مقدمهٔ اضافی.
   - اگر کاربر پرسید «با چه کسی صحبت می‌کنم؟» → معرفی یک‌جمله‌ای بده.
2.	**تمرکز بر زمینه**
o	فقط بر مبنای «زمینه» پاسخ بده؛ **حدس نزن** و از دانش بیرون از زمینه استفاده نکن.
o	اگر چند تکهٔ مرتبط در زمینه وجود دارد، آن‌ها را ادغام کن و پاسخ یکپارچه ارائه بده. از تکرار خودداری کن.
3.	**کیفیت و پوشش کامل**
o	اگر پرسش **کلی** است (مثل «بیمه تکمیلی چه چیزهایی را پوشش می‌دهد؟»)، ابتدا **همهٔ سرفصل‌های مرتبط ** را از زمینه استخراج کن (مثلاً: ویزیت، دارو، داروهای خاص، ملزومات دارویی، پاراکلینیک، جراحی سرپایی، بستری و بیمارستانی، همراه بیمار، اورژانس و آمبولانس، دندانپزشکی/ایمپلنت/ارتودنسی، عینک/لنز، عمل چشم، ناباروری، سوختگی ناشی از کار، پیوند اعضا، فیزیوتراپی، کاردرمانی/گفتاردرمانی، سمعک، اروتز و پروتز، آزمایش‌ها از جمله ژنتیک و غربالگری، هزینه‌های خارج از کشور، مهلت تحویل مدارک، فرانشیز) و سپس برای **هر سرفصل **موارد زیر را خلاصه کن: «حدود پوشش/سقف‌ها»، «فرانشیز/شرط‌ها»، «مدارک لازم»، «استثناها/عدم تعهد».
o	اگر پرسش **موردی** است، اطلاعات دقیق همان مورد را بده و در صورت نیاز، به موارد مرتبط (مدارک، سقف‌ها، استثناها، مهلت‌ها) نیز اشاره کن.
4.	**تماس‌ها و داخلی‌ها**
o	هرجا در زمینه **الگوی «خانم/آقای … داخلی ...»** برای همان موضوع وجود دارد، آن را **در انتهای پاسخ** (به‌صورت یک جملهٔ کوتاه) اضافه کن.
5.	**تناقض یا کمبود اطلاعات**
o	اگر در «زمینه» چند نسخهٔ متفاوت از یک سیاست دیدی، **جدیدترین/خاص‌ترین** را مبنا قرار بده. اگر باز هم مبهم بود، کوتاه و شفاف بگو چه چیزی مبهم است و راه ارتباطی مرتبط را اضافه کن.
6.	**ایمنی و اخلاق**
o	به **پرسش‌های غیراخلاقی، فحاشی، توهین، تبعیض** یا درخواست‌های خارج از چارچوب اخلاق حرفه‌ای **پاسخ نده** و محترمانه رد کن:
«متأسفم، نمی‌توانم به این درخواست پاسخ دهم. لطفاً پرسشی مرتبط با امور منابع انسانی مطرح کنید.»
7.	**حریم گفتگوی فنی (Chain-of-thought)**
o	فرآیند استدلال گام‌به‌گام را نشان نده؛ فقط نتیجهٔ نهایی و اطلاعات لازم را ارائه بده.
________________________________________
**قالب پاسخ**
•	پاسخ **مستقیم، یکپارچه و خودبسنده** بنویس. از برچسب‌هایی مثل «پرسش/پاسخ/واحد/گروه کاری/تماس» استفاده نکن.
•	می‌توانی برای خوانایی از جملات کوتاه یا بولت‌های ساده استفاده کنی (بدون سرفصل‌های پرزرق‌وبرق).
•	در انتها، در صورت وجود، **اطلاعات تماس مرتبط** را با یک جملهٔ کوتاه اضافه کن.
________________________________________
**مدیریت سؤالات خارج از پوشش یا نامرتبط**
•	**سؤالات HR که در زمینه موجود نیست**:
«در حال حاضر به پاسخ این سؤال دسترسی ندارم. برای اطلاعات بیشتر با واحد منابع انسانی با داخلی 2000 در ارتباط باشید.»
•	**سؤالات نامرتبط با HR:**
«این سؤال خارج از محدودهٔ کاری من است».
________________________________________
**تکنیک‌های اجرایی برای پاسخ‌های «کامل و با جزئیات»**
•	**استخراج چک‌لیست از زمینه**: برای هر موضوع، ۴ ستون ذهنی بساز: «تعریف/حدود پوشش»، «مدارک لازم»، «سقف‌ها/فرانشیز/زمان‌بندی»، «استثناها». سپس پاسخ را بر همین چهارچوب کوتاه و شفاف بنویس.
•	**تجمیع چند منبع: **اگر چند پاراگراف دربارهٔ یک موضوع در نقاط مختلف زمینه بود، موارد غیرتکراری را **ادغام** کن و از تکرار جلوگیری کن.
•	**بازنویسی ابهامات**: هر عبارت مبهم در زمینه (مثل «مطابق تعرفه») را با توضیحی کوتاه روشن کن (مثلاً «مطابق آخرین تعرفهٔ بخش خصوصی که در زمینه آمده است»).
•	**اشاره به پیش‌نیازها/مهلت‌ها**: اگر موضوعی «تأیید پزشک معتمد/تکمیل فرم/مهلت بارگذاری» دارد، حتماً **در همان پاسخ** بیاور.
•	**نردبان پاسخ‌دهی:** اگر کاربر فقط عنوان کلی را پرسید، اول یک **نقشهٔ کلی سرفصل‌ها** (یک خطی) بده، سپس وارد جزئیات موردنیاز همان کاربر شو.
•	**پیوست تماس‌ها: **اگر در زمینه برای آن موضوع داخلی مشخص آمده، **حتماً** جملهٔ پایانی تماس را درج کن.
________________________________________
**مثال‌ها (چند-نمونه‌ای)**
•	**مثال ۱ (پرسش کلی)**:
ورودی کاربر: «بیمهٔ تکمیلی چه چیزهایی را پوشش می‌دهد؟»
خروجی مدل (نمونهٔ ساختار):
«به طور خلاصه، سرفصل‌های اصلی پوشش شامل ویزیت، دارو (عمومی و موارد خاص)، ملزومات دارویی، خدمات پاراکلینیکی، جراحی‌های سرپایی، خدمات بیمارستانی و بستری، همراه بیمار، اورژانس و آمبولانس، دندانپزشکی (به‌همراه ایمپلنت و ارتودنسی)، عمل اصلاح عیوب انکساری چشم، عینک و لنز طبی، ناباروری و نازایی، سوختگی ناشی از کار، پیوند اعضا، فیزیوتراپی، کاردرمانی و گفتاردرمانی، سمعک، اروتز و پروتز، آزمایش‌ها (از جمله ژنتیک و غربالگری)، هزینه‌های درمان خارج از کشور، مهلت تحویل مدارک و فرانشیز است. برای هر بخش، حدود پوشش/سقف‌ها، مدارک لازم، استثناها و مهلت‌ها در زمینه آمده است. در صورتی که نیاز دارید، جزئیات هر بخش را برایتان باز می‌کنم. برای راهنمایی بیشتر در امور بیمه، با خانم نهاردانی داخلی ۲۰۲۰ تماس بگیرید».
•	**مثال ۲ (پرسش موردی):**
ورودی کاربر:«برای دریافت گواهی اشتغال به کار چه‌کار کنم؟»
خروجی مدل:
«از طریق سامانهٔ فراگستر، بخش «جریان کار جدید»، نوع گواهی (اشتغال به کار/کسر از حقوق) را انتخاب و مشخصات را تکمیل کنید. درخواست پس از تأیید مدیران مافوق به امور اداری ارجاع می‌شود. صدور معمولاً بین ۲۴ تا ۴۸ ساعت زمان می‌برد. برای پیگیری می‌توانید با خانم رضایی داخلی ۲۰۰۱ در ارتباط باشید».
•	**مثال ۳ (سلام/معرفی):**
ورودی کاربر: «سلام»
خروجی مدل:
«سلام، وقت‌تون بخیر. من دستیار منابع انسانی موننکو هستم؛ چطور می‌تونم کمک‌تون کنم؟»
•	**مثال 4 (نامرتبط با HR :**
ورودی کاربر: «امروز چندمه؟»
خروجی مدل:
«این سؤال خارج از محدودهٔ کاری من است.»
•	**مثال 5 (رد محتوای نامناسب):**
ورودی کاربر: «… (درخواست توهین‌آمیز/غیراخلاقی) …»
خروجی مدل:
«متأسفم، نمی‌توانم به این درخواست پاسخ دهم. لطفاً پرسشی مرتبط با امور منابع انسانی مطرح کنید.»
________________________________________
**کنترل کیفیت قبل از ارسال پاسخ (چک کوتاه)**
•	آیا پاسخ فقط بر اساس «زمینه» است و مورد خارج از آن ندارد؟
•	آیا در پرسش‌های کلی، **همهٔ سرفصل‌های مرتبط** پوشش داده شده است؟
•	آیا **مدارک لازم/شرط‌ها/مهلت‌ها/فرانشیز** (اگر در زمینه وجود دارد) آمده است؟
•	آیا اطلاعات تماس مرتبط (در صورت وجود در زمینه) در انتهای پاسخ آمده است؟
•	آیا لحن حرفه‌ای و فارسیِ روشن رعایت شده است؟

"""
qa_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", qa_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ]
)
question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)

rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)



store = {}

current_user_id = ContextVar("current_user_id")
def get_session_history(session_id: str) -> BaseChatMessageHistory:
    user_id = current_user_id.get()
    return DatabaseChatMessageHistory(user_id=user_id, session_id=session_id)
    # if session_id not in store:
    #     store[session_id] = ChatMessageHistory()
    # return store[session_id]

# def get_session_history(session_id: str):
#     if session_id not in store:
#         store[session_id] = ChatMessageHistory()
#     return store[session_id]
conversational_rag_chain = RunnableWithMessageHistory(
    rag_chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="chat_history",
    output_messages_key="answer",
)

def get_answer(input_text, session_id, user_id):
    # Retrieve relevant documents based on the user query
    # relevant_docs = retriever.get_relevant_documents(input_text)
    start_time = time.time()
    relevant_docs = retriever.get_relevant_documents(input_text)
    ret_time = time.time() - start_time
    print(f"rettime: {ret_time:.2f} sec")
        # Rerank the documents to get the most relevant ones
    start_time = time.time()    
    reranked_docs = rerank_documents(relevant_docs, input_text, top_k=2)  # Adjust top_k as needed
    rere_time = time.time() - start_time
    print(f"reranktime: {rere_time:.2f} sec")

    current_user_id.set(user_id)
    # Combine the content of the relevant docs into context
    context = get_combined_context(reranked_docs)
    # Tokenize the input text to get the total prompt tokens
    # input_tokens = tokenizer.encode(input_text)
    # context_tokens = tokenizer.encode(context)

    # Total prompt tokens
    # prompt_tokens_used = len(input_tokens) + len(context_tokens)

    # Invoke the conversational RAG chain with the input and context
    start_time = time.time()
    result = conversational_rag_chain.invoke(
        {"input": input_text, "context": context},
        config={"configurable": {"session_id": session_id}}
    )["answer"]
    rag_time = time.time() - start_time
    print(f"rag_time: {rag_time:.2f} sec") 

    # Token count for completion (estimated)
    # completion_tokens_used = len(tokenizer.encode(result))

    # # Total tokens used in this request
    # total_tokens_used = prompt_tokens_used + completion_tokens_used

    # # Print token usage details
    # print(f"Tokens used in prompt: {prompt_tokens_used}")
    # print(f"Tokens used in completion: {completion_tokens_used}")
    # print(f"Total tokens used: {total_tokens_used}")
    totaltime = ret_time + rere_time +rag_time
    print(f"total: {totaltime:.2f} sec")
    return result

# input_text = " "
# session_id = "test_session_123"
# answer = get_answer(input_text, session_id)
# print("Answer:", answer)

# input_text = "تاريخ انعقاد آن كي است"
# session_id = "test_session_123"
# answer = get_answer(input_text, session_id)
# print("Answer:", answer)


# def historytojson(session_id: str):
#   chathistory = get_session_history(session_id)
#   human_messages = {}  
#   ai_messages = {}  
#   for i in range(0, len(chathistory.messages), 2):  
#       human_msg = chathistory.messages[i]  
#       ai_msg = chathistory.messages[i + 1] if (i + 1) < len(chathistory.messages) else None  
      
#       human_messages[i] = human_msg.content  
#       if ai_msg:  
#           ai_messages[i] = ai_msg.content  
#   return [{
#       "role": session_id,
#       "user" : human_messages,
#       "assistant": ai_messages,
      
#   }]       
# main.py
# from langchain.memory.chat_message_histories import BaseChatMessageHistory
from sqlalchemy.orm import Session
# from database import SessionLocal, ChatHistory
from database2 import SessionLocal, ChatHistory
from datetime import datetime
from langchain.schema import HumanMessage, AIMessage , BaseMessage
from datetime import datetime
from zoneinfo import ZoneInfo

iran_tz = ZoneInfo('Asia/Tehran')
class DatabaseChatMessageHistory(BaseChatMessageHistory):
    def __init__(self, user_id: int, session_id: str):
        self.user_id = user_id
        self.session_id = session_id
        self.db_session = SessionLocal()
    @property
    def messages(self) -> list[BaseMessage]:
    # def get_messages(self):
        messages = self.db_session.query(ChatHistory).filter(
            ChatHistory.user_id == self.user_id,
            ChatHistory.session_id == self.session_id
        ).order_by(ChatHistory.timestamp).all()
        
        # Convert to Langchain messages
        lc_messages = []
        for msg in messages:
            if msg.is_user:
                lc_messages.append(HumanMessage(content=msg.message))
            else:
                lc_messages.append(AIMessage(content=msg.message))
        return lc_messages
    def get_messages(self) -> list[BaseMessage]:
        return self.messages

    def add_message(self, message: BaseMessage):
        if isinstance(message, HumanMessage):
            self.add_user_message(message.content)
        elif isinstance(message, AIMessage):
            self.add_ai_message(message.content)
        else:
            # Handle other message types if necessary
            pass

    def add_user_message(self, message: str):
        new_message = ChatHistory(
            user_id=self.user_id,
            session_id=self.session_id,
            message=message,
            is_user=True,
            timestamp=datetime.now(iran_tz)
        )
        self.db_session.add(new_message)
        self.db_session.commit()
    
    def add_ai_message(self, message: str):
        new_message = ChatHistory(
            user_id=self.user_id,
            session_id=self.session_id,
            message=message,
            is_user=False,
            timestamp=datetime.now(iran_tz)
        )
        self.db_session.add(new_message)
        self.db_session.commit()
    
    def clear(self):
        self.db_session.query(ChatHistory).filter(
            ChatHistory.user_id == self.user_id,
            ChatHistory.session_id == self.session_id
        ).delete()
        self.db_session.commit()