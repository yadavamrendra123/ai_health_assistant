from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import HuggingFacePipeline
from transformers import pipeline
import os
from config import Config

def setup_rag():
    """
    Set up the RAG system: load documents, split, embed, and create vector store and QA chain.
    """
    logging.info("Setting up RAG system...")
    # Load documents
    loader = TextLoader(Config.KB_PATH)
    documents = loader.load()
    logging.info(f"Loaded {len(documents)} documents from knowledge base")

    # Split documents
    text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = text_splitter.split_documents(documents)
    logging.info(f"Split into {len(docs)} document chunks")

    # Embeddings
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    logging.info("Initialized embeddings model")

    # Vector store
    vectorstore = FAISS.from_documents(docs, embeddings)
    logging.info("Created FAISS vector store")

    # LLM
    pipe = pipeline("text-generation", model=Config.MODEL_NAME, max_new_tokens=Config.MAX_NEW_TOKENS, temperature=Config.TEMPERATURE, do_sample=True)
    llm = HuggingFacePipeline(pipeline=pipe)
    logging.info(f"Initialized LLM: {Config.MODEL_NAME}")

    # QA chain
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    prompt = ChatPromptTemplate.from_template("""Analyze this medical report: {report}. Use the following context: {context}. Provide insights on the condition, precautions to take, and recommended food items.""")

    def format_docs(docs):
        context = "\n\n".join(doc.page_content for doc in docs)
        return context[:2000]  # Truncate to 2000 characters

    qa = (
        {"context": retriever | format_docs, "report": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    return qa

def query_rag(qa_chain, query):
    """
    Query the RAG system with a medical report text.
    """
    logging.info(f"Querying RAG with report of length {len(query)} characters")
    try:
        result = qa_chain.invoke(query)
        logging.info("RAG query completed successfully")
        return result
    except Exception as e:
        logging.error(f"Error during RAG query: {str(e)}")
        raise