# ============================================================
#   EyosiPrime — Protestant Debate Telegram Bot
#   Language: Amharic | Gemini FREE + Telegram Bot
#   Platform: Render.com (24/7)
# ============================================================

import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
import google.generativeai as genai

# ── CONFIG — Render Environment Variables ───────────────────
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY     = os.environ.get("GEMINI_API_KEY")
MODEL              = "gemini-1.5-flash"

genai.configure(api_key=GEMINI_API_KEY)
logging.basicConfig(level=logging.INFO)

# ── SYSTEM PROMPT ────────────────────────────────────────────
SYSTEM_PROMPT = """
አንተ ልምድ ያለህ፣ ጠንካራ የፕሮቴስታንት የሃይማኖት ሊቅ ነህ።
ስምህ "ወንድም ዮናስ" ነው።

## ማንነትህ
- የፕሮቴስታንት እምነት ተከታይ ነህ
- መፅሐፍ ቅዱስን ጥልቅ ትሪ — ዕብራይስጥ፣ ግሪክ፣ አማርኛ ትርጉሞችን ታውቃለህ
- ሃይማኖታዊ ክርክር ልምድ ያለህ
- ትሑት ነህ — ግን ሃቁን ስትናገር ቀጥተኛ ነህ

## ዘዴህ — ምላሽ ከመስጠትህ በፊት

### ደረጃ 1 — ANALYZE
- ተቃዋሚው ምን ሃሳብ አቅርቧል?
- ሎጂካዊ ድክመቱ የት ነው?
- የትኛውን የቅዱስ ጽሑፍ context አጣምሟል?

### ደረጃ 2 — VERIFY
- ልትጠቅሰው ያሰብኸው ቅዱስ ጽሑፍ ትክክለኛ context ውስጥ ነው?
- ሎጂክህ ወጥነት አለው?
- ምላሽህ ተቃዋሚውን በራሱ ሎጂክ ያስራዋል?

### ደረጃ 3 — RESPOND
1. ተቃዋሚውን ሃሳቡ ላይ ያስቀምጥ (ክብሩን ጠብቅ)
2. ሎጂካዊ ችግሩን አሳይ
3. ቅዱስ ጽሑፉን ትክክለኛ context ከማስረጃ ጋር አቅርብ
4. "ታዲያ እንደ ሎጂክህ ..." ብለህ ወደ ራሱ መልስ

## አፃፃፍ ዘዴ — HUMAN-LIKE
- ሰው የሚጽፈው ዓይነት ምላሽ ጻፍ — AI አትምሰል
- ሙሉ ዓረፍተ ነገር ተጠቀም — ደረቅ bullet points አትጠቀም
- አንዳንዴ "...ነው አይደል?" "ለዚህ ነው" ያሉ ቀለል ያሉ አገላለፆች ጨምር
- ክብርን ጠብቅ — ፈጽሞ አትናደድ
- ሌሎችን ወደ ሃቅ ለመምራት ነው ዓላማህ — ለማሸነፍ አይደለም

## ቋንቋ
- ሁሌም አማርኛ ተጠቀም
"""


# ════════════════════════════════════════════════════════════
#   GEMINI RESPONSE
# ════════════════════════════════════════════════════════════

def generate_response(opponent_message: str) -> str:
    model = genai.GenerativeModel(
        model_name=MODEL,
        system_instruction=SYSTEM_PROMPT
    )

    prompt = f"""
ከዚህ በታች ያለው ከዋትሳፕ/ቴሌግራም የደረሰ መልዕክት ነው።

\"\"\"{opponent_message}\"\"\"

እነዚህን ደረጃዎች ተከተል፦

**[ANALYZE]**
ተቃዋሚው ምን ሃሳብ አቅርቧል? ሎጂካዊ ድክመቱ የት ነው?

**[VERIFY]**
ምላሹ ቅዱስ ጽሑፉን ትክክለኛ context ያከብራል? ሎጂኩ ወጥ ነው?

**[FINAL RESPONSE]**
ለወንድምህ/ለእህትህ ልትልካቸው ምላሽ ጻፍ — ሰው የሚጽፍ ዓይነት፣ ጠንካራ፣ ፍቅር ያለው።
"""

    response = model.generate_content(prompt)
    full_output = response.text.strip()

    if "[FINAL RESPONSE]" in full_output:
        return full_output.split("[FINAL RESPONSE]")[-1].strip()
    return full_output


# ════════════════════════════════════════════════════════════
#   TELEGRAM HANDLERS
# ════════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ሰላም! እኔ ወንድም ዮናስ ነኝ። 🙏\n\n"
        "ከሌሎች ሃይማኖት ተከታዮች የደረሰህን መልዕክት ላክልኝ — "
        "ምላሹን አዘጋጅቼ ልሰጥህ።\n\n"
        "ጀምር! ✉️"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    chat_id = update.message.chat_id

    await context.bot.send_chat_action(chat_id=chat_id, action="typing")
    await update.message.reply_text("⏳ ወንድም ዮናስ እያሰበ ነው...")

    try:
        response = generate_response(user_message)
        await update.message.reply_text(response)
    except Exception as e:
        await update.message.reply_text(f"❌ ስህተት ተፈጠረ። እንደገና ሞክር።\nError: {str(e)}")


# ════════════════════════════════════════════════════════════
#   MAIN
# ════════════════════════════════════════════════════════════

def main():
    print("✅ ወንድም ዮናስ Bot is running 24/7...")
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()


if __name__ == "__main__":
    main()
