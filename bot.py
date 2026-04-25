import os
import json
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN")
ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "YOUR_ADMIN_CHAT_ID")

# Conversation states
CHOOSING_CAT, CHOOSING_PRODUCT, CART_ACTION, GET_NAME, GET_PHONE, GET_ADDRESS, GET_PAYMENT = range(7)

PRODUCTS = [
    {"id": 1, "name": "Olma", "cat": "Meva", "price": 8000, "unit": "1 kg", "e": "🍎"},
    {"id": 2, "name": "Banan", "cat": "Meva", "price": 12000, "unit": "1 kg", "e": "🍌"},
    {"id": 3, "name": "Pomidor", "cat": "Meva", "price": 6000, "unit": "1 kg", "e": "🍅"},
    {"id": 4, "name": "Bodring", "cat": "Meva", "price": 5000, "unit": "1 kg", "e": "🥒"},
    {"id": 5, "name": "Limon", "cat": "Meva", "price": 15000, "unit": "1 kg", "e": "🍋"},
    {"id": 6, "name": "Uzum", "cat": "Meva", "price": 18000, "unit": "1 kg", "e": "🍇"},
    {"id": 7, "name": "Anor", "cat": "Meva", "price": 20000, "unit": "1 kg", "e": "🍎"},
    {"id": 8, "name": "Tarvuz", "cat": "Meva", "price": 5000, "unit": "1 kg", "e": "🍉"},
    {"id": 9, "name": "Qovun", "cat": "Meva", "price": 8000, "unit": "1 kg", "e": "🍈"},
    {"id": 10, "name": "Kartoshka", "cat": "Meva", "price": 5000, "unit": "1 kg", "e": "🥔"},
    {"id": 11, "name": "Sabzi", "cat": "Meva", "price": 4000, "unit": "1 kg", "e": "🥕"},
    {"id": 12, "name": "Piyoz", "cat": "Meva", "price": 3000, "unit": "1 kg", "e": "🧅"},
    {"id": 13, "name": "Sut", "cat": "Sut", "price": 14000, "unit": "1 L", "e": "🥛"},
    {"id": 14, "name": "Tvorog", "cat": "Sut", "price": 22000, "unit": "500 g", "e": "🧀"},
    {"id": 15, "name": "Qatiq", "cat": "Sut", "price": 9000, "unit": "500 g", "e": "🫙"},
    {"id": 16, "name": "Sariyog'", "cat": "Sut", "price": 32000, "unit": "200 g", "e": "🧈"},
    {"id": 17, "name": "Kefir", "cat": "Sut", "price": 11000, "unit": "1 L", "e": "🍶"},
    {"id": 18, "name": "Qaymoq", "cat": "Sut", "price": 18000, "unit": "300 g", "e": "🥣"},
    {"id": 19, "name": "Oq non", "cat": "Non", "price": 4000, "unit": "1 dona", "e": "🍞"},
    {"id": 20, "name": "Lavash", "cat": "Non", "price": 3500, "unit": "1 dona", "e": "🫓"},
    {"id": 21, "name": "Cookie", "cat": "Non", "price": 18000, "unit": "300 g", "e": "🍪"},
    {"id": 22, "name": "Tort", "cat": "Non", "price": 85000, "unit": "1 kg", "e": "🎂"},
    {"id": 23, "name": "Mol go'shti", "cat": "Go'sht", "price": 75000, "unit": "1 kg", "e": "🥩"},
    {"id": 24, "name": "Tovuq", "cat": "Go'sht", "price": 45000, "unit": "1 kg", "e": "🍗"},
    {"id": 25, "name": "Kolbasa", "cat": "Go'sht", "price": 55000, "unit": "500 g", "e": "🌭"},
    {"id": 26, "name": "Baliq", "cat": "Go'sht", "price": 65000, "unit": "1 kg", "e": "🐟"},
    {"id": 27, "name": "Coca-Cola", "cat": "Ichimlik", "price": 8000, "unit": "1 L", "e": "🥤"},
    {"id": 28, "name": "Mineral suv", "cat": "Ichimlik", "price": 4000, "unit": "1.5 L", "e": "💧"},
    {"id": 29, "name": "Sharbat", "cat": "Ichimlik", "price": 12000, "unit": "1 L", "e": "🧃"},
    {"id": 30, "name": "Choy", "cat": "Ichimlik", "price": 25000, "unit": "100 g", "e": "🍵"},
    {"id": 31, "name": "Kofe", "cat": "Ichimlik", "price": 45000, "unit": "100 g", "e": "☕"},
    {"id": 32, "name": "Zaytun yog'i", "cat": "Yog'", "price": 55000, "unit": "500 ml", "e": "🫒"},
    {"id": 33, "name": "Tuz", "cat": "Yog'", "price": 3000, "unit": "1 kg", "e": "🧂"},
    {"id": 34, "name": "Qora qalampir", "cat": "Yog'", "price": 15000, "unit": "100 g", "e": "🌶️"},
    {"id": 35, "name": "Zira", "cat": "Yog'", "price": 12000, "unit": "100 g", "e": "🌿"},
    {"id": 36, "name": "Guruch", "cat": "Guruch", "price": 18000, "unit": "1 kg", "e": "🍚"},
    {"id": 37, "name": "Makaron", "cat": "Guruch", "price": 8000, "unit": "500 g", "e": "🍝"},
    {"id": 38, "name": "Bug'doy uni", "cat": "Guruch", "price": 12000, "unit": "1 kg", "e": "🌾"},
    {"id": 39, "name": "Shokolad", "cat": "Shirin", "price": 22000, "unit": "100 g", "e": "🍫"},
    {"id": 40, "name": "Asal", "cat": "Shirin", "price": 60000, "unit": "500 g", "e": "🍯"},
    {"id": 41, "name": "Murabbo", "cat": "Shirin", "price": 25000, "unit": "400 g", "e": "🫙"},
    {"id": 42, "name": "Konfet", "cat": "Shirin", "price": 35000, "unit": "500 g", "e": "🍬"},
    {"id": 43, "name": "Tuxum (10 ta)", "cat": "Tuxum", "price": 28000, "unit": "10 dona", "e": "🥚"},
    {"id": 44, "name": "Loviya", "cat": "Tuxum", "price": 14000, "unit": "1 kg", "e": "🫘"},
    {"id": 45, "name": "Tomat pasta", "cat": "Tuxum", "price": 9000, "unit": "250 g", "e": "🍅"},
]

CATEGORIES = ["Meva", "Sut", "Non", "Go'sht", "Ichimlik", "Yog'", "Guruch", "Shirin", "Tuxum"]

orders_db = []
order_counter = [1]

def get_user_cart(context):
    if "cart" not in context.user_data:
        context.user_data["cart"] = {}
    return context.user_data["cart"]

def fmt(n):
    return f"{n:,} so'm".replace(",", " ")

def cart_total(cart):
    total = 0
    for pid, qty in cart.items():
        p = next((x for x in PRODUCTS if x["id"] == int(pid)), None)
        if p:
            total += p["price"] * qty
    return total

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    keyboard = [
        [InlineKeyboardButton("🛒 Xarid qilish", callback_data="shop")],
        [InlineKeyboardButton("🧺 Savatcham", callback_data="view_cart")],
        [InlineKeyboardButton("ℹ️ Haqida", callback_data="about")],
    ]
    await update.message.reply_text(
        "🌿 *FreshMart* ga xush kelibsiz!\n\n"
        "Toza va sifatli oziq-ovqat mahsulotlarini uyingizga yetkazib beramiz.\n"
        "⏱ Yetkazib berish: 30–60 daqiqa\n"
        "📍 Toshkent bo'ylab",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Kategoriya tanlash
async def show_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = []
    for i in range(0, len(CATEGORIES), 2):
        row = [InlineKeyboardButton(f"🏷 {CATEGORIES[i]}", callback_data=f"cat_{CATEGORIES[i]}")]
        if i + 1 < len(CATEGORIES):
            row.append(InlineKeyboardButton(f"🏷 {CATEGORIES[i+1]}", callback_data=f"cat_{CATEGORIES[i+1]}"))
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🧺 Savatcham", callback_data="view_cart")])
    await query.edit_message_text(
        "📦 Kategoriya tanlang:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Mahsulotlar ro'yxati
async def show_products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    cat = query.data.replace("cat_", "")
    context.user_data["current_cat"] = cat
    prods = [p for p in PRODUCTS if p["cat"] == cat]
    cart = get_user_cart(context)
    keyboard = []
    for p in prods:
        qty = cart.get(str(p["id"]), 0)
        label = f"{p['e']} {p['name']} — {fmt(p['price'])}"
        if qty > 0:
            label += f" [{qty} ta]"
        keyboard.append([InlineKeyboardButton(label, callback_data=f"prod_{p['id']}")])
    keyboard.append([InlineKeyboardButton("⬅️ Kategoriyalar", callback_data="shop"),
                     InlineKeyboardButton("🧺 Savatcha", callback_data="view_cart")])
    await query.edit_message_text(
        f"🏷 *{cat}* mahsulotlari:\n\nMahsulotni bosing va miqdorini belgilang 👇",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Mahsulot detail
async def show_product_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    pid = int(query.data.replace("prod_", ""))
    p = next((x for x in PRODUCTS if x["id"] == pid), None)
    if not p:
        return
    context.user_data["viewing_product"] = pid
    cart = get_user_cart(context)
    qty = cart.get(str(pid), 0)
    keyboard = [
        [
            InlineKeyboardButton("➖", callback_data=f"dec_{pid}"),
            InlineKeyboardButton(f"  {qty} ta  ", callback_data="noop"),
            InlineKeyboardButton("➕", callback_data=f"inc_{pid}"),
        ],
        [InlineKeyboardButton("✅ Savatga qo'shish", callback_data=f"add_{pid}")],
        [InlineKeyboardButton("⬅️ Orqaga", callback_data=f"cat_{p['cat']}"),
         InlineKeyboardButton("🧺 Savatcha", callback_data="view_cart")],
    ]
    await query.edit_message_text(
        f"{p['e']} *{p['name']}*\n\n"
        f"💰 Narx: {fmt(p['price'])} / {p['unit']}\n"
        f"🏷 Kategoriya: {p['cat']}\n\n"
        f"Savatchada: *{qty} ta*",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Miqdor o'zgartirish
async def change_qty(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    action, pid_str = query.data.split("_", 1)
    pid = int(pid_str)
    cart = get_user_cart(context)
    key = str(pid)
    if action == "inc":
        cart[key] = cart.get(key, 0) + 1
    elif action == "dec":
        if cart.get(key, 0) > 0:
            cart[key] -= 1
            if cart[key] == 0:
                del cart[key]
    elif action == "add":
        if cart.get(key, 0) == 0:
            cart[key] = 1
    p = next((x for x in PRODUCTS if x["id"] == pid), None)
    qty = cart.get(key, 0)
    keyboard = [
        [
            InlineKeyboardButton("➖", callback_data=f"dec_{pid}"),
            InlineKeyboardButton(f"  {qty} ta  ", callback_data="noop"),
            InlineKeyboardButton("➕", callback_data=f"inc_{pid}"),
        ],
        [InlineKeyboardButton("✅ Savatga qo'shish", callback_data=f"add_{pid}")],
        [InlineKeyboardButton("⬅️ Orqaga", callback_data=f"cat_{p['cat']}"),
         InlineKeyboardButton("🧺 Savatcha", callback_data="view_cart")],
    ]
    await query.edit_message_text(
        f"{p['e']} *{p['name']}*\n\n"
        f"💰 Narx: {fmt(p['price'])} / {p['unit']}\n"
        f"🏷 Kategoriya: {p['cat']}\n\n"
        f"Savatchada: *{qty} ta*",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Savatchani ko'rish
async def view_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    cart = get_user_cart(context)
    items = [(k, v) for k, v in cart.items() if v > 0]
    if not items:
        keyboard = [[InlineKeyboardButton("🛒 Xarid qilish", callback_data="shop")]]
        await query.edit_message_text(
            "🧺 Savatchingiz bo'sh.\n\nMahsulot qo'shish uchun xarid qiling!",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return
    text = "🧺 *Savatchingiz:*\n\n"
    for pid, qty in items:
        p = next((x for x in PRODUCTS if x["id"] == int(pid)), None)
        if p:
            sub = p["price"] * qty
            text += f"{p['e']} {p['name']} × {qty} = {fmt(sub)}\n"
    total = cart_total(cart)
    text += f"\n💰 *Jami: {fmt(total)}*"
    keyboard = [
        [InlineKeyboardButton("✅ Buyurtma berish", callback_data="checkout")],
        [InlineKeyboardButton("🗑 Tozalash", callback_data="clear_cart"),
         InlineKeyboardButton("🛒 Davom etish", callback_data="shop")],
    ]
    await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

# Savatchani tozalash
async def clear_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["cart"] = {}
    keyboard = [[InlineKeyboardButton("🛒 Xarid qilish", callback_data="shop")]]
    await query.edit_message_text("🗑 Savatcha tozalandi.", reply_markup=InlineKeyboardMarkup(keyboard))

# Checkout boshlash
async def checkout_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "📝 *Buyurtma rasmiylashtiramiz*\n\n"
        "Ismingizni kiriting (ism va familiya):",
        parse_mode="Markdown"
    )
    return GET_NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["order_name"] = update.message.text.strip()
    await update.message.reply_text("📞 Telefon raqamingizni kiriting:\nMasalan: +998901234567")
    return GET_PHONE

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["order_phone"] = update.message.text.strip()
    await update.message.reply_text("📍 Yetkazib berish manzilini kiriting:\nMasalan: Yunusobod 5-mavze, 12-uy, 45-xonadon")
    return GET_ADDRESS

async def get_address(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["order_address"] = update.message.text.strip()
    keyboard = [
        [InlineKeyboardButton("💵 Naqd pul", callback_data="pay_naqd")],
        [InlineKeyboardButton("💳 Online to'lov", callback_data="pay_online")],
    ]
    await update.message.reply_text(
        "💳 To'lov usulini tanlang:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return GET_PAYMENT

async def get_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    pay = "Naqd pul" if query.data == "pay_naqd" else "Online to'lov"
    context.user_data["order_pay"] = pay

    cart = get_user_cart(context)
    total = cart_total(cart)
    name = context.user_data.get("order_name")
    phone = context.user_data.get("order_phone")
    address = context.user_data.get("order_address")

    order_id = f"{order_counter[0]:03d}"
    order_counter[0] += 1

    order = {
        "id": order_id,
        "name": name,
        "phone": phone,
        "address": address,
        "pay": pay,
        "total": total,
        "cart": dict(cart),
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "status": "Yangi"
    }
    orders_db.append(order)

    # Mijozga tasdiq
    items_text = ""
    for pid, qty in cart.items():
        p = next((x for x in PRODUCTS if x["id"] == int(pid)), None)
        if p:
            items_text += f"  {p['e']} {p['name']} × {qty}\n"

    await query.edit_message_text(
        f"✅ *Buyurtmangiz qabul qilindi!*\n\n"
        f"📋 Buyurtma #{order_id}\n"
        f"👤 {name}\n"
        f"📞 {phone}\n"
        f"📍 {address}\n"
        f"💳 {pay}\n\n"
        f"🛒 Mahsulotlar:\n{items_text}\n"
        f"💰 Jami: *{fmt(total)}*\n\n"
        f"⏱ Yetkazib berish: 30–60 daqiqa\n"
        f"📱 Operator tez orada bog'lanadi!",
        parse_mode="Markdown"
    )

    # Adminga xabar
    admin_text = (
        f"🛒 *Yangi buyurtma #{order_id}*\n\n"
        f"👤 Mijoz: {name}\n"
        f"📞 Tel: {phone}\n"
        f"📍 Manzil: {address}\n"
        f"💳 To'lov: {pay}\n"
        f"🕐 Vaqt: {order['time']}\n\n"
        f"🛍 Mahsulotlar:\n{items_text}\n"
        f"💰 Jami: *{fmt(total)}*"
    )
    try:
        await context.bot.send_message(
            chat_id=ADMIN_CHAT_ID,
            text=admin_text,
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Admin xabar yuborishda xato: {e}")

    context.user_data["cart"] = {}
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi. /start bilan qayta boshlang.")
    return ConversationHandler.END

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [[InlineKeyboardButton("🛒 Xarid qilish", callback_data="shop")]]
    await query.edit_message_text(
        "🌿 *FreshMart haqida*\n\n"
        "Biz Toshkent bo'ylab toza va sifatli oziq-ovqat mahsulotlarini yetkazib beramiz.\n\n"
        "🕐 Ish vaqti: 08:00 – 22:00\n"
        "📞 Aloqa: +998 71 123 45 67\n"
        "📍 Toshkent, Yunusobod\n"
        "⏱ Yetkazib berish: 30–60 daqiqa\n"
        "🚚 Yetkazib berish: 5 000 so'm",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def noop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(checkout_start, pattern="^checkout$")],
        states={
            GET_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            GET_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
            GET_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_address)],
            GET_PAYMENT: [CallbackQueryHandler(get_payment, pattern="^pay_")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)
    app.add_handler(CallbackQueryHandler(show_categories, pattern="^shop$"))
    app.add_handler(CallbackQueryHandler(show_products, pattern="^cat_"))
    app.add_handler(CallbackQueryHandler(show_product_detail, pattern="^prod_"))
    app.add_handler(CallbackQueryHandler(change_qty, pattern="^(inc|dec|add)_"))
    app.add_handler(CallbackQueryHandler(view_cart, pattern="^view_cart$"))
    app.add_handler(CallbackQueryHandler(clear_cart, pattern="^clear_cart$"))
    app.add_handler(CallbackQueryHandler(about, pattern="^about$"))
    app.add_handler(CallbackQueryHandler(noop, pattern="^noop$"))

    print("✅ FreshMart bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
