# Базовый образ с Python 3.13
FROM python:3.13

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем зависимости системы
RUN apt-get update && apt-get install -y ffmpeg && apt-get clean

# Копируем файлы проекта
COPY core/ core/
COPY bot.py .
COPY .env .

# Обновляем pip и устанавливаем зависимости
RUN pip install --upgrade pip
RUN pip install --no-cache-dir aiogram==3.3.0 yt-dlp python-dotenv==1.0.1 PyQt5==5.15.10

# Запускаем бота
CMD ["python", "bot.py"]
