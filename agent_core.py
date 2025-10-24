import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableSequence
from langchain_core.messages import HumanMessage, AIMessage

# Cargar variables de entorno
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY no encontrado en .env")

# 1. Inicializar el LLM
# Usamos Llama 3 v a Groq. Es r pido y potente.
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=GROQ_API_KEY,
    temperature=0.3
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "Eres un asistente de IA útil y conciso. Responde de forma clara."),
    ("human", "{input}")
])

agent_executor = RunnableSequence(prompt | llm)

def invoke_agent(user_input, chat_history_messages=None):
    try:
        response = agent_executor.invoke({"input": user_input})
        if hasattr(response, "content"):
            return {"output": response.content}
        elif isinstance(response, str):
            return {"output": response}
        else:
            return {"output": str(response)}
    except Exception as e:
        return {"output": f"Error interno en el agente: {e}"}
    
