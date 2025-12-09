import os
import pandas as pd
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, CallbackQueryHandler, filters

EXCEL_FILE = "products.xlsx"   # فایل اکسل شما

# ---------------------- /start ----------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📦 استعلام قیمت", callback_data="ask_price")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "سلام 👋\nبرای دریافت قیمت، لطفاً روی دکمه زیر بزنید:",
        reply_markup=reply_markup
    )

# ---------------------- دکمه‌ها ----------------------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "ask_price":
        await query.message.reply_text("لطفاً *کد/نام محصول* را وارد کنید:", parse_mode="Markdown")
        return

    if query.data == "buy":
        text = (
            "✨ *تکمیل مراحل خرید*\n\n"
            "1️⃣ مبلغ کالا را به شماره کارت زیر واریز کنید:\n"
            "💳 **6037-9975-7691-4031 (بانک ملی - ماندانا اسمخانی)**\n\n"
            "2️⃣ رسید واریز را به یکی از روش‌های زیر ارسال کنید:\n"
            "🔸 تلگرام: https://t.me/+989353529100\n"
            "🔸 واتس‌اپ: https://wa.me/+989353529100\n"
            "🔸 دایرکت اینستاگرام\n\n"
            "3️⃣ همراه رسید این موارد را ارسال کنید:\n"
            "🔹 کد/نام کالا\n"
            "🔹 نام کامل، شماره تماس\n"
            "🔹 آدرس دقیق پستی + کد پستی\n\n"
            "پس از ثبت سفارش، محصول از تورنتو مستقیم ارسال می‌شود 🚚✨"
        )
        await query.message.reply_text(text, parse_mode="Markdown")
        return

    if query.data == "again":
        await query.message.reply_text("لطفاً کد/نام محصول جدید را وارد کنید:")
        return

# ---------------------- جستجوی قیمت ----------------------
async def get_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text.strip()

    # خواندن فایل اکسل
    df = pd.read_excel(EXCEL_FILE)

    # جستجو در ستون name بدون حساسیت به حروف بزرگ/کوچک
    product = df.loc[df["name"].astype(str).str.upper() == user_input.upper()]

    if product.empty:
        await update.message.reply_text("❌ محصول یافت نشد. لطفاً دوباره تلاش کنید.")
        return

    name = product.iloc[0]["name"]
    description = product.iloc[0]["description"]
    price = product.iloc[0]["price"]
    img = product.iloc[0]["img"]

    # دکمه‌ها
    keyboard = [
        [
            InlineKeyboardButton("🛒 خرید", callback_data="buy"),
            InlineKeyboardButton("🔄 استعلام کالای دیگر", callback_data="again")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # ارسال اطلاعات محصول
    await update.message.reply_photo(
        photo=open(img, "rb"),
        caption=f"📦 *{name}*\n📝 {description}\n💰 قیمت: *{price} تومان*",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

# ---------------------- MAIN ----------------------
def main():
    TOKEN = os.getenv("TOKEN")  # دریافت توکن از محیط Render

    if not TOKEN:
        print("❌ ERROR: TOKEN environment variable not set!")
        return

    print("🚀 Bot is running...")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_price))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.run_polling()

if __name__ == "__main__":
    main()