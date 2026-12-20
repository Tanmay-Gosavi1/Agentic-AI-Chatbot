from unittest import result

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
    '.txt'
}

def load_text(file_path : str) -> str : 
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix not in ALLOWED_EXTENSION : 
        raise ValueError("Unsupported file type. Only .pdf , .docs and .txt supported!")

    if suffix == ".pdf" : 
        loader = PyMuPDFLoader(path)
    elif suffix == ".docx" : 
        loader = Docx2txtLoader(path)
    else :
        loader = TextLoader(path , encoding='utf-8')

    raw_text = loader.load()
    return raw_text

def add_document_to_rag(file_path : str , thread_id : str):
    raw_docs = load_text(file_path)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size = CHUNK_SIZE ,
        chunk_overlap = CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(raw_docs)

    # Metadata enrichment
    for c in chunks : 
        c.metadata['source_name'] = Path(__file__).name ,
        c.metadata['thread_id'] = thread_id

    print(f"{len(chunks)} created from the uploaded pdf")

    vectorStore.add_documents(chunks)

    return {
        "file_name" : Path(__file__).name,
        "chunks" : int(len(chunks))
    }

def retrieve_from_rag(query : str , thread_id : str , k : int ) : 

    docs = vectorStore.similarity_search(
        query=query ,
        k=k ,
        filter={"thread_id" == thread_id}
    )

    if not docs : 
        return "No relevant uploaded docs"

    results = []

    for i , d in enumerate(docs , start =1 ):
        source = d.metadata.get("source_name", "Uploaded document")
        result.append(f"[Source : {source}] \nContent : {d.page_content}")

    return "\n\n".join(results)