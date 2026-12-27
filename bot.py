import json
import os
from pathlib import Path
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ==========================================
# الإعدادات الأساسية - عدّل القيم هنا
# ==========================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "PUT_YOUR_BOT_TOKEN_HERE")
# ضع رقم الـ ID الخاص بحسابك في تيليجرام (يمكنك معرفته بإرسال /myid للبوت)
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

DATA_FILE = Path("lectures.json")

# قائمة الكورسات والمواد
COURSES = {
    "term1": {
        "title": "الكورس الاول",
        "subjects": {
            "prog": "مادة البرمجة (C++)",
            "arabic": "اللغة العربية",
            "rights": "حقوق الانسان",
            "computer": "اساسيات الحاسوب",
            "digital": "الرقمية",
            "math": "الرياضيات",
            "ai": "مبادئ الذكاء الاصطناعي",
        },
    },
    "term2": {
        "title": "الكورس الثاني",
        "subjects": {
            # يمكنك إضافة مواد الكورس الثاني هنا بنفس الطريقة:
            # "sub1": "اسم المادة الاولى",
        },
    },
}

# ملفات Google Drive الجاهزة للكورس الأول (مربوطة مباشرة بمجلدك)
DRIVE_FILES = {
    "term1:prog": [
        {
            "name": "محاضرة 1 و 2: Abstract of programming languages",
            "id": "1mXIOvwnhZgLeD2h_qEDg3ulhKR_GivRT",
            "url": "https://drive.google.com/file/d/1mXIOvwnhZgLeD2h_qEDg3ulhKR_GivRT/view?usp=drivesdk",
        },
        {
            "name": "محاضرة 3 و 4: C++ language concepts",
            "id": "1cTrgxr2FnoLCdapd0U7EOhLhGGThADdG",
            "url": "https://drive.google.com/file/d/1cTrgxr2FnoLCdapd0U7EOhLhGGThADdG/view?usp=drivesdk",
        },
        {
            "name": "محاضرة 5 و 6: Basic element and tools of C++",
            "id": "1bT_01Xxr6Ua7AgMrcuiat-eWBTs5ptGS",
            "url": "https://drive.google.com/file/d/1bT_01Xxr6Ua7AgMrcuiat-eWBTs5ptGS/view?usp=drivesdk",
        },
        {
            "name": "محاضرة 7 و 8: Expressions in C++",
            "id": "1FYMXTVAwPv6wnrcQjMIk53FWKK9LjHiP",
            "url": "https://drive.google.com/file/d/1FYMXTVAwPv6wnrcQjMIk53FWKK9LjHiP/view?usp=drivesdk",
        },
        {
            "name": "محاضرة 9 و 10: Control Structures in C++",
            "id": "1aBIYH-rL1Ha67JLUh9P-U6ivOKujYSCx",
            "url": "https://drive.google.com/file/d/1aBIYH-rL1Ha67JLUh9P-U6ivOKujYSCx/view?usp=drivesdk",
        },
        {
            "name": "محاضرة 11 و 12: Control Structures in C++ II",
            "id": "158mkLT0M5Zcu2RCsRN5ywAtBh1YiacUB",
            "url": "https://drive.google.com/file/d/158mkLT0M5Zcu2RCsRN5ywAtBh1YiacUB/view?usp=drivesdk",
        },
        {
            "name": "محاضرة 13: Loops in C++",
            "id": "1b9WwjI9x1LHIxGSAPCYyPyRPoY5WylX2",
            "url": "https://drive.google.com/file/d/1b9WwjI9x1LHIxGSAPCYyPyRPoY5WylX2/view?usp=drivesdk",
        },
        {
            "name": "محاضرة 14 و 15: Loop in C++ II",
            "id": "1R49dPxIKVuMuHxWyEYS83iHHw-I1A9Qq",
            "url": "https://drive.google.com/file/d/1R49dPxIKVuMuHxWyEYS83iHHw-I1A9Qq/view?usp=drivesdk",
        },
    ],
    "term1:arabic": [
        {
            "name": "ملزمة الإملاء",
            "id": "13sQhR2IK_01PG8rCn8GI0iYJhCGeRq64",
            "url": "https://drive.google.com/file/d/13sQhR2IK_01PG8rCn8GI0iYJhCGeRq64/view?usp=drivesdk",
        },
    ],
    "term1:rights": [
        {
            "name": "محاضرات مادة حقوق الإنسان - الصف الأول",
            "id": "1RSKpM4dxHxE90epcz6g3md6gK11F8QcB",
            "url": "https://drive.google.com/file/d/1RSKpM4dxHxE90epcz6g3md6gK11F8QcB/view?usp=drivesdk",
        },
    ],
    "term1:computer": [
        {
            "name": "الحقيبة العلمية لمادة اساسيات الحاسوب والشبكات (35 MB)",
            "id": "11CbA_u-gd9FcsbOJWuwSqBATlnfTYYO2",
            "url": "https://drive.google.com/file/d/11CbA_u-gd9FcsbOJWuwSqBATlnfTYYO2/view?usp=drivesdk",
        },
    ],
    "term1:digital": [
        {
            "name": "Digital Logic",
            "id": "1FlxRh4nGQEw75JMuSMn01HjKKDFiOTSN",
            "url": "https://drive.google.com/file/d/1FlxRh4nGQEw75JMuSMn01HjKKDFiOTSN/view?usp=drivesdk",
        },
    ],
    "term1:math": [
        {
            "name": "الرياضيات والتحليل العددي (1)",
            "id": "1WguXqVCudrmEdzM0UiuKgYPJm-lv1QlF",
            "url": "https://drive.google.com/file/d/1WguXqVCudrmEdzM0UiuKgYPJm-lv1QlF/view?usp=drivesdk",
        },
    ],
    "term1:ai": [
        {
            "name": "Week 01: Introduction to AI",
            "id": "1bZ3llrv-tlqxskVXggc7aT8Br0TPSBV4",
            "url": "https://drive.google.com/file/d/1bZ3llrv-tlqxskVXggc7aT8Br0TPSBV4/view?usp=drivesdk",
        },
        {
            "name": "Week 02: History and Types of AI",
            "id": "1MhcmpVefGtEGHBPvCzFPwemgf1Tl7nSg",
            "url": "https://drive.google.com/file/d/1MhcmpVefGtEGHBPvCzFPwemgf1Tl7nSg/view?usp=drivesdk",
        },
        {
            "name": "Week 03: Intelligent Agents",
            "id": "1w6oJ0v48UZ9az5fRELP-kJtSl_XUhsHG",
            "url": "https://drive.google.com/file/d/1w6oJ0v48UZ9az5fRELP-kJtSl_XUhsHG/view?usp=drivesdk",
        },
        {
            "name": "Week 04: Problem Representation",
            "id": "1dii4i99KXMapKXBsDD4_F7_bI4gvQZ8K",
            "url": "https://drive.google.com/file/d/1dii4i99KXMapKXBsDD4_F7_bI4gvQZ8K/view?usp=drivesdk",
        },
        {
            "name": "Week 05: State Space",
            "id": "1ap9LRv6XwKQgJXZhGCZUB-KBSzH09IR7",
            "url": "https://drive.google.com/file/d/1ap9LRv6XwKQgJXZhGCZUB-KBSzH09IR7/view?usp=drivesdk",
        },
    ],
}


# ==========================================
# دوال حفظ وقراءة المحاضرات المرفوعة مباشرة
# ==========================================
def load_lectures() -> dict:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def save_lectures(data: dict) -> None:
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main_menu_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("الكورس الاول", callback_data="course:term1")],
        [InlineKeyboardButton("الكورس الثاني", callback_data="course:term2")],
    ]
    return InlineKeyboardMarkup(keyboard)


def subjects_keyboard(course_key: str, prefix: str = "subject") -> InlineKeyboardMarkup:
    subjects = COURSES[course_key]["subjects"]
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"{prefix}:{course_key}:{sub_id}")]
        for sub_id, name in subjects.items()
    ]
    back_target = "home" if prefix == "subject" else "admin_home"
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data=back_target)])
    return InlineKeyboardMarkup(keyboard)


def is_admin(user_id: int) -> bool:
    return ADMIN_ID != 0 and user_id == ADMIN_ID


def direct_download_url(file_id: str) -> str:
    return f"https://drive.google.com/uc?export=download&id={file_id}"


# ==========================================
# أوامر البوت
# ==========================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("upload_target", None)
    text = "اهلا وسهلا بك ببوت مساعدة CNC\nاختر الكورس لعرض المواد:"
    await update.message.reply_text(text, reply_markup=main_menu_keyboard())


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    await update.message.reply_text(
        f"معرّف حسابك (ADMIN_ID) هو:\n`{user_id}`", parse_mode="Markdown"
    )


async def upload_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("هذا الأمر مخصص للمشرف فقط.")
        return

    keyboard = [
        [InlineKeyboardButton("رفع إلى: الكورس الاول", callback_data="admin_course:term1")],
        [InlineKeyboardButton("رفع إلى: الكورس الثاني", callback_data="admin_course:term2")],
    ]
    await update.message.reply_text(
        "اختر الكورس الذي تريد رفع المحاضرات الإضافية له:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def done_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if context.user_data.pop("upload_target", None):
        await update.message.reply_text(
            "تم إنهاء وضع رفع الملفات ✅", reply_markup=main_menu_keyboard()
        )
    else:
        await update.message.reply_text("أنت لست في وضع الرفع حالياً.")


# ==========================================
# التعامل مع ضغطات الأزرار
# ==========================================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "home":
        await query.edit_message_text(
            "اهلا وسهلا بك ببوت مساعدة CNC\nاختر الكورس لعرض المواد:",
            reply_markup=main_menu_keyboard(),
        )
        return

    if data.startswith("course:"):
        course_key = data.split(":", 1)[1]
        course = COURSES.get(course_key)
        if not course:
            return

        if not course["subjects"]:
            keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data="home")]]
            await query.edit_message_text(
                f"لم يتم إضافة مواد {course['title']} بعد.",
                reply_markup=InlineKeyboardMarkup(keyboard),
            )
            return

        await query.edit_message_text(
            f"مواد {course['title']}:\nاختر المادة لتحميل المحاضرات:",
            reply_markup=subjects_keyboard(course_key, prefix="subject"),
        )
        return

    if data.startswith("subject:"):
        _, course_key, sub_id = data.split(":", 2)
        course = COURSES.get(course_key)
        sub_name = course["subjects"].get(sub_id) if course else None
        if not sub_name:
            return

        key = f"{course_key}:{sub_id}"
        drive_items = DRIVE_FILES.get(key, [])
        tg_items = load_lectures().get(key, [])

        back_kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع للمواد", callback_data=f"course:{course_key}")],
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="home")],
        ])

        if not drive_items and not tg_items:
            await query.edit_message_text(
                f"لا توجد محاضرات مرفوعة لمادة ({sub_name}) حالياً.",
                reply_markup=back_kb,
            )
            return

        chat_id = query.message.chat_id

        # 1) عرض محاضرات Google Drive بأزرار عرض وتحميل مباشر
        if drive_items:
            drive_buttons = []
            for item in drive_items:
                drive_buttons.append([
                    InlineKeyboardButton(f"📄 {item['name']}", url=item["url"]),
                    InlineKeyboardButton("⬇️ تحميل", url=direct_download_url(item["id"])),
                ])
            drive_buttons.append(
                [InlineKeyboardButton("🔙 رجوع للمواد", callback_data=f"course:{course_key}")]
            )
            drive_buttons.append(
                [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="home")]
            )
            await query.edit_message_text(
                f"محاضرات مادة ({sub_name}) — ({len(drive_items)} ملف):\n"
                "اضغط على اسم المحاضرة للعرض أو زر (تحميل) للتنزيل المباشر:",
                reply_markup=InlineKeyboardMarkup(drive_buttons),
            )
        else:
            await query.edit_message_text(f"جاري إرسال محاضرات مادة ({sub_name})...")

        # 2) إرسال أي ملفات إضافية مرفوعة مباشرة داخل تيليجرام عبر /upload
        for idx, item in enumerate(tg_items, start=1):
            caption = item.get("name", f"محاضرة {idx}")
            file_id = item["file_id"]
            file_type = item.get("type", "document")

            if file_type == "photo":
                await context.bot.send_photo(chat_id=chat_id, photo=file_id, caption=caption)
            elif file_type == "video":
                await context.bot.send_video(chat_id=chat_id, video=file_id, caption=caption)
            else:
                await context.bot.send_document(chat_id=chat_id, document=file_id, caption=caption)

        if tg_items:
            await context.bot.send_message(
                chat_id=chat_id,
                text=f"تم إرسال {len(tg_items)} ملف إضافي لمادة ({sub_name}) ✅",
                reply_markup=back_kb,
            )
        return

    # ----- لوحة المشرف لرفع الملفات -----
    if data == "admin_home":
        if not is_admin(query.from_user.id):
            return
        keyboard = [
            [InlineKeyboardButton("رفع إلى: الكورس الاول", callback_data="admin_course:term1")],
            [InlineKeyboardButton("رفع إلى: الكورس الثاني", callback_data="admin_course:term2")],
        ]
        await query.edit_message_text(
            "اختر الكورس الذي تريد رفع المحاضرات الإضافية له:",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        return

    if data.startswith("admin_course:"):
        if not is_admin(query.from_user.id):
            return
        course_key = data.split(":", 1)[1]
        course = COURSES.get(course_key)
        if not course or not course["subjects"]:
            await query.edit_message_text(
                "لا توجد مواد مضافة في هذا الكورس بعد.",
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("🔙 رجوع", callback_data="admin_home")]]
                ),
            )
            return

        await query.edit_message_text(
            f"اختر المادة في {course['title']} لرفع الملفات إليها:",
            reply_markup=subjects_keyboard(course_key, prefix="admin_sub"),
        )
        return

    if data.startswith("admin_sub:"):
        if not is_admin(query.from_user.id):
            return
        _, course_key, sub_id = data.split(":", 2)
        sub_name = COURSES[course_key]["subjects"][sub_id]
        context.user_data["upload_target"] = f"{course_key}:{sub_id}"
        await query.edit_message_text(
            f"أرسل الآن ملفات المحاضرات لمادة ({sub_name}) (PDF، صور، فيديو، أو مستندات).\n"
            "عندما تنتهي أرسل الأمر /done"
        )


# ==========================================
# استقبال وحفظ الملفات الإضافية من المشرف
# ==========================================
async def handle_file_upload(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return

    target = context.user_data.get("upload_target")
    if not target:
        return

    message = update.message
    file_info = None

    if message.document:
        file_info = {
            "type": "document",
            "file_id": message.document.file_id,
            "name": message.caption or message.document.file_name or "ملف محاضرة",
        }
    elif message.photo:
        file_info = {
            "type": "photo",
            "file_id": message.photo[-1].file_id,
            "name": message.caption or "صورة محاضرة",
        }
    elif message.video:
        file_info = {
            "type": "video",
            "file_id": message.video.file_id,
            "name": message.caption or message.video.file_name or "فيديو محاضرة",
        }

    if not file_info:
        return

    data = load_lectures()
    data.setdefault(target, []).append(file_info)
    save_lectures(data)

    await message.reply_text(
        f"تم حفظ الملف: {file_info['name']} ✅\n"
        "أرسل ملفاً آخر أو أرسل /done للإنهاء."
    )


def main() -> None:
    if BOT_TOKEN == "PUT_YOUR_BOT_TOKEN_HERE":
        raise ValueError("يرجى وضع BOT_TOKEN الخاص بالبوت داخل الكود أو كمتغير بيئة.")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", my_id))
    app.add_handler(CommandHandler("upload", upload_command))
    app.add_handler(CommandHandler("done", done_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(
        MessageHandler(filters.Document.ALL | filters.PHOTO | filters.VIDEO, handle_file_upload)
    )

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
