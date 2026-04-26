from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, CallbackContext, MessageHandler, Filters

TOKEN = "8729698040:AAEKi0HteOzdKZ9CyJWNd-rt__Fkla1OWUA"
ADMIN_ID = 933780586

users = {}
orders = {}

def start(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id

    if user_id not in users:
        users[user_id] = {"balance": 0, "services": []}

    keyboard = [
        [InlineKeyboardButton("🛒 خرید سرویس", callback_data='buy')],
        [InlineKeyboardButton("📦 سرویس‌های من", callback_data='my')],
        [InlineKeyboardButton("💰 افزایش موجودی", callback_data='charge')],
        [InlineKeyboardButton("👤 حساب کاربری", callback_data='account')],
        [InlineKeyboardButton("📘 آموزش اتصال", callback_data='guide')],
        [InlineKeyboardButton("🧑‍💻 پشتیبانی", callback_data='support')],
    ]

    update.message.reply_text(
        "به MaskTunnel خوش آمدید",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


def buttons(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()

    user_id = query.from_user.id

    if user_id not in users:
        users[user_id] = {"balance": 0, "services": []}

    if query.data == "buy":
        text = "سرویس‌ها"

        keyboard = [
            [InlineKeyboardButton("1 گیگ - 500K", callback_data='p1')],
            [InlineKeyboardButton("2 گیگ - 800K", callback_data='p2')],
            [InlineKeyboardButton("5 گیگ - 1.8M", callback_data='p5')],
        ]

        query.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

    elif query.data in ["p1", "p2", "p5"]:
        prices = {"p1": 500000, "p2": 800000, "p5": 1800000}
        price = prices[query.data]

        if users[user_id]["balance"] < price:
            query.message.reply_text("موجودی کافی نیست")
            return

        users[user_id]["balance"] -= price
        orders[user_id] = "waiting"

        context.bot.send_message(
            ADMIN_ID,
            f"سفارش جدید\nUser: {user_id}\nPrice: {price}\nلینک را ارسال کنید"
        )

        query.message.reply_text("سفارش ثبت شد")

    elif query.data == "my":
        services = users[user_id]["services"]

        if not services:
            query.message.reply_text("سرویسی ندارید")
            return

        msg = "سرویس‌ها:\n"
        for s in services:
            msg += s + "\n"

        query.message.reply_text(msg)

    elif query.data == "charge":
        query.message.reply_text("کارت به کارت کنید و رسید ارسال کنید")

    elif query.data == "account":
        bal = users[user_id]["balance"]
        query.message.reply_text(f"ID: {user_id}\nموجودی: {bal}")

    elif query.data == "guide":
        query.message.reply_text("V2RayNG / Shadowrocket")

    elif query.data == "support":
        query.message.reply_text("@YourSupportID")


def handle(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id

    if user_id == ADMIN_ID:
        link = update.message.text

        for uid, status in orders.items():
            if status == "waiting":
                users[uid]["services"].append(link)
                context.bot.send_message(uid, f"فعال شد:\n{link}")
                orders[uid] = "done"


updater = Updater(TOKEN, use_context=True)
dp = updater.dispatcher

dp.add_handler(CommandHandler("start", start))
dp.add_handler(CallbackQueryHandler(buttons))
dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle))

updater.start_polling()
updater.idle()
