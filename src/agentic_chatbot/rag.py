from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyMuPDFLoader , TextLoader , Docx2txtLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pathlib import Path
from config import EMBEDDING_MODEL , CHUNK_OVERLAP , CHUNK_SIZE
from dotenv import load_dotenv

load_dotenv()

Path('uploads').mkdir(exist_ok=True)
Path('chroma_db').mkdir(exist_ok=True)

embedding_model = GoogleGenerativeAIEmbeddings(
    model=EMBEDDING_MODEL
)

vectorStore = Chroma(
    collection_name="agentic_chat_docs",
    embedding_function=embedding_model,
    persist_directory="chroma_db"
)

ALLOWED_EXTENSION = {
    '.pdf',
    '.docx',
    '.txt',
    '.md',
    '.py',
    '.csv'
}

def load_text(file_path : str) -> str : 
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix not in ALLOWED_EXTENSION : 
        raise ValueError("Unsupported file type. Only PDF, DOCX, TXT, MD, PY, and CSV files are supported.")

    if suffix == ".pdf" : 
        loader = PyMuPDFLoader(str(path))
    elif suffix == ".docx" : 
        loader = Docx2txtLoader(str(path))
    else :
        loader = TextLoader(str(path) , encoding='utf-8')

    raw_text = loader.load()
    return raw_text

def add_document_to_rag(file_path : str , thread_id : str):
    raw_docs = load_text(file_path)

    if not raw_docs or not any(doc.page_content.strip() for doc in raw_docs):
        raise ValueError("No readable text found in the uploaded document.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size = CHUNK_SIZE ,
        chunk_overlap = CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(raw_docs)

    if not chunks:
        raise ValueError("Document did not produce any text chunks.")

    # Metadata enrichment
    for c in chunks : 
        c.metadata['source_name'] = Path(file_path).name 
        c.metadata['thread_id'] = thread_id

    print(f"Created {len(chunks)} chunks from {Path(file_path).name}")

    vectorStore.add_documents(chunks)

    return {
        "filename" : Path(file_path).name,
        "chunks" : int(len(chunks))
    }

def retrieve_from_rag(query : str , thread_id : str , k : int = 3 ) : 

    docs = vectorStore.similarity_search(
        query=query ,
        k=k ,
        filter={"thread_id" : thread_id}
    )

    if not docs : 
        return "No relevant uploaded docs"

    results = []

    for i , d in enumerate(docs , start =1 ):
        source = d.metadata.get("source_name", "Uploaded document")
        results.append(f"[Source : {source}] \nContent : {d.page_content}")

    return "\n\n".join(results)