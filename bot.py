import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

# Importar nuestra lógica (asumiendo que están en la misma ruta)
# 'invoke_agent' es la función principal que interactúa con tu modelo de IA/LangChain.
from agent_core import invoke_agent 
# 'get_chat_history' y 'add_message_to_history' gestionan la memoria (Supabase).
from memory_manager import get_chat_history, add_message_to_history 

# --- Configuración Inicial ---
# Cargar variables de entorno desde el archivo .env
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TELEGRAM_TOKEN:
    raise ValueError("La variable de entorno TELEGRAM_TOKEN no está configurada.")

# --- Funciones Handler de Telegram ---

# Función para el comando /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde al comando /start."""
    await update.message.reply_text('¡Hola! Soy tu agente IA. Pregúntame algo.')

# Función principal que maneja los mensajes de texto
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Procesa el mensaje del usuario, interactúa con el agente IA y responde.
    También gestiona la memoria de la conversación.
    """
    user_id = update.message.from_user.id
    user_message = update.message.text

    # 1. Guardar el mensaje del usuario en la memoria
    add_message_to_history(user_id, 'user', user_message)

    # 2. Obtener el historial de chat (incluyendo el nuevo mensaje)
    # Esto le da contexto al agente IA.
    chat_history = get_chat_history(user_id)

    # 3. Invocar al agente (el cerebro)
    try:
        # Notificar a Telegram que el bot está "escribiendo..."
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action='typing'
        )

        # La función 'invoke_agent' debe aceptar el mensaje y el historial
        response = invoke_agent(user_message, chat_history)
        ai_message = response['output']

    except Exception as e:
        print(f"Error invocando al agente: {e}")
        ai_message = "Lo siento, tuve un error interno al procesar tu solicitud."

    # 4. Guardar la respuesta de la IA en la memoria
    add_message_to_history(user_id, 'ai', ai_message)

    # 5. Enviar la respuesta al usuario
    await update.message.reply_text(ai_message)

# --- Función Principal (Ejecución del Bot) ---

def main():
    """Configura y ejecuta el bot de Telegram."""
    print("Iniciando el bot...")
    
    # Construir la aplicación con el token de Telegram
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Añadir handlers
    # Comando /start
    application.add_handler(CommandHandler("start", start))
    
    # Handler de mensajes: Filtra solo mensajes de texto (no comandos)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Iniciar el bot: mantiene la aplicación ejecutándose hasta que se detiene
    print("Bot en funcionamiento. Presiona Ctrl+C para detener.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()