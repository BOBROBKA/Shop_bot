import telebot
import sqlite3

bot = telebot.TeleBot(token='8528187292:AAE7W2OZAzzAlOV-nglrz9tcTDtRk3DvPho')
name = ''

@bot.message_handler(commands=['start'])
def start_bot(message):
    connection = sqlite3.connect('favtobot.sql')

    cursor = connection.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS users (id int auto_increment primary key, username varchar(50), password varchar(50))')
    connection.commit()

    cursor.close()
    connection.close()

    bot.send_message(message.chat.id, 'Ты кто такоё, ёпта')
    bot.register_next_step_handler(message, set_user_name)

def set_user_name(message):
    global name
    name = message.text.strip()
    bot.send_message(message.chat.id, 'Пароль на базу')
    bot.register_next_step_handler(message, set_password)

def set_password(message):
    password = message.text.strip()

    connection = sqlite3.connect('favtobot.sql')
    cursor = connection.cursor()

    cursor.execute('INSERT INTO users (username, password) VALUES ("%s","%s")' % (name, password))
    connection.commit()

    cursor.close()
    connection.close()

    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(telebot.types.InlineKeyboardButton('Познакомиться  ребятами со двора', callback_data='show_users_list'))
    bot.send_message(message.chat.id,'Ты зареган, братик хахахахаха', reply_markup=markup)
@bot.callback_query_handler(func=lambda call: True)
def show_users_list(call):
    connection = sqlite3.connect('favtobot.sql')
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    cursor.close()
    connection.close()

    info = ''
    for item in users:
        info += f'Имя: {item[1]}, пароль: {item[2]}\n'

    bot.send_message(call.message.chat.id, info)
bot.polling(none_stop=True)

