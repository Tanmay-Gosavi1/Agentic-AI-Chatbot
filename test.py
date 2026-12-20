from langchain.messages import HumanMessage
from agentic_chatbot.dbSchema import init_db
from agentic_chatbot.agent import get_agent 

agent = get_agent('gemini-3.5-flash-lite')
init_db()

config = {
    "configurable" : {
        'thread_id' : "test-thread-2"
    }
}

for message_chunk , metadata in agent.stream({
    'messages' : [HumanMessage(content="Hey, I'm tanmay and i code in cpp")]},
    config = config , stream_mode = 'messages') : 

    if message_chunk.content : 
        print(message_chunk.content , end=" " , flush=True)