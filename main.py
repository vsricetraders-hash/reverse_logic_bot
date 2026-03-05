import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# --- FIXED CREDENTIALS (SAB KUCH SET HAI) ---
TOKEN = "8758109945:AAGPDZNV5txd0JCwI4KeIG0pQM2PyPM1nTQ"
ADMIN_ID = 7547556635
UPI_ID = "9336258808@ptaxis"
COMMISSION = 0.10  # 10% Commission

# Game Data Store (Temporary - Restart par reset hoga)
bets = {"A": [], "B": []}
user_balances = {}

# Logging for errors
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_balances:
        user_balances[user_id] = 0
    
    msg = (
        "🔥 **WELCOME TO REVERSE LOGIC** 🔥\n\n"
        "Yahan dimaag ulta chalta hai! Minority (Kam log) jeetenge.\n"
        "Baki sabka paisa Admin ka, aur Winners ko double (minus 10%)!\n\n"
        f"💰 Your Balance: ₹{user_balances[user_id]}"
    )
    
    keyboard = [
        [InlineKeyboardButton("🔵 Option A", callback_data='bet_A'),
         InlineKeyboardButton("🔴 Option B", callback_data='bet_B')],
        [InlineKeyboardButton("➕ Deposit", callback_data='deposit'),
         InlineKeyboardButton("📊 My Balance", callback_data='balance')],
        [InlineKeyboardButton("📢 Channel Join Karo", url='https://t.me/your_channel')] # Apna link badal lena
    ]
    await update.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data

    if data.startswith('bet_'):
        choice = data.split('_')[1]
        bet_amt = 10 # Default 10rs bet
        if user_balances.get(user_id, 0) < bet_amt:
            await query.answer("❌ Balance kam hai! Pehle Deposit karo.", show_alert=True)
            return
        user_balances[user_id] -= bet_amt
        bets[choice].append({"id": user_id, "amount": bet_amt})
        await query.answer(f"✅ ₹{bet_amt} lag gaye {choice} par!", show_alert=True)
        await query.edit_message_text(f"🎯 Bet Lag Chuki Hai!\n\nOption: {choice}\nAmount: ₹{bet_amt}\n\nAgla Result ka intezar karein.")

    elif data == 'deposit':
        deposit_msg = (
            "📥 **DEPOSIT KAISE KAREIN?**\n\n"
            f"1. Is UPI ID par paise bhejein: `{UPI_ID}`\n"
            "2. Screenshot aur apni User ID (@lamvaibhav90) ko bhejein.\n"
            f"3. Aapki User ID: `{user_id}`\n\n"
            "Admin turant balance add kar dega!"
        )
        await query.message.reply_text(deposit_msg, parse_mode='Markdown')

    elif data == 'balance':
        bal = user_balances.get(user_id, 0)
        await query.answer(f"💰 Your Balance: ₹{bal}", show_alert=True)

# --- ADMIN COMMANDS ---

async def add_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID: return
    try:
        target_id = int(context.args[0])
        amount = float(context.args[1])
        user_balances[target_id] = user_balances.get(target_id, 0) + amount
        await update.message.reply_text(f"✅ Added ₹{amount} to {target_id}")
    except:
        await update.message.reply_text("❌ Format: /add [UserID] [Amount]")

async def result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID: return
    
    count_A = len(bets["A"])
    count_B = len(bets["B"])
    
    if count_A == 0 and count_B == 0:
        await update.message.reply_text("❌ Koi bets nahi lagi hain!")
        return

    # Minority Wins Logic
    if count_A == count_B:
        winner_side = "A" # Barabar hone par kisi ek ko jita do
    else:
        winner_side = "A" if count_A < count_B else "B"
    
    win_msg = f"🏁 **RESULT: OPTION {winner_side} WINS!** 🏁\n\n"
    win_msg += f"🔵 Option A: {count_A} Players\n🔴 Option B: {count_B} Players\n\n"
    
    # Payout to Winners
    for winner in bets[winner_side]:
        # Double minus 10% commission
        final_win = (winner["amount"] * 2) * (1 - COMMISSION)
        user_balances[winner["id"]] += final_win
        try:
            await context.bot.send_message(winner["id"], f"🥳 Mubarak ho! Aap jeet gaye ₹{final_win}!")
        except: pass

    win_msg += "💰 Sabhi winners ko paisa bhej diya gaya hai (10% Commission deducted)."
    await update.message.reply_text(win_msg, parse_mode='Markdown')
    
    # Reset game
    bets["A"], bets["B"] = [], []

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add_balance))
    app.add_handler(CommandHandler("result", result))
    app.add_handler(CallbackQueryHandler(handle_buttons))
    print("REVERSE LOGIC IS LIVE!")
    app.run_polling()

if __name__ == '__main__':
    main()
