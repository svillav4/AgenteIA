import os
from supabase import create_client, Client
from langchain_core.messages import HumanMessage, AIMessage
from typing import List, Union

# --- Configuración de Supabase ---
# Se asume que estas variables de entorno están cargadas.
# SUPABASE_URL = os.getenv("SUPABASE_URL")
# SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Inicializar cliente de Supabase (Asumiendo que las variables de entorno están cargadas correctamente)
try:
    SUPABASE_URL = os.environ.get("SUPABASE_URL")
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Variables de entorno SUPABASE_URL o SUPABASE_KEY no están configuradas.")
    
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    print(f"Error al inicializar cliente de Supabase: {e}")
    # Considera manejar este error de forma más robusta en un entorno de producción.
    supabase = None


def get_chat_history(user_id) -> List[Union[HumanMessage, AIMessage]]:
    """
    Obtiene el historial de chat para un user_id y lo formatea para LangChain.
    
    Args:
        user_id: El ID del usuario cuyo historial se quiere obtener.
        
    Returns:
        Una lista de objetos HumanMessage o AIMessage.
    """
    if not supabase:
        print("Error: Cliente de Supabase no inicializado.")
        return []

    messages = []
    try:
        # Consulta la tabla 'chat_history'
        response = supabase.table('chat_history') \
            .select('*') \
            .eq('user_id', str(user_id)) \
            .order('timestamp', desc=False) \
            .execute()
        
        # Formatea los datos para LangChain
        if response.data:
            for record in response.data:
                # Asegúrate de que 'sender_role' y 'message' existen en el registro
                if 'sender_role' in record and 'message' in record:
                    if record['sender_role'] == 'user':
                        messages.append(HumanMessage(content=record['message']))
                    elif record['sender_role'] == 'ai':
                        messages.append(AIMessage(content=record['message']))
        
    except Exception as e:
        print(f"Error al obtener el historial de Supabase: {e}")
    
    return messages


def add_message_to_history(user_id: str, sender_role: str, message: str):
    """
    Añade un nuevo mensaje (de 'user' o 'ai') a la base de datos.
    
    Args:
        user_id: El ID del usuario.
        sender_role: El rol del remitente ('user' o 'ai').
        message: El contenido del mensaje.
    """
    if not supabase:
        print("Error: Cliente de Supabase no inicializado. No se pudo guardar el mensaje.")
        return

    try:
        # Inserta un nuevo registro
        supabase.table('chat_history').insert({
            'user_id': str(user_id),
            'sender_role': sender_role,
            'message': message
            # Nota: 'timestamp' debe ser una columna con valor por defecto en la BD (ej. now())
        }).execute()
        
    except Exception as e:
        print(f"Error al guardar en Supabase: {e}")