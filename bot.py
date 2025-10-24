# bot.py
import os
import asyncio
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ChatAction

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN no configurado en .env")

from agent_core import invoke_agent
from memory_manager import get_chat_history, add_message_to_history

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('¡Hola! Soy tu agente IA. Pregúntame algo.')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_message = update.message.text

    # Guardar mensaje de usuario
    add_message_to_history(user_id, 'user', user_message)

    # Obtener historial formateado para LangChain
    chat_history = get_chat_history(user_id)

    # Mostrar estado "escribiendo..."
    try:
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    except Exception:
        pass  # no crítico

    # Llamada bloqueante a invoke_agent -> ejecutar en hilo aparte
    try:
        result = await asyncio.to_thread(invoke_agent, user_message, chat_history)
        # Normalizar salida
        ai_message = result.get('output') if isinstance(result, dict) else str(result)
    except Exception as e:
        logger.exception("Error invocando al agente:")
        ai_message = "Lo siento, tuve un error interno al procesar tu solicitud."

    # Guardar respuesta AI
    add_message_to_history(user_id, 'ai', ai_message)

    # Responder usuario
    await update.message.reply_text(ai_message)

def main():
    print("Iniciando bot...")
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot en polling. Ctrl+C para detener.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
