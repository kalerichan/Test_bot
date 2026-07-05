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
    ("Никогда", 0),
    ("Редко", 1),
    ("Иногда", 2),
    ("Часто", 3),
    ("Почти всегда", 4)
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

# ================== ТЕКСТЫ ==================

WELCOME_NOT_SUBSCRIBED = (
    "🌸 Привет, дорогая!\n\n"
    "Меня зовут Лера, я твой личный навигатор и автор канала о том, как перестать жить для других и начать выбирать себя 💖\n\n"
    "Я подготовила для тебя тест «Вы живёте своей жизнью или по чужому сценарию?». Он поможет тебе заметить, где твои решения продиктованы твоими истинными желаниями, а где ты всё ещё следуешь чужим ожиданиям.\n\n"
    "Чтобы пройти тест, подпишись на мой канал — там я делюсь инсайтами и анонсами. Это бесплатно и займёт 5 секунд 🌹\n\n"
    "А ещё всех, кто дойдёт до конца теста, ждёт небольшой подарок 🎁 — ты узнаешь о нём сразу после завершения.\n\n"
    "👇 Нажми «Подписаться», а затем «Я подписалась», чтобы начать!"
)

WELCOME_ALREADY_SUBSCRIBED = (
    "🌸 Привет, дорогая!\n\n"
    "Я так рада, что ты уже подписана на мой канал! Спасибо тебе за это 💖\n\n"
    "Сейчас я предлагаю тебе пройти мой тест «Вы живёте своей жизнью или по чужому сценарию?». Он состоит из 20 вопросов, помогает увидеть, насколько ты следуешь своим желаниям, а где — чужим ожиданиям.\n\n"
    "Отвечай честно — здесь нет правильных или неправильных ответов. Только твоя правда.\n\n"
    "А всех, кто пройдёт тест до конца, ждёт приятный подарок 🎁 — ты узнаешь о нём после завершения.\n\n"
    "Готова? Нажимай кнопку и начинай! 👑"
)

AFTER_SUBSCRIBE = (
    "🌺 Я так рада видеть тебя в числе подписчиц! 💖\n\n"
    "Добро пожаловать в мой канал — чувствуй себя здесь как дома. Здесь мы говорим о том, как возвращать себя в свою жизнь, как перестать быть удобной для всех и начать выбирать себя.\n\n"
    "А теперь давай пройдём тест! Он покажет, где ты уже идёшь своим путём, а где всё ещё следуешь чужим сценариям.\n\n"
    "Нажми кнопку ниже, чтобы начать 👇"
)

DIAGNOSTIC_TEXT = (
    "✨ Этот тест показывает общую картину.\n\n"
    "Но он не отвечает на главный вопрос:\n"
    "Где именно в вашей жизни сейчас теряются ваши желания?\n\n"
    "У кого-то это происходит в карьере.\n"
    "У кого-то в отношениях.\n"
    "У кого-то в привычке быть удобной для всех вокруг.\n\n"
    "💎 На диагностике я вместе с вами разбираю ситуацию индивидуально и мы находим точки, "
    "где вы перестали слышать себя и свои настоящие цели.\n\n"
    "В конце встречи вы получаете понятную картину того, что происходит сейчас и какой шаг поможет вернуть ощущение своей жизни.\n\n"
    "🎁 И, как и обещано, небольшой подарок - для тех, кто прошел этот тест и написал мне «ДИАГНОСТИКА» получает ее абсолютно бесплатно 💖"
)

# ================== ЛОГИРОВАНИЕ ==================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ================== ПРОВЕРКА ПОДПИСКИ ==================
async def is_subscribed(bot, user_id):
    try:
        chat_member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        status = chat_member.status
        return status in ("member", "administrator", "creator")
    except Exception as e:
        logger.error(f"Ошибка проверки подписки: {e}")
        return False

# ================== ОБРАБОТЧИКИ ==================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not await is_subscribed(context.bot, user_id):
        keyboard = [
            [InlineKeyboardButton("📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_ID.replace('@', '')}")],
            [InlineKeyboardButton("✅ Я подписалась", callback_data="check_sub")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(WELCOME_NOT_SUBSCRIBED, reply_markup=reply_markup)
    else:
        keyboard = [[InlineKeyboardButton("👑 Пройти тест", callback_data="start_test")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(WELCOME_ALREADY_SUBSCRIBED, reply_markup=reply_markup)

async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    if await is_subscribed(context.bot, user_id):
        keyboard = [[InlineKeyboardButton("👑 Пройти тест", callback_data="start_test")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(AFTER_SUBSCRIBE, reply_markup=reply_markup)
    else:
        keyboard = [
            [InlineKeyboardButton("📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_ID.replace('@', '')}")],
            [InlineKeyboardButton("✅ Я подписалась", callback_data="check_sub")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "💔 Ты ещё не подписалась на канал. Подпишись, чтобы получить доступ к тесту! 🌸",
            reply_markup=reply_markup
        )

async def start_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["current_question"] = 0
    context.user_data["score"] = 0
    await send_question(update, context)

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
    data = query.data

    if data == "check_sub":
        await check_subscription(update, context)
        return
    if data == "start_test":
        await start_test(update, context)
        return
    if data.startswith("ans_"):
        user_data = context.user_data
        if "current_question" not in user_data:
            await query.edit_message_text("📌 Похоже, тест не начат. Нажми /start, чтобы начать заново.")
            return
        try:
            answer_index = int(data.split("_")[1])
            selected_label, points = ANSWER_OPTIONS[answer_index]
            user_data["score"] = user_data.get("score", 0) + points
            user_data["current_question"] += 1
            # Показываем фидбек
            await query.edit_message_text(f"✅ Вы выбрали: {selected_label} (+{points} баллов)")
            # Отправляем следующий вопрос
            await send_question(update, context)
            # Ждём 1 секунду и удаляем фидбек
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
        result_description = "Пожалуйста, пройди тест ещё раз."

    result_message = (
        f"🏁 Тест завершён!\n\n"
        f"Твой общий балл: {total_score}\n"
        f"📌 {result_title}\n\n"
        f"{result_description}"
    )
    keyboard = [[InlineKeyboardButton("💎 Записаться на диагностику", url=DIAGNOSTIC_LINK)]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await update.callback_query.message.reply_text(result_message)
        # Пауза 5 секунд перед диагностикой
        await asyncio.sleep(5)
        await update.callback_query.message.reply_text(DIAGNOSTIC_TEXT, reply_markup=reply_markup)
    else:
        await update.message.reply_text(result_message)
        await asyncio.sleep(5)
        await update.message.reply_text(DIAGNOSTIC_TEXT, reply_markup=reply_markup)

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
