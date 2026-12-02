import os
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters
from openai import OpenAI

app = Flask(__name__)

TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
OPENAI_KEY = os.environ["OPENAI_API_KEY"]

client = OpenAI(api_key=OPENAI_KEY)

application = Application.builder().token(TELEGRAM_TOKEN).build()


async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = update.message.text

    response = client.responses.create(
        model="gpt-5-mini",
        instructions=(
            "أنت مساعد تعليمي عربي. "
            "حل السؤال بشكل واضح وبسيط، واشرح خطوات الحل. "
            "إذا كان السؤال من مادة دراسية، اذكر الإجابة ثم سببها."
        ),
        input=question
    )

    await update.message.reply_text(response.output_text)


application.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, answer)
)


@app.get("/")
def home():
    return "Bot is running"


@app.post("/webhook")
async def webhook():
    data = request.get_json(force=True)
    update = Update.de_json(data, application.bot)
    await application.process_update(update)
    return "ok"


if __name__ == "__main__":
    import asyncio
    asyncio.run(application.initialize())
    asyncio.run(application.start())

    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
