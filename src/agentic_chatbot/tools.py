import math 
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_tavily import TavilySearch
from agentic_chatbot.dbSchema import save_memory , search_memory
from agentic_chatbot.rag import retrieve_from_rag

load_dotenv()

CURRENT_THREAD_ID = "default"
def set_current_thread_id(thread_id : str):
    global CURRENT_THREAD_ID
    CURRENT_THREAD_ID = thread_id

web_search = TavilySearch(
    max_results = 5 ,
    topic = 'general' ,
    search_depth = "advanced"
)

@tool 
def calculator(expression : str) -> str :
    """
    Useful for simple math calculations.
    Input should be a valid math expression.
    Example: 2 + 2, math.sqrt(16), 10 * 5
    """

    try:
        allowed = {
            "math": math,
            "abs": abs,
            "round": round,
            "min": min,
            "max": max,
            "sum": sum
        }

        result = eval(expression, {"__builtins__": {}}, allowed)
        return str(result)

    except Exception as e:
        return f"Calculation error: {str(e)}"

@tool
def recall_memory() :
    """
    Recall saved long-term memories about the user or this conversation.
    """

    memories = search_memory(thread_id=CURRENT_THREAD_ID)
    return memories

@tool 
def remember_memory(memory : str) -> str :
    """
    Save an important user name, preference or fact into long-term memory.
    Use this when the user its worth remembering for future convo.
    A Memory must be short and atomic.
    """

    save_memory(thread_id=CURRENT_THREAD_ID , memory=memory)

@tool
def search_uploaded_document(query : str) : 
    """
    Search uploaded documents for relevant information.
    Use this when the user asks about uploaded PDFs, DOCX, TXT, notes, files, or documents.
    """

    return retrieve_from_rag(query , thread_id=CURRENT_THREAD_ID)

tools = [web_search , calculator , recall_memory , remember_memory , search_uploaded_document]