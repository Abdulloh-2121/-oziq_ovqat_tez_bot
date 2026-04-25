# FreshMart Telegram Bot

Oziq-ovqat do'koni uchun Telegram bot — Python + python-telegram-bot

---

## 1-QADAM: Bot yaratish (@BotFather)

1. Telegramda @BotFather ga yozing
2. /newbot buyrug'ini yuboring
3. Botga nom bering: `FreshMart`
4. Username bering: `FreshMartUzBot` (yoki boshqa)
5. **BOT TOKEN** ni saqlang (ko'rinishi: `7123456789:AAF...`)

---

## 2-QADAM: Admin Chat ID olish

1. @userinfobot ga /start yuboring
2. U sizning **Chat ID** ingizni ko'rsatadi (masalan: `123456789`)
3. Shu raqamni saqlang

---

## 3-QADAM: Render.com ga deploy qilish

1. https://render.com ga kiring (bepul hisob oching)
2. **New → Background Worker** tanlang
3. GitHub repo ga ulang (yoki fayllarni yuklang)
4. Quyidagi sozlamalarni kiriting:

   | Sozlama | Qiymat |
   |---------|--------|
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `python bot.py` |

5. **Environment Variables** bo'limida:
   - `BOT_TOKEN` = BotFather dan olgan token
   - `ADMIN_CHAT_ID` = sizning Chat ID ingiz

6. **Deploy** tugmasini bosing ✅

---

## Mahalliy ishga tushirish (test uchun)

```bash
# 1. Kutubxonalarni o'rnatish
pip install -r requirements.txt

# 2. Token va Chat ID ni o'rnatish
export BOT_TOKEN="7123456789:AAF..."
export ADMIN_CHAT_ID="123456789"

# 3. Botni ishga tushirish
python bot.py
```

---

## Bot buyruqlari

| Buyruq | Funksiya |
|--------|----------|
| /start | Botni boshlash |
| /cancel | Buyurtmani bekor qilish |

---

## Bot xususiyatlari

- 45 ta mahsulot, 9 kategoriya
- Savatcha tizimi
- Buyurtma formasi (ism, telefon, manzil, to'lov)
- Admin ga avtomatik Telegram xabar
- Naqd va online to'lov

---

## Yangi mahsulot qo'shish

`bot.py` faylida `PRODUCTS` ro'yxatiga qo'shing:

```python
{"id": 46, "name": "Yangi mahsulot", "cat": "Meva", "price": 10000, "unit": "1 kg", "e": "🍊"},
```

Kategoriyalar: `Meva`, `Sut`, `Non`, `Go'sht`, `Ichimlik`, `Yog'`, `Guruch`, `Shirin`, `Tuxum`
