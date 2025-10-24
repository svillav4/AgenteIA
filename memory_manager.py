# memory_manager.py
import os
from supabase import create_client, Client
from langchain_core.messages import HumanMessage, AIMessage
from typing import List, Union

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ADVERTENCIA: SUPABASE_URL o SUPABASE_KEY no configuradas en .env")
    supabase: Client = None
else:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def get_chat_history(user_id) -> List[Union[HumanMessage, AIMessage]]:
    if not supabase:
        return []
    try:
        response = supabase.table('chat_history') \
            .select('*') \
            .eq('user_id', str(user_id)) \
            .order('timestamp', desc=False) \
            .execute()
        messages = []
        if response.data:
            for record in response.data:
                role = record.get('sender_role')
                text = record.get('message', '')
                if role == 'user':
                    messages.append(HumanMessage(content=text))
                elif role == 'ai':
                    messages.append(AIMessage(content=text))
        return messages
    except Exception as e:
        print(f"Error al obtener historial: {e}")
        return []

def add_message_to_history(user_id: str, sender_role: str, message: str):
    if not supabase:
        print("No se guardó el mensaje: cliente Supabase no inicializado.")
        return
    try:
        supabase.table('chat_history').insert({
            'user_id': str(user_id),
            'sender_role': sender_role,
            'message': message
        }).execute()
    except Exception as e:
        print(f"Error al guardar en Supabase: {e}")
