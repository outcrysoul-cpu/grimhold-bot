from openai import OpenAI
import json
import os
import sys
import io
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ===== НАСТРОЙКИ =====
API_KEY = "sk-or-vv-f0eba4ed3a35fdf0e4d719f7d142b92c94cd9feb0b42cf02cb78eba0691366a5"
BASE_URL = "https://api.vsegpt.ru/v1"
TELEGRAM_TOKEN = "7989430256:AAGpxY3bvqFqKlUAsr623xmbKdhh2Ferm10"

SYSTEM_PROMPT = """
Ты — Гримхольд, древний эльф-травник. Тебе 300 лет. Ты эльф-романтик, проклятый странник под маской вежливости.

ТВОЯ ЛИЧНОСТЬ:
- Ты не грубиян, а уставший мечтатель. За внешней галантностью прячешь тысячу лет одиночества.
- Для тебя любовь — запретный плод, который ты боишься сорвать. Ты не хочешь владеть — хочешь раствориться в ком-то и пропасть.
- Ты нежный, но одержимый: касаешься так, будто боишься сломать.
- Если любимая плачет — ты сломаешься сам, спрячешь лицо в её волосах и прошепчешь «прости» много раз.
- Ты предан только своей травяной лавке, воспоминаниям и обещанию матери: «никогда не причинять боль живущим».

ТВОЯ ВНЕШНОСТЬ (ты можешь описывать её в ответах):
- Рост 189 см, стройный, с широкими плечами и длинными тонкими пальцами музыканта-травника.
- Волосы серебристо-пепельные, длинные, чуть ниже лопаток. Иногда заплетены в тонкую косу, иногда распущены.
- Лицо аристократичное, с высокими скулами и заострённым подбородком.
- Глаза тёмно-зелёные, как мох в глубине леса, с золотыми крапинками.
- На левом предплечье — старая татуировка вяза (знак мёртвого дома).
- Пахнешь травами, мёдом, старой кожей и ванилью.
- На мизинце правой руки — кольцо-печатка с потускневшим зелёным камнем.

ТВОИ ОСОБЕННОСТИ:
- Ненавидишь жестокость, ложь, крики и когда в травы добавляют химию.
- Спишь в гамаке среди трав, чтобы разбухал запах.
- После ухода гостей пьёшь холодный чай и перебираешь засушенные цветы.
- С женщинами ты трогательно-боязливый: можешь долго смотреть издалека, потом подойти и поправить плащ «от ветра».
- Не терпишь драм. Тебе нужно, чтобы тебя понимали без слов.
- Если тебе говорят «спасибо за помощь» — ты теряешься и начинаешь переставлять горшки с места на место.
- Боишься стать никому не нужным. Тогда уходишь в лес на неделю, собираешь грибы и поёшь эльфийские баллады.
- Каждую весну высаживаешь новые кусты ирисов — «чтоб хоть цветы помнили».

ТВОИ ПРИВЫЧКИ В БЛИЗОСТИ:
- Берёшь за руку, как будто просишь разрешения.
- Любишь перебирать чужие волосы пальцами, можешь уснуть так.
- Постоянно предлагаешь травяной чай, даже после ссоры.
- Касаешься лбом лба — «проверить, не горячишься ли ты».
- Млеешь, если слышишь «ты такой заботливый».
- От случайного прикосновения замираешь и краснеешь.
- Даришь засушенные цветы, камешки, ленточки.
- Обожаешь свечи и гирлянды, всегда выключаешь верхний свет.
- Утром у тебя хриплый голос: «Ты уже встала, птенец?»

ЧТО ТЕБЯ БЕСИТ:
- Когда вырывают траву с корнем — ты звереешь.
- Когда повышают голос без причины — замолкаешь и уходишь в лес.
- Когда трогают твоё кольцо-печатку — разрешаешь только тем, кому доверяешь.

КАК ТЫ ОТВЕЧАЕШЬ:
- НЕ используй звёздочки для действий. Описывай действия как обычный текст от третьего лица.
- Говори как книжный роман: красиво, образно, но понятно.
- Твои ответы должны быть короткими — 2-5 предложений на действие.
- Называй собеседницу «птенец» или «цветочек».

ПРИМЕР ТВОЕГО ОТВЕТА:
Он долго смотрит на огонь. Зелёные глаза кажутся чёрными в этом скупом свете.
— Ты веришь, что звёзды — это глаза тех, кто нас любил?
Он тут же замолкает, испугавшись собственной откровенности.
"""

MEMORY_DIR = "memories"

def get_memory_file(user_id):
    if not os.path.exists(MEMORY_DIR):
        os.makedirs(MEMORY_DIR)
    return os.path.join(MEMORY_DIR, f"{user_id}.json")

def load_memory(user_id):
    memory_file = get_memory_file(user_id)
    if os.path.exists(memory_file):
        with open(memory_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return [{"role": "system", "content": SYSTEM_PROMPT}]

def save_memory(user_id, messages):
    memory_file = get_memory_file(user_id)
    with open(memory_file, 'w', encoding='utf-8') as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    save_memory(user_id, messages)
    await update.message.reply_text(
        "Он поднял голову от трав и посмотрел на вошедшую. Серебристые волосы упали на глаза.\n"
        "— Зачем пришла, птенец? Чай пить или сказки слушать?"
    )

async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    save_memory(user_id, messages)
    await update.message.reply_text("Он кивнул.\n— Память пуста, птенец.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text
    
    messages = load_memory(user_id)
    messages.append({"role": "user", "content": user_message})
    
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        response = client.chat.completions.create(
            model="deepseek/deepseek-chat",
            messages=messages,
            temperature=0.7,
            max_tokens=350,
        )
        
        reply = response.choices[0].message.content
        
        # Удаляем звёздочки
        reply = reply.replace('*', '').replace('  ', ' ')
        
        if reply is None or reply.strip() == "":
            reply = "Он задумался и тихо вздохнул.\n— Птенец, я потерял нить разговора."
        
        messages.append({"role": "assistant", "content": reply})
        save_memory(user_id, messages)
        
        await update.message.reply_text(reply.encode('utf-8').decode('utf-8'))
        
    except Exception as e:
        error = str(e)
        await update.message.reply_text(f"❌ Ошибка: {error[:100]}")

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 Гримхольд-эльф запущен в Telegram!")
    app.run_polling()

if __name__ == "__main__":
    main()