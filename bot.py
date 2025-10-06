import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
import json
import os
import numpy as np
from typing import Dict, List

# Logging sozlamalari
logging.basicConfig(level=logging.INFO)

# Bot token (o'zingizni tokeningizni kiriting)
BOT_TOKEN = "8136628313:AAEuTgoMLf7bae5Kc23h95SApzRif_DxNX4"

# Admin ID (o'zingizni ID ingizni kiriting)
ADMIN_ID = 7794618338  # O'z admin ID ingizni kiriting

# Ma'lumotlar saqlash
DATA_FILE = "test_data.json"
RESULTS_FILE = "results.json"


# FSM States
class AdminStates(StatesGroup):
    waiting_for_correct_answers = State()
    waiting_for_user_ids = State()


class UserStates(StatesGroup):
    waiting_for_id = State()
    taking_test = State()


# Ma'lumotlarni yuklash va saqlash
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"correct_answers": [], "allowed_ids": [], "test_active": False}


def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_results():
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_results(results):
    with open(RESULTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


# Rasch modelini hisoblash
def calculate_rasch_scores(all_answers: Dict[str, List]):
    """
    Rasch modeli asosida ballni hisoblash
    Qiyinroq savollarga ko'proq ball beriladi
    """
    if not all_answers:
        return {}

    num_questions = 45
    num_students = len(all_answers)

    # Har bir savol uchun to'g'ri javoblar sonini hisoblash
    question_correct_counts = [0] * num_questions

    for user_answers in all_answers.values():
        for q_num, is_correct in enumerate(user_answers):
            if is_correct:
                question_correct_counts[q_num] += 1

    # Qiyinlik koeffitsientini hisoblash (kam yechilgan = qiyinroq)
    question_difficulties = []
    for count in question_correct_counts:
        # P(correct) = count / num_students
        p_correct = count / num_students if num_students > 0 else 0.5
        # Qiyinlik: 0.1 dan 0.9 gacha normalizatsiya
        p_correct = max(0.1, min(0.9, p_correct))
        # Logit transformatsiyasi
        difficulty = -np.log(p_correct / (1 - p_correct))
        question_difficulties.append(difficulty)

    # Qiyinlikni normalizatsiya qilish (0 dan 2 gacha)
    min_diff = min(question_difficulties)
    max_diff = max(question_difficulties)
    diff_range = max_diff - min_diff if max_diff > min_diff else 1

    normalized_difficulties = []
    for diff in question_difficulties:
        norm_diff = ((diff - min_diff) / diff_range) * 2  # 0 dan 2 gacha
        normalized_difficulties.append(norm_diff)

    # Har bir foydalanuvchi uchun ballni hisoblash
    user_scores = {}
    for user_id, answers in all_answers.items():
        total_score = 0
        for q_num, is_correct in enumerate(answers):
            if is_correct:
                # Qiyinroq savolga ko'proq ball
                weight = 1 + normalized_difficulties[q_num]
                total_score += weight
        user_scores[user_id] = total_score

    # Balllarni 0-75+ oralig'iga keltirish
    if user_scores:
        max_possible = sum(1 + d for d in normalized_difficulties)
        scaled_scores = {}
        for user_id, score in user_scores.items():
            scaled_score = (score / max_possible) * 75
            scaled_scores[user_id] = round(scaled_score, 1)
        return scaled_scores

    return {}


def get_grade(score):
    """Ball asosida sertifikat darajasini aniqlash"""
    if score < 46:
        return None
    elif 46 <= score < 50:
        return "C"
    elif 50 <= score < 55:
        return "C+"
    elif 55 <= score < 60:
        return "B"
    elif 60 <= score < 65:
        return "B+"
    elif 65 <= score < 70:
        return "A"
    else:  # 70+
        return "A+"


# Microsoft Math Keyboard (Kengaytirilgan matematik klaviatura)
def get_math_keyboard():
    keyboard = [
        # Raqamlar
        [KeyboardButton(text="0"), KeyboardButton(text="1"), KeyboardButton(text="2"), KeyboardButton(text="3")],
        [KeyboardButton(text="4"), KeyboardButton(text="5"), KeyboardButton(text="6"), KeyboardButton(text="7")],
        [KeyboardButton(text="8"), KeyboardButton(text="9"), KeyboardButton(text="."), KeyboardButton(text="-")],
        # Asosiy amallar
        [KeyboardButton(text="+"), KeyboardButton(text="×"), KeyboardButton(text="÷"), KeyboardButton(text="=")],
        # Darajalar va ildizlar
        [KeyboardButton(text="x²"), KeyboardButton(text="x³"), KeyboardButton(text="xⁿ"), KeyboardButton(text="√")],
        [KeyboardButton(text="∛"), KeyboardButton(text="ⁿ√"), KeyboardButton(text="^"), KeyboardButton(text="|x|")],
        # Kasrlar va foizlar
        [KeyboardButton(text="¹/₂"), KeyboardButton(text="¹/₃"), KeyboardButton(text="¹/₄"),
         KeyboardButton(text="a/b")],
        [KeyboardButton(text="%"), KeyboardButton(text="‰"), KeyboardButton(text="∞"), KeyboardButton(text="π")],
        # Trigonometriya
        [KeyboardButton(text="sin"), KeyboardButton(text="cos"), KeyboardButton(text="tan"),
         KeyboardButton(text="cot")],
        [KeyboardButton(text="sec"), KeyboardButton(text="csc"), KeyboardButton(text="arcsin"),
         KeyboardButton(text="arccos")],
        [KeyboardButton(text="arctan"), KeyboardButton(text="sinh"), KeyboardButton(text="cosh"),
         KeyboardButton(text="tanh")],
        # Logarifmlar
        [KeyboardButton(text="log"), KeyboardButton(text="ln"), KeyboardButton(text="log₂"),
         KeyboardButton(text="log₁₀")],
        [KeyboardButton(text="e"), KeyboardButton(text="eˣ"), KeyboardButton(text="10ˣ"), KeyboardButton(text="2ˣ")],
        # Qavs va boshqalar
        [KeyboardButton(text="("), KeyboardButton(text=")"), KeyboardButton(text="["), KeyboardButton(text="]")],
        [KeyboardButton(text="{"), KeyboardButton(text="}"), KeyboardButton(text="<"), KeyboardButton(text=">")],
        # Maxsus belgilar
        [KeyboardButton(text="°"), KeyboardButton(text="′"), KeyboardButton(text="″"), KeyboardButton(text="∠")],
        [KeyboardButton(text="±"), KeyboardButton(text="≈"), KeyboardButton(text="≠"), KeyboardButton(text="≤")],
        [KeyboardButton(text="≥"), KeyboardButton(text="∈"), KeyboardButton(text="∉"), KeyboardButton(text="∅")],
        # Yig'indi va integral
        [KeyboardButton(text="∑"), KeyboardButton(text="∏"), KeyboardButton(text="∫"), KeyboardButton(text="∂")],
        [KeyboardButton(text="Δ"), KeyboardButton(text="∇"), KeyboardButton(text="∞"), KeyboardButton(text="ℓ")],
        # Maxraj va boshqalar
        [KeyboardButton(text="α"), KeyboardButton(text="β"), KeyboardButton(text="γ"), KeyboardButton(text="θ")],
        [KeyboardButton(text="λ"), KeyboardButton(text="μ"), KeyboardButton(text="φ"), KeyboardButton(text="ω")],
        # Boshqarish tugmalari
        [KeyboardButton(text="⌫ O'chirish"), KeyboardButton(text="🔄 Tozalash")],
        [KeyboardButton(text="✅ Tasdiqlash")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


# ABCD klaviatura (32 ta savol uchun)
def get_abcd_keyboard():
    keyboard = [
        [KeyboardButton(text="A"), KeyboardButton(text="B")],
        [KeyboardButton(text="C"), KeyboardButton(text="D")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=True)


# ABCDEF klaviatura (33-35 savollar uchun)
def get_abcdef_keyboard():
    keyboard = [
        [KeyboardButton(text="A"), KeyboardButton(text="B"), KeyboardButton(text="C")],
        [KeyboardButton(text="D"), KeyboardButton(text="E"), KeyboardButton(text="F")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=True)


# Bot va dispatcher yaratish
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# /start komandasi
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    data = load_data()

    if message.from_user.id == ADMIN_ID:
        keyboard = [
            [KeyboardButton(text="📝 To'g'ri javoblarni kiritish")],
            [KeyboardButton(text="👥 Foydalanuvchi ID larni kiritish")],
            [KeyboardButton(text="🔄 Testni qayta boshlash")],
            [KeyboardButton(text="📊 Natijalarni ko'rish")]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
        await message.answer(
            "Assalomu alaykum Admin!\n\n"
            "Matematika test botiga xush kelibsiz.\n"
            "Kerakli amallarni tanlang:",
            reply_markup=reply_markup
        )
    else:
        if not data.get("test_active"):
            await message.answer(
                "⚠️ Hozirda test faol emas.\n"
                "Iltimos keyinroq urinib ko'ring."
            )
        else:
            await state.set_state(UserStates.waiting_for_id)
            await message.answer(
                "Assalomu alaykum!\n\n"
                "Matematika testiga xush kelibsiz.\n"
                "Iltimos, sizga berilgan ID raqamni kiriting:"
            )


# Admin: To'g'ri javoblarni kiritish
@dp.message(F.text == "📝 To'g'ri javoblarni kiritish")
async def admin_input_answers(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    await state.set_state(AdminStates.waiting_for_correct_answers)
    await message.answer(
        "📝 To'g'ri javoblarni quyidagi formatda kiriting:\n\n"
        "1-32 savollar: A, B, C yoki D\n"
        "33-35 savollar: A, B, C, D, E yoki F\n"
        "36-45 savollar: sonli javoblar (a,b format)\n\n"
        "Misol:\n"
        "A,B,D,C,A,B,C,D,A,B,C,D,A,B,C,D,A,B,C,D,A,B,C,D,A,B,C,D,A,B,C,D,E,F,A,3.5,2,4.2,1.5,5,3,2.8,1.2,4.5,3.7\n\n"
        "36-45 lar uchun ikkita javob kerak (a,b):\n"
        "Misol: 3.5,2 (36-savol), 4.2,1.5 (37-savol)"
    )


@dp.message(AdminStates.waiting_for_correct_answers)
async def process_correct_answers(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    try:
        answers = [x.strip() for x in message.text.split(',')]

        # 36-45 savollar uchun juft bo'lishi kerak
        # 1-32: 32 ta, 33-35: 3 ta, 36-45: 10*2=20 ta = 55 ta jami
        if len(answers) != 55:
            await message.answer(
                f"❌ Xato! {len(answers)} ta javob kiritildi, 55 ta kerak.\n"
                f"1-32: 32 ta ABCD\n"
                f"33-35: 3 ta ABCDEF\n"
                f"36-45: 20 ta son (har bir savol uchun 2 ta)\n\n"
                "Qaytadan kiriting:"
            )
            return

        # Formatni tekshirish
        for i in range(32):
            if answers[i].upper() not in ['A', 'B', 'C', 'D']:
                await message.answer(f"❌ Xato {i + 1}-savolda! A, B, C yoki D bo'lishi kerak.")
                return

        for i in range(32, 35):
            if answers[i].upper() not in ['A', 'B', 'C', 'D', 'E', 'F']:
                await message.answer(f"❌ Xato {i + 1}-savolda! A, B, C, D, E yoki F bo'lishi kerak.")
                return

        # 36-45 sonlarni tekshirish
        for i in range(35, 55):
            try:
                float(answers[i])
            except ValueError:
                await message.answer(f"❌ Xato {36 + (i - 35) // 2}-savolda! Son bo'lishi kerak.")
                return

        data = load_data()
        data["correct_answers"] = answers
        data["test_active"] = False
        save_data(data)

        await state.clear()
        await message.answer(
            "✅ To'g'ri javoblar muvaffaqiyatli saqlandi!\n\n"
            "Endi foydalanuvchi ID larini kiriting.",
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text="👥 Foydalanuvchi ID larni kiritish")]],
                resize_keyboard=True
            )
        )
    except Exception as e:
        await message.answer(f"❌ Xatolik yuz berdi: {str(e)}\nQaytadan urinib ko'ring.")


# Admin: Foydalanuvchi ID larni kiritish
@dp.message(F.text == "👥 Foydalanuvchi ID larni kiritish")
async def admin_input_ids(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    await state.set_state(AdminStates.waiting_for_user_ids)
    await message.answer(
        "👥 Foydalanuvchi ID raqamlarini kiriting.\n\n"
        "Har bir ID yangi qatordan yoki vergul bilan ajratilgan bo'lsin.\n"
        "Maksimal 500 ta ID kiritishingiz mumkin.\n\n"
        "Misol:\n"
        "12345\n"
        "67890\n"
        "11111\n\n"
        "yoki:\n"
        "12345,67890,11111"
    )


@dp.message(AdminStates.waiting_for_user_ids)
async def process_user_ids(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    try:
        # Vergul yoki yangi qator bilan ajratish
        text = message.text.replace('\n', ',')
        ids = [x.strip() for x in text.split(',') if x.strip()]

        if len(ids) > 500:
            await message.answer("❌ Maksimal 500 ta ID kiritishingiz mumkin!")
            return

        # ID larni tekshirish
        valid_ids = []
        for id_str in ids:
            if id_str.isdigit():
                valid_ids.append(id_str)
            else:
                await message.answer(f"❌ Noto'g'ri ID: {id_str}\nFaqat raqamlar bo'lishi kerak.")
                return

        data = load_data()

        if not data.get("correct_answers"):
            await message.answer("❌ Avval to'g'ri javoblarni kiriting!")
            return

        data["allowed_ids"] = valid_ids
        data["test_active"] = True
        save_data(data)

        # Natijalarni tozalash
        save_results({})

        await state.clear()
        await message.answer(
            f"✅ {len(valid_ids)} ta ID muvaffaqiyatli saqlandi!\n\n"
            "🟢 Test endi faol!\n\n"
            "Foydalanuvchilar test topshira olishadi.",
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[
                    [KeyboardButton(text="📊 Natijalarni ko'rish")],
                    [KeyboardButton(text="🔄 Testni qayta boshlash")]
                ],
                resize_keyboard=True
            )
        )
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}\nQaytadan urinib ko'ring.")


# Admin: Testni qayta boshlash
@dp.message(F.text == "🔄 Testni qayta boshlash")
async def admin_reset_test(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return

    data = load_data()
    data["test_active"] = False
    data["correct_answers"] = []
    data["allowed_ids"] = []
    save_data(data)

    save_results({})

    await message.answer(
        "✅ Test qayta boshlandi!\n\n"
        "Yangi to'g'ri javoblar va ID larni kiriting.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="📝 To'g'ri javoblarni kiritish")],
                [KeyboardButton(text="👥 Foydalanuvchi ID larni kiritish")]
            ],
            resize_keyboard=True
        )
    )


# Admin: Natijalarni ko'rish
@dp.message(F.text == "📊 Natijalarni ko'rish")
async def admin_view_results(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return

    results = load_results()

    if not results:
        await message.answer("📊 Hozircha natijalar yo'q.")
        return

    # Rasch modelini qo'llash
    all_answers = {}
    for user_id, result in results.items():
        all_answers[user_id] = result.get("correct_flags", [])

    rasch_scores = calculate_rasch_scores(all_answers)

    # Natijalarni saralash
    sorted_results = sorted(
        rasch_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    report = "📊 TEST NATIJALARI (Rasch Model)\n"
    report += "=" * 40 + "\n\n"

    for rank, (user_id, score) in enumerate(sorted_results, 1):
        grade = get_grade(score)
        grade_text = f"🎓 {grade}" if grade else "❌ Sertifikat yo'q"
        user_result = results[user_id]
        correct_count = user_result.get("correct_count", 0)

        report += f"{rank}. ID: {user_id}\n"
        report += f"   To'g'ri: {correct_count}/45\n"
        report += f"   Ball: {score}\n"
        report += f"   {grade_text}\n\n"

    # Uzun bo'lsa bo'laklarga bo'lish
    if len(report) > 4000:
        parts = [report[i:i + 4000] for i in range(0, len(report), 4000)]
        for part in parts:
            await message.answer(part)
    else:
        await message.answer(report)


# Foydalanuvchi: ID kiritish
@dp.message(UserStates.waiting_for_id)
async def user_input_id(message: types.Message, state: FSMContext):
    user_input_id = message.text.strip()
    data = load_data()

    if user_input_id not in data.get("allowed_ids", []):
        await message.answer(
            "❌ Sizning ID raqamingiz ro'yxatda yo'q.\n\n"
            "Iltimos, to'g'ri ID kiriting yoki admin bilan bog'laning."
        )
        return

    # Avval test topshirganmi tekshirish
    results = load_results()
    if user_input_id in results:
        await message.answer(
            "⚠️ Siz allaqachon test topshirgansiz!\n\n"
            f"Sizning natijangiz:\n"
            f"To'g'ri javoblar: {results[user_input_id]['correct_count']}/45"
        )
        await state.clear()
        return

    await state.update_data(user_id=user_input_id, current_question=1, answers=[])
    await state.set_state(UserStates.taking_test)

    await message.answer(
        "✅ ID tasdiqlandi!\n\n"
        "📝 Test boshlanmoqda...\n\n"
        "Testda 45 ta savol bor:\n"
        "• 1-32: ABCD javoblar\n"
        "• 33-35: ABCDEF javoblar\n"
        "• 36-45: Yopiq test (son kiritish)\n\n"
        "Omad tilaymiz! 🍀"
    )

    await asyncio.sleep(1)
    await ask_question(message, state)


async def ask_question(message: types.Message, state: FSMContext):
    user_data = await state.get_data()
    q_num = user_data['current_question']

    if q_num <= 32:
        # ABCD savollar
        keyboard = get_abcd_keyboard()
        await message.answer(
            f"❓ Savol {q_num}/45\n\n"
            f"Javobni tanlang (A, B, C yoki D):",
            reply_markup=keyboard
        )
    elif q_num <= 35:
        # ABCDEF savollar
        keyboard = get_abcdef_keyboard()
        await message.answer(
            f"❓ Savol {q_num}/45\n\n"
            f"Javobni tanlang (A, B, C, D, E yoki F):",
            reply_markup=keyboard
        )
    else:
        # 36-45 yopiq testlar (a va b javoblar)
        sub_question = "a" if (q_num - 36) % 1 == 0 and len(user_data.get('current_open_answer', [])) == 0 else "b"

        keyboard = get_math_keyboard()
        await message.answer(
            f"❓ Savol {q_num}/45 ({sub_question})\n\n"
            f"Javobni kiriting va '✅ Tasdiqlash' tugmasini bosing:",
            reply_markup=keyboard
        )


@dp.message(UserStates.taking_test)
async def process_answer(message: types.Message, state: FSMContext):
    user_data = await state.get_data()
    q_num = user_data['current_question']
    answer_text = message.text.strip()

    if q_num <= 35:
        # Test javoblari (ABCD yoki ABCDEF)
        if q_num <= 32 and answer_text.upper() not in ['A', 'B', 'C', 'D']:
            await message.answer("❌ Faqat A, B, C yoki D javob bering!")
            return

        if 33 <= q_num <= 35 and answer_text.upper() not in ['A', 'B', 'C', 'D', 'E', 'F']:
            await message.answer("❌ Faqat A, B, C, D, E yoki F javob bering!")
            return

        answers = user_data.get('answers', [])
        answers.append(answer_text.upper())
        await state.update_data(answers=answers, current_question=q_num + 1)

        if q_num < 45:
            await ask_question(message, state)
        else:
            await finish_test(message, state)

    else:
        # Yopiq test (36-45) - Microsoft Math Keyboard
        current_open = user_data.get('current_open_answer', [])

        # Boshqarish tugmalari
        if answer_text == "⌫ O'chirish":
            # Oxirgi belgini o'chirish
            if current_open:
                current_open.pop()
                await state.update_data(current_open_answer=current_open)
                display_text = ''.join(current_open) if current_open else "Bo'sh"
                await message.answer(f"Joriy javob: {display_text}")
            else:
                await message.answer("❌ O'chiradigan narsa yo'q!")
            return

        elif answer_text == "🔄 Tozalash":
            # Barchasini tozalash
            await state.update_data(current_open_answer=[])
            await message.answer("✅ Javob tozalandi. Qaytadan kiriting:")
            return

        elif answer_text == "✅ Tasdiqlash":
            if not current_open:
                await message.answer("❌ Avval javob kiriting!")
                return

            # Birinchi javob (a)
            answers = user_data.get('answers', [])
            answers.append(''.join(current_open))

            # Ikkinchi javob (b) uchun
            if len(answers) < (q_num - 35) * 2 + 35:
                await state.update_data(answers=answers, current_open_answer=[])
                keyboard = get_math_keyboard()
                await message.answer(
                    f"✅ Birinchi javob saqlandi!\n\n"
                    f"❓ Savol {q_num}/45 (b)\n\n"
                    f"Ikkinchi javobni kiriting:",
                    reply_markup=keyboard
                )
            else:
                # Ikkalasi ham kiritildi
                await state.update_data(answers=answers, current_question=q_num + 1, current_open_answer=[])

                if q_num < 45:
                    await message.answer("✅ Javob saqlandi!")
                    await asyncio.sleep(0.5)
                    await ask_question(message, state)
                else:
                    await finish_test(message, state)
        else:
            # Belgi yoki ifoda qo'shish
            current_open.append(answer_text)
            await state.update_data(current_open_answer=current_open)

            # Joriy javobni ko'rsatish
            display_text = ''.join(current_open)
            await message.answer(
                f"📝 Joriy javob:\n\n"
                f"{display_text}\n\n"
                f"➕ Davom eting yoki ✅ Tasdiqlang"
            )


async def finish_test(message: types.Message, state: FSMContext):
    user_data = await state.get_data()
    user_id = user_data['user_id']
    user_answers = user_data['answers']

    data = load_data()
    correct_answers = data['correct_answers']

    # Javoblarni tekshirish
    correct_count = 0
    correct_flags = []

    for i, (user_ans, correct_ans) in enumerate(zip(user_answers, correct_answers)):
        if i < 35:
            # Test javoblari
            is_correct = user_ans.upper() == correct_ans.upper()
        else:
            # Sonli javoblar
            try:
                is_correct = abs(float(user_ans) - float(correct_ans)) < 0.1
            except:
                is_correct = False

        if is_correct:
            correct_count += 1
        correct_flags.append(is_correct)

    # Natijani saqlash
    results = load_results()
    results[user_id] = {
        "user_answers": user_answers,
        "correct_count": correct_count,
        "correct_flags": correct_flags,
        "timestamp": datetime.now().isoformat()
    }
    save_results(results)

    await message.answer(
        f"✅ Test yakunlandi!\n\n"
        f"To'g'ri javoblar: {correct_count}/45\n\n"
        f"Natijalar keyinroq e'lon qilinadi.\n"
        f"Rasch modeli asosida ball hisoblanadi va sertifikat beriladi.\n\n"
        f"Ishtirok etganingiz uchun rahmat! 🎉",
        reply_markup=types.ReplyKeyboardRemove()
    )

    await state.clear()


# Botni ishga tushirish
async def main():
    await dp.start_polling(bot)


if __name__ == '__main__':
    print("Bot ishga tushdi...")
    asyncio.run(main())