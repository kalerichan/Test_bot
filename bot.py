import logging
import asyncio
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from dotenv import load_dotenv

# ================== ЗАГРУЗКА ПЕРЕМЕННЫХ ОКРУЖЕНИЯ ==================
load_dotenv()
TOKEN = os.environ.get('BOT_TOKEN')
CHANNEL_ID = os.environ.get('CHANNEL_ID', '@kalerichan')
DIAGNOSTIC_LINK = os.environ.get('DIAGNOSTIC_LINK', 'https://t.me/valeriasereda')

if not TOKEN:
    raise ValueError("Переменная окружения BOT_TOKEN не задана!")

# ================== ДАННЫЕ ТЕСТА ==================
ANSWER_OPTIONS = [
    ("Нет", 0),
    ("Скорее, нет", 1),
    ("Не уверена", 2),
    ("Скорее, да", 3),
    ("Да", 4)
]

QUESTIONS = [
    "Когда мне предлагают что-то новое (работу, проект, обучение), я сначала думаю: «А что я сама хочу?»",
    "Я могу назвать минимум три своих желания на ближайшие полгода.",
    "Мне легко отказываться от того, что мне не подходит.",
    "Когда я принимаю решение, страх разочаровать других людей редко влияет на мой выбор.",
    "Я чувствую, что управляю своей жизнью, а не просто реагирую на обстоятельства.",
    "Я регулярно нахожу время на то, что важно лично мне.",
    "Я понимаю, ради чего работаю именно сейчас.",
    "Если убрать ожидания семьи, коллег и окружения, я всё равно выбрала бы нынешний путь.",
    "Мне не нужно заслуживать любовь, признание или право на отдых.",
    "Когда я устаю, я позволяю себе восстановиться без чувства вины.",
    "Я редко ловлю себя на мысли: «Я опять сделала так, как удобно другим».",
    "Я знаю, какие мои решения были приняты под давлением чужих ожиданий.",
    "Мне не приходится постоянно быть сильной и держать всё под контролем.",
    "Я могу честно сказать, чего хочу от своей жизни сейчас.",
    "Мои достижения радуют меня, а не служат способом доказать свою ценность.",
    "Я умею просить помощи, когда она нужна.",
    "Мне не страшно менять направление, если понимаю, что прежний путь больше не подходит.",
    "В моей жизни есть место спонтанным желаниям и решениям.",
    "Я чувствую связь со своими целями.",
    "Если сегодня остановиться и спросить себя: «Я живу свою жизнь?» Скорее всего я отвечу «Да»."
]

RESULTS = [
    (0, 20, "Чужой сценарий управляет жизнью сильнее, чем кажется",
     "Скорее всего, вы давно привыкли ориентироваться на ожидания других людей.\n\n"
     "Сначала это выглядело как ответственность, забота и зрелость.\n"
     "Потом появилось ощущение постоянной усталости.\n"
     "Чуть позже возникли вопросы:\n"
     "«Почему я всё делаю правильно и всё равно не чувствую радости?»\n\n"
     "Обычно именно на этом этапе женщина начинает искать себя заново."),
    (21, 40, "Вы находитесь между своими желаниями и чужими ожиданиями",
     "Часть решений вы принимаете осознанно.\n"
     "Часть - по привычке.\n\n"
     "Внешне всё может выглядеть благополучно: работа, семья, обязанности, планы.\n"
     "Но внутри периодически появляется ощущение, что жизнь идёт слишком быстро и в ней становится всё меньше места для вас самой."),
    (41, 60, "Вы постепенно возвращаете себе право выбирать",
     "Вы уже слышите свои желания и умеете опираться на них.\n"
     "При этом некоторые старые установки всё ещё влияют на решения.\n\n"
     "Обычно в этой зоне находятся женщины, которые начали пересматривать привычные роли и учатся ставить себя в список приоритетов."),
    (61, 80, "Вы живёте преимущественно по своему сценарию",
     "У вас есть контакт с собой, понимание своих целей и способность принимать решения без постоянной оглядки на окружающих.\n\n"
     "Это не значит, что давление общества исчезло.\n"
     "Просто вы всё чаще выбираете себя осознанно.")
]

WELCOME_TEXT = (
    "🌸 Дорогая подписчица! 🌸\n\n"
    "В честь нашего знакомства я подготовила для тебя особенный подарок — "
    "тест «Вы живёте своей жизнью или по чужому сценарию?» 💖\n\n"
    "Этот тест поможет тебе увидеть, насколько твои решения продиктованы твоими истинными желаниями, "
    "а где ты всё ещё следуешь чужим ожиданиям.\n\n"
    "Чтобы пройти тест, просто подпишись на мой канал и нажми кнопку «Я подписалась»! 🌹"
)

DIAGNOSTIC_TEXT = (
    "✨ Этот тест показывает общую картину.\n\n"
    "Но он не отвечает на главный вопрос:\n"
    "Где именно в вашей жизни сейчас теряются ваши желания?\n\n"
    "У кого-то это происходит в карьере.\n"
    "У кого-то в отношениях.\n"
    "У кого-то в привычке быть удобной для всех вокруг.\n\n"
    "💎 На бесплатной диагностике мы разберём вашу ситуацию индивидуально и найдём точки, "
    "где вы перестали слышать себя и свои настоящие цели.\n\n"
    "В конце встречи вы получите понятную картину того, что происходит сейчас и какой шаг поможет вернуть ощущение своей жизни.\n\n"
    "🔥 Нажимай на кнопку и пиши мне «ДИАГНОСТИКА», чтобы успеть занять последние окошки на бесплатную диагностику!"
)

# ================== ЛОГИРОВАНИЕ ==================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ================== ОБРАБОТЧИКИ ==================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not await is_subscribed(context.bot, user_id):
        keyboard = [
            [InlineKeyboardButton("📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_ID.replace('@', '')}")],
            [InlineKeyboardButton("✅ Я подписалась", callback_data="check_sub")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(WELCOME_TEXT, reply_markup=reply_markup)
    else:
        # Если уже подписана, можно сразу начать тест
        await update.message.reply_text(
            "🌸 Отлично! Ты уже подписана на канал. Давай пройдём тест! 💖\n\n"
            "Этот тест призван диагностировать степень твоей ориентации на желания, "
            "ожидания и сценарии других людей. Все результаты тестирования не являются диагнозом "
            "и носят информационный характер.\n\n"
            "Для верного и глубокого результата отвечай честно. 💕"
        )
        context.user_data["current_question"] = 0
        context.user_data["score"] = 0
        await send_question(update, context)

async def is_subscribed(bot, user_id):
    try:
        chat_member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        status = chat_member.status
        return status in ("member", "administrator", "creator")
    except Exception as e:
        logger.error(f"Ошибка проверки подписки: {e}")
        return False

async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    if await is_subscribed(context.bot, user_id):
        await query.edit_message_text(
            "🌹 Отлично! Спасибо за подписку! А теперь давай пройдём тест.\n\n"
            "Этот тест призван диагностировать степень твоей ориентации на желания, "
            "ожидания и сценарии других людей. Все результаты тестирования не являются диагнозом "
            "и носят информационный характер.\n\n"
            "Для верного и глубокого результата отвечай честно. 💕"
        )
        context.user_data["current_question"] = 0
        context.user_data["score"] = 0
        await send_question(update, context)
    else:
        keyboard = [
            [InlineKeyboardButton("📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_ID.replace('@', '')}")],
            [InlineKeyboardButton("✅ Я подписалась", callback_data="check_sub")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "💔 Ты ещё не подписана на канал. Подпишись, чтобы получить доступ к тесту! 🌸",
            reply_markup=reply_markup
        )

async def send_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data = context.user_data
    q_index = user_data.get("current_question", 0)
    if q_index >= len(QUESTIONS):
        await finish_quiz(update, context)
        return
    question_text = QUESTIONS[q_index]
    keyboard = [
        [InlineKeyboardButton(label, callback_data=f"ans_{i}")]
        for i, (label, _) in enumerate(ANSWER_OPTIONS)
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.callback_query:
        await update.callback_query.message.reply_text(
            f"Вопрос {q_index+1}/{len(QUESTIONS)}:\n\n{question_text}",
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_text(
            f"Вопрос {q_index+1}/{len(QUESTIONS)}:\n\n{question_text}",
            reply_markup=reply_markup
        )

async def answer_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "check_sub":
        await check_subscription(update, context)
        return
    if query.data.startswith("ans_"):
        user_data = context.user_data
        if "current_question" not in user_data:
            await query.edit_message_text("📌 Похоже, тест не начат. Нажми /start, чтобы начать заново.")
            return
        try:
            answer_index = int(query.data.split("_")[1])
            selected_label, points = ANSWER_OPTIONS[answer_index]
            user_data["score"] = user_data.get("score", 0) + points
            user_data["current_question"] += 1
            # Показываем фидбек
            await query.edit_message_text(f"✅ Вы выбрали: {selected_label} (+{points} баллов)")
            # Отправляем следующий вопрос или завершаем
            await send_question(update, context)
            # Удаляем фидбек через 1 секунду
            await asyncio.sleep(1)
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=query.message.message_id
                )
            except Exception as e:
                logger.warning(f"Не удалось удалить сообщение с фидбеком: {e}")
        except Exception as e:
            logger.exception("Ошибка в answer_handler")
            await query.edit_message_text("❌ Произошла ошибка. Попробуй начать заново с /start.")

async def finish_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data = context.user_data
    total_score = user_data.get("score", 0)
    result_title = None
    result_description = None
    for min_s, max_s, title, desc in RESULTS:
        if min_s <= total_score <= max_s:
            result_title = title
            result_description = desc
            break
    if result_title is None:
        result_title = "Результат не определён"
        result_description = "Пожалуйста, пройдите тест ещё раз."

    result_message = (
        f"🏁 Тест завершён!\n\n"
        f"Ваш общий балл: {total_score}\n"
        f"📌 {result_title}\n\n"
        f"{result_description}"
    )
    keyboard = [[InlineKeyboardButton("💎 Записаться на диагностику", url=DIAGNOSTIC_LINK)]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.callback_query:
        await update.callback_query.message.reply_text(result_message)
        await update.callback_query.message.reply_text(DIAGNOSTIC_TEXT, reply_markup=reply_markup)
    else:
        await update.message.reply_text(result_message)
        await update.message.reply_text(DIAGNOSTIC_TEXT, reply_markup=reply_markup)
    # Очищаем данные пользователя
    context.user_data.clear()

# ================== MAIN ==================
def main():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(answer_handler))
    logger.info("Бот запущен и ожидает сообщения...")
    application.run_polling()

if __name__ == "__main__":
    main()