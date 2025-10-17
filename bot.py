import telebot
import logging
import time
from datetime import datetime, timedelta
import threading

# Настройка логирования
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Получаем токен из переменных окружения (для Railway)
import os
BOT_TOKEN = os.environ.get('BOT_TOKEN', '8272977622:AAHdyUzzZD1auhTqwJzlJrRQt_mnex_uqkM')  # ⬅️ ЗАМЕНИТЕ НА РЕАЛЬНЫЙ ТОКЕН

bot = telebot.TeleBot(BOT_TOKEN)

# Хранилище напоминаний (временное)
user_reminders = {}

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    logger.info(f"Пользователь {user_name} (ID: {user_id}) запустил бота")
    
    welcome_text = f"""
💊 Привет, {user_name}! Я бот для напоминаний о таблетках!

📋 Доступные команды:
/remind - установить напоминание
/mylist - мои напоминания
/help - помощь

⚡ Бот работает 24/7 на сервере!
    """
    bot.reply_to(message, welcome_text)

@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = """
💊 Помощь по командам:

/start - начать работу
/remind - установить напоминание (через 2 минуты для теста)
/mylist - посмотреть мои напоминания

📝 Пример: отправьте /remind чтобы получить тестовое напоминание через 2 минуты
    """
    bot.reply_to(message, help_text)

@bot.message_handler(commands=['remind'])
def set_reminder(message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    logger.info(f"Пользователь {user_name} устанавливает напоминание")
    
    # Создаем напоминание через 2 минуты (для теста)
    reminder_time = datetime.now() + timedelta(minutes=2)
    
    if user_id not in user_reminders:
        user_reminders[user_id] = []
    
    user_reminders[user_id].append({
        'time': reminder_time,
        'text': '💊 Время принять таблетки!'
    })
    
    bot.reply_to(message, f"✅ Напоминание установлено! Напомню через 2 минуты в {reminder_time.strftime('%H:%M')}")

@bot.message_handler(commands=['mylist'])
def show_reminders(message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    if user_id in user_reminders and user_reminders[user_id]:
        reminders_list = "\n".join([
            f"⏰ {rem['time'].strftime('%H:%M')} - {rem['text']}" 
            for rem in user_reminders[user_id]
        ])
        text = f"📋 Ваши напоминания:\n{reminders_list}"
    else:
        text = "📭 У вас пока нет активных напоминаний\nИспользуйте /remind чтобы добавить"
    
    bot.reply_to(message, text)

@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    text = message.text
    
    logger.info(f"Сообщение от {user_name}: {text}")
    
    # Простой эхо-ответ
    bot.reply_to(message, f"💬 Получил ваше сообщение: '{text}'\nИспользуйте команды из /help")

# Функция для проверки напоминаний
def check_reminders():
    while True:
        try:
            current_time = datetime.now()
            for user_id, reminders in user_reminders.items():
                for reminder in reminders[:]:  # Копируем список для безопасного удаления
                    if current_time >= reminder['time']:
                        try:
                            bot.send_message(user_id, f"🔔 {reminder['text']}")
                            reminders.remove(reminder)
                            logger.info(f"Отправлено напоминание пользователю {user_id}")
                        except Exception as e:
                            logger.error(f"Ошибка отправки напоминания: {e}")
            time.sleep(30)  # Проверяем каждые 30 секунд
        except Exception as e:
            logger.error(f"Ошибка в check_reminders: {e}")
            time.sleep(60)

# Запуск фоновой проверки напоминаний
reminder_thread = threading.Thread(target=check_reminders)
reminder_thread.daemon = True
reminder_thread.start()

# Запуск бота
if __name__ == "__main__":
    logger.info("💊 Бот для напоминаний о таблетках запущен!")
    print("🚀 Бот успешно запущен и работает на Railway!")
    
    try:
        bot.polling(none_stop=True, interval=1)
    except Exception as e:
        logger.error(f"Ошибка запуска бота: {e}")