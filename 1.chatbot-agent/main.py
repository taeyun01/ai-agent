from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    filters,
)
from env import TELEGRAM_BOT_TOKEN
from chatbot_crew import ChatBotCrew
from db import add_to_conversation


async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:

    if update.message is None or update.message.text is None:
        return

    user_message = update.message.text  # 유저가 보낸 메세지

    chatbot_crew = ChatBotCrew()  # 챗봇 크루 인스턴스 생성

    result = chatbot_crew.crew().kickoff(
        inputs={"message": user_message}
    )  # 챗봇 크루 실행

    bot_response = result.raw

    add_to_conversation(user_message, bot_response)

    await update.message.reply_text(result.raw)  # 유저에게 응답 보내기


app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

app.add_handler(MessageHandler(filters.TEXT, handler))

app.run_polling()
