import telebot
import random
from telebot import types

TOKEN = '8330483660:AAFoAezYRAVNya_R05ml8aYXYloHIBn_4dQ'
bot = telebot.TeleBot(TOKEN)

user_games = {}
MAX_ATTEMPTS = 5

def start_new_game(chat_id):
    number = random.randint(1, 100)
    user_games[chat_id] = {"number": number, "attempts": 0}

@bot.message_handler(commands=['start'])
def start(message):
    start_new_game(message.chat.id)
    mess = (
        f"🎯 Hello, <b>{message.from_user.first_name}</b>!\n"
        f"I guessed a number between 1 and 100.\n"
        f"You have {MAX_ATTEMPTS} attempts to guess. Good luck!"
    )
    bot.send_message(message.chat.id, mess, parse_mode='html')

@bot.message_handler(func=lambda m: m.chat.id in user_games)
def guess_number(message):
    game = user_games[message.chat.id]

    try:
        guess = int(message.text)
    except ValueError:
        bot.send_message(message.chat.id, "❌ Please write a number.")
        return

    game["attempts"] += 1

    if guess < game["number"]:
        bot.send_message(message.chat.id, "⬆️ My number is higher.")
    elif guess > game["number"]:
        bot.send_message(message.chat.id, "⬇️ My number is lower.")
    else:
        bot.send_message(message.chat.id, f"🎉 Hooray! You guessed {game['number']} in {game['attempts']} tries!")
        send_retry_button(message.chat.id)
        del user_games[message.chat.id]
        return

    if game["attempts"] >= MAX_ATTEMPTS:
        bot.send_message(message.chat.id, f"💀 You lost! My number was {game['number']}.")
        send_retry_button(message.chat.id)
        del user_games[message.chat.id]

def send_retry_button(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    btn = types.KeyboardButton("🔄 Play again")
    markup.add(btn)
    bot.send_message(chat_id, "Do you want to try again?", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "🔄 Play again")
def restart(message):
    start_new_game(message.chat.id)
    bot.send_message(
        message.chat.id,
        f"🎯 Let's start over! I thought of a number between 1 and 100.\n"
        f"You have {MAX_ATTEMPTS} attempts.\n"
        "Write your number:",
        reply_markup=types.ReplyKeyboardRemove()
    )

bot.polling(non_stop=True)