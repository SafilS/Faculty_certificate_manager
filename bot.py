import os
import mysql.connector
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from .env import key

BOT_TOKEN = key

os.makedirs("certificates", exist_ok=True)

# MySQL connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Safil786$$",
    database="telegram_bot"
)
cursor = conn.cursor()

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("👋 Please enter your *full name*:", parse_mode="Markdown")

# Get name
async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "user_name" not in context.user_data:
        context.user_data["user_name"] = update.message.text.strip()
        await update.message.reply_text(
            f"Thanks *{context.user_data['user_name']}* ✅\n\n"
            "📄 Now upload your certificate (PDF / Image).",
            parse_mode="Markdown"
        )

# Handle documents
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "user_name" not in context.user_data:
        await update.message.reply_text("⚠️ Please enter your name first using /start.")
        return

    user_id = update.message.from_user.id
    user_name = context.user_data["user_name"]
    document = update.message.document

    file = await document.get_file()
    file_path = f"certificates/{user_id}_{document.file_name}"
    await file.download_to_drive(file_path)

    cursor.execute(
        """
        INSERT INTO certificates (telegram_user_id, user_name, file_name, file_path)
        VALUES (%s, %s, %s, %s)
        """,
        (str(user_id), user_name, document.file_name, file_path)
    )
    conn.commit()

    await update.message.reply_text("✅ Certificate uploaded successfully!")
    context.user_data.clear()

# Handle images
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "user_name" not in context.user_data:
        await update.message.reply_text("⚠️ Please enter your name first using /start.")
        return

    user_id = update.message.from_user.id
    user_name = context.user_data["user_name"]
    photo = update.message.photo[-1]

    file = await photo.get_file()
    file_path = f"certificates/{user_id}_certificate.jpg"
    await file.download_to_drive(file_path)

    cursor.execute(
        """
        INSERT INTO certificates (telegram_user_id, user_name, file_name, file_path)
        VALUES (%s, %s, %s, %s)
        """,
        (str(user_id), user_name, "certificate.jpg", file_path)
    )
    conn.commit()

    await update.message.reply_text("✅ Certificate uploaded successfully!")
    context.user_data.clear()

# Bot init
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_name))
app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

print("🤖 Certificate Bot running with MySQL...")
app.run_polling()
