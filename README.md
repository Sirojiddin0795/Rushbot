# Matematika Test Bot - Telegram Bot (Rasch Model)

Bu bot matematika testlarini Rasch modeli asosida baholash uchun mo'ljallangan.

## Xususiyatlari

✅ **Admin funksiyalari:**
- To'g'ri javoblarni kiritish (45 ta savol)
- 500 tagacha foydalanuvchi ID raqamlarini kiritish
- Testni qayta boshlash
- Natijalarni ko'rish (Rasch modeli asosida)

✅ **Test tuzilishi:**
- 1-32 savollar: A, B, C, D javoblar
- 33-35 savollar: A, B, C, D, E, F javoblar
- 36-45 savollar: Yopiq test (a va b javoblar, sonli)

✅ **Rasch Model Baholash:**
- Qiyinroq savollarga (kam yechilgan) ko'proq ball
- Oson savollarga (ko'p yechilgan) kamroq ball
- Balllar 0-75+ oralig'ida

✅ **Sertifikat darajalari:**
- 46-49: **C**
- 50-54: **C+**
- 55-59: **B**
- 60-64: **B+**
- 65-69.9: **A**
- 70-75+: **A+**
- 46 dan past: Sertifikat berilmaydi

## O'rnatish

### 1. Python o'rnatish
Python 3.8 yoki yuqori versiya kerak.

### 2. Kerakli kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 3. Bot tokenini olish
1. Telegram'da [@BotFather](https://t.me/botfather) ga o'ting
2. `/newbot` komandasini yuboring
3. Bot nomi va username kiriting
4. Token oling (masalan: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 4. Bot.py faylini sozlash
`bot.py` faylini oching va quyidagilarni o'zgartiring:

```python
# Bot token (o'zingizni tokeningizni kiriting)
BOT_TOKEN = "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz"

# Admin ID (o'zingizni ID ingizni kiriting)
ADMIN_ID = 123456789
```

**Admin ID ni qanday bilish:**
1. [@userinfobot](https://t.me/userinfobot) ga o'ting
2. Botga `/start` yuboring
3. Sizning ID raqamingizni ko'rsatadi

## Botni ishga tushirish

```bash
python bot.py
```

Konsolda "Bot ishga tushdi..." xabari chiqishi kerak.

## Admin bo'lib foydalanish

### 1. To'g'ri javoblarni kiritish
1. Botga `/start` yuboring
2. "📝 To'g'ri javoblarni kiritish" tugmasini bosing
3. 55 ta javobni vergul bilan ajratib kiriting:

**Format:**
```
1-32 savollar: A,B,C,D (32 ta)
33-35 savollar: A,B,C,D,E,F (3 ta)
36-45 savollar: sonlar, har biri uchun 2 ta (20 ta)
```

**Misol:**
```
A,B,D,C,A,B,C,D,A,B,C,D,A,B,C,D,A,B,C,D,A,B,C,D,A,B,C,D,A,B,C,D,E,F,A,3.5,2,4.2,1.5,5,3,2.8,1.2,4.5,3.7,2.1,6,3.3,1.8,4.8
```

### 2. Foydalanuvchi ID larni kiritish
1. "👥 Foydalanuvchi ID larni kiritish" tugmasini bosing
2. ID larni kiriting (har qatordan yoki vergul bilan):

**Misol 1 (har qatordan):**
```
10001
10002
10003
10004
```

**Misol 2 (vergul bilan):**
```
10001,10002,10003,10004
```

### 3. Testni faollashtirish
ID lar kiritilgandan keyin test avtomatik faollashadi va foydalanuvchilar test topshira olishadi.

### 4. Natijalarni ko'rish
"📊 Natijalarni ko'rish" tugmasini bosing. Natijalar Rasch modeli asosida ko'rsatiladi:
- Eng yuqori balldan boshlab tartiblangan
- Har bir foydalanuvchi uchun: ID, to'g'ri javoblar soni, ball, sertifikat

### 5. Testni qayta boshlash
"🔄 Testni qayta boshlash" tugmasini bossangiz:
- Barcha natijalar o'chiriladi
- To'g'ri javoblar va ID lar o'chiriladi
- Yangi test uchun qaytadan sozlash kerak

## Foydalanuvchi bo'lib test topshirish

### 1. Botni boshlash
1. Botga `/start` yuboring
2. Sizga berilgan ID raqamni kiriting

### 2. Test topshirish

**1-32 savollar:**
- A, B, C yoki D tugmalaridan birini bosing

**33-35 savollar:**
- A, B, C, D, E yoki F tugmalaridan birini bosing

**36-45 savollar (yopiq test):**
- Microsoft Math Keyboard dan foydalanib javobni kiriting
- Har bir savol uchun 2 ta javob kerak (a va b)
- Javobni to'liq kiritgach "✅ Tasdiqlash" tugmasini bosing

**Microsoft Math Keyboard imkoniyatlari:**
- **Raqamlar:** 0-9, nuqta, minus
- **Asosiy amallar:** +, ×, ÷, =
- **Darajalar:** x², x³, xⁿ, ^
- **Ildizlar:** √, ∛, ⁿ√
- **Kasrlar:** ¹/₂, ¹/₃, ¹/₄, a/b
- **Trigonometriya:** sin, cos, tan, cot, sec, csc
- **Teskari trig:** arcsin, arccos, arctan
- **Giperbolik:** sinh, cosh, tanh
- **Logarifmlar:** log, ln, log₂, log₁₀
- **Eksponenta:** e, eˣ, 10ˣ, 2ˣ
- **Qavs va belgilar:** (), [], {}, <, >
- **Maxsus:** π, e, ∞, °, ±, ≈, ≠, ≤, ≥
- **Yunon harflari:** α, β, γ, θ, λ, μ, φ, ω
- **Boshqalar:** ∑, ∏, ∫, ∂, Δ, ∇
- **Boshqarish:** ⌫ O'chirish, 🔄 Tozalash

**Matematik klaviaturadan foydalanish:**
1. Kerakli belgilarni ketma-ket bosing
2. Xato bo'lsa "⌫ O'chirish" tugmasini bosing (oxirgi belgi o'chadi)
3. Barchasini tozalash uchun "🔄 Tozalash" tugmasini bosing
4. Javob tayyor bo'lgach "✅ Tasdiqlash" tugmasini bosing

### 3. Natijani olish
Test tugagach, sizga to'g'ri javoblar soni ko'rsatiladi. Oxirgi natija (ball va sertifikat) admin tomonidan Rasch modeli asosida hisoblanadi.

## Rasch Modeli qanday ishlaydi?

Rasch modeli savol qiyinligini hisobga oladi:

1. **Savol qiyinligini aniqlash:**
   - Har bir savolni nechta o'quvchi to'g'ri yechgani hisoblanadi
   - Kam yechilgan savol = qiyinroq
   - Ko'p yechilgan savol = osonroq

2. **Ball hisoblash:**
   - Qiyinroq savolga to'g'ri javob = ko'proq ball
   - Osonroq savolga to'g'ri javob = kamroq ball

3. **Normallashtirish:**
   - Barcha balllar 0-75+ oralig'iga keltiriladi
   - Sertifikat darajasi belgilanadi

## Fayllar tuzilishi

```
📁 Telegram Bot
├── bot.py                 # Asosiy bot kodi
├── requirements.txt       # Kerakli kutubxonalar
├── test_data.json        # Test ma'lumotlari (avtomatik yaratiladi)
├── results.json          # Natijalar (avtomatik yaratiladi)
└── README.md             # Ushbu yo'riqnoma
```

## Muammolarni hal qilish

### Bot ishlamayapti
1. Python versiyasini tekshiring: `python --version`
2. Kutubxonalar o'rnatilganmi: `pip list`
3. Token to'g'ri kiritilganmi tekshiring
4. Internet ulanishni tekshiring

### "Allowed_ids" xatosi
Admin ID larni to'g'ri kiritganiga ishonch hosil qiling.

### Natijalar ko'rinmayapti
Kamida 1 ta foydalanuvchi test topshirgan bo'lishi kerak.

### "Token is invalid" xatosi
BotFather dan yangi token oling va bot.py da o'zgartiring.

## Qo'shimcha ma'lumot

**Bot funksiyalari:**
- ✅ Bir nechta foydalanuvchi bir vaqtda test topshira oladi
- ✅ Har bir foydalanuvchi faqat 1 marta test topshiradi
- ✅ Rasch modeli real vaqtda qo'llaniladi
- ✅ JSON formatda ma'lumotlar saqlanadi
- ✅ Admin uchun to'liq boshqaruv paneli

**Xavfsizlik:**
- Faqat admin natijalarni ko'ra oladi
- Faqat ruxsat berilgan ID lar test topshiradi
- Takroriy test topshirish mumkin emas

## Muallif

Matematika Test Bot - Rasch Model

## Litsenziya

MIT License - erkin foydalanish mumkin

---

**Qo'llab-quvvatlash:**
Agar savollaringiz bo'lsa yoki yordam kerak bo'lsa, admin bilan bog'laning.

**Omad tilaymiz!** 🎓📚✨