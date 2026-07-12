from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from deep_translator import GoogleTranslator
import easyocr
import fitz

from gtts import gTTS
import os

from dotenv import load_dotenv
load_dotenv()

BOT_TOKEN = os.getenv("8634021463:AAGA0mtA_4jlCWGzkNDX-ovozKpXX51wMJU")

from dotenv import load_dotenv
import os

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

print("Current folder:", os.getcwd())
print("Files in folder:", os.listdir())
print("BOT_TOKEN:", BOT_TOKEN)


reader = easyocr.Reader(['en'])
user_languages = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
    ["🇬🇧 English", "🇮🇳 Telugu"],
    ["🇮🇳 Hindi", "🇮🇳 Tamil"],
    ["🇮🇳 Kannada", "🇮🇳 Malayalam"],
    ["🇮🇳 Marathi", "🇮🇳 Bengali"],
    ["🇮🇳 Gujarati", "🇮🇳 Punjabi"],
    ["🇮🇳 Odia", "🇮🇳 Assamese"],
    ["🇮🇳 Urdu", "🇩🇪 German"],
    ["🇫🇷 French", "🇪🇸 Spanish"],
    ["🇷🇺 Russian", "🇮🇹 Italian"],
    ["🇯🇵 Japanese", "🇰🇷 Korean"],
    ["🇨🇳 Chinese", "🇸🇦 Arabic"],
    ["🇹🇷 Turkish", "🇵🇹 Portuguese"],
    ["🇹🇭 Thai", "🇻🇳 Vietnamese"],
    ["🇳🇱 Dutch", "🇵🇱 Polish"],
    ["🇬🇷 Greek", "🇮🇩 Indonesian"]
]

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    await update.message.reply_text(
        "👋 Welcome to AI Translator Bot!\n\nChoose your language:",
        reply_markup=reply_markup
    )


async def translate_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text

    language_map = {
    "🇬🇧 English": "en",
    "🇮🇳 Telugu": "te",
    "🇮🇳 Hindi": "hi",
    "🇮🇳 Tamil": "ta",
    "🇮🇳 Kannada": "kn",
    "🇮🇳 Malayalam": "ml",
    "🇮🇳 Marathi": "mr",
    "🇮🇳 Bengali": "bn",
    "🇮🇳 Gujarati": "gu",
    "🇮🇳 Punjabi": "pa",
    "🇮🇳 Odia": "or",
    "🇮🇳 Assamese": "as",
    "🇮🇳 Urdu": "ur",
    "🇩🇪 German": "de",
    "🇫🇷 French": "fr",
    "🇪🇸 Spanish": "es",
    "🇷🇺 Russian": "ru",
    "🇮🇹 Italian": "it",
    "🇯🇵 Japanese": "ja",
    "🇰🇷 Korean": "ko",
    "🇨🇳 Chinese": "zh-CN",
    "🇸🇦 Arabic": "ar",
    "🇹🇷 Turkish": "tr",
    "🇵🇹 Portuguese": "pt",
    "🇹🇭 Thai": "th",
    "🇻🇳 Vietnamese": "vi",
    "🇳🇱 Dutch": "nl",
    "🇵🇱 Polish": "pl",
    "🇬🇷 Greek": "el",
    "🇮🇩 Indonesian": "id"
}

    chat_id = update.effective_chat.id

    if text in language_map:
        user_languages[chat_id] = language_map[text]
        await update.message.reply_text(
            f"✅ Language selected: {text}\n\nNow send me any text."
        )
        return

    target = user_languages.get(chat_id, "te")

    translated = GoogleTranslator(
        source="auto",
        target=target
    ).translate(text)

    # Send translated text
    await update.message.reply_text(translated)

    # Create speech
    tts = gTTS(text=translated, lang=target)

    audio_file = "translation.mp3"

    tts.save(audio_file)

    # Send audio
    with open(audio_file, "rb") as audio:
        await update.message.reply_voice(audio)

    # Delete audio file
    os.remove(audio_file)

async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    photo = update.message.photo[-1]

    file = await photo.get_file()

    await file.download_to_drive("image.jpg")

    result = reader.readtext("image.jpg", detail=0)

    if not result:
        await update.message.reply_text("❌ No text found in the image.")
        return

    extracted_text = "\n".join(result)

    chat_id = update.effective_chat.id
    target = user_languages.get(chat_id, "te")

    translated = GoogleTranslator(
        source="auto",
        target=target
    ).translate(extracted_text)

    await update.message.reply_text(
        f"📄 Extracted Text:\n\n{extracted_text}\n\n🌍 Translation:\n\n{translated}"
    )  

    os.remove("image.jpg") 

async def pdf_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    document = update.message.document

    if not document.file_name.lower().endswith(".pdf"):
        return

    file = await document.get_file()

    await file.download_to_drive("document.pdf")

    pdf = fitz.open("document.pdf")

    extracted_text = ""

    for page in pdf:
        extracted_text += page.get_text()

    pdf.close()

    if extracted_text.strip() == "":
        await update.message.reply_text("❌ No text found in the PDF.")
        return

    chat_id = update.effective_chat.id
    target = user_languages.get(chat_id, "te")

    translated = GoogleTranslator(
        source="auto",
        target=target
    ).translate(extracted_text[:4000])

    await update.message.reply_text(
        f"📄 PDF Translation:\n\n{translated}"
    )    

    os.remove("document.pdf")
    
def main():

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, translate_message)
    )

    app.add_handler(
        MessageHandler(filters.PHOTO, photo_handler)
    )

    app.add_handler(
        MessageHandler(filters.Document.PDF, pdf_handler)
    )

    print("🤖 Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
