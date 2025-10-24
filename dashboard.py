# dashboard.py
import streamlit as st
import pandas as pd
from memory_manager import supabase

def load_all_data():
    if not supabase:
        st.error("Supabase no configurado. Revisa .env")
        return pd.DataFrame()
    try:
        response = supabase.table('chat_history') \
            .select('*') \
            .order('timestamp', desc=True) \
            .execute()
        return pd.DataFrame(response.data)
    except Exception as e:
        st.error(f"Error al cargar datos: {e}")
        return pd.DataFrame()

st.set_page_config(page_title="Dashboard de Agente IA", layout="wide")
st.title("Monitoring Dashboard del Agente IA")

df = load_all_data()

if df.empty:
    st.warning("No hay conversaciones en la base de datos.")
else:
    st.header("Visor de Conversaciones")
    all_users = df['user_id'].unique()
    selected_user = st.selectbox("Selecciona un User ID para ver su chat:", all_users)
    if selected_user:
        user_chat_df = df[df['user_id'] == selected_user].sort_values(by="timestamp")
        for index, row in user_chat_df.iterrows():
            role = row.get('sender_role', 'user')
            with st.chat_message(name=role, avatar="👤" if role == 'user' else "🤖"):
                st.write(f"**{role}**:")
                st.write(row.get('message', ''))
                st.caption(f"_{row.get('timestamp', '')}_")

    with st.expander("Ver todos los datos crudos (Raw Data)"):
        st.dataframe(df)

if st.button("Refrescar Datos"):
    st.experimental_rerun()
