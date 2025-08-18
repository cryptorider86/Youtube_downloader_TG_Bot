import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv
from core.downloader import DownloadTask
import yt_dlp
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Загружаем токен из .env
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Команда /start
@dp.message(Command("start"))
async def start_command(message: types.Message):
    await message.answer("Привет! Я бот для загрузки видео и аудио с YouTube. Отправь мне ссылку на видео, и я скачаю его для тебя! 🎥\n"
                         "Пример: https://www.youtube.com/watch?v=example\n"
                         "Для аудио добавь 'audio' после ссылки, например: https://www.youtube.com/watch?v=example audio")

# Обработка сообщений со ссылками
@dp.message()
async def handle_url(message: types.Message):
    parts = message.text.split()
    url = parts[0]
    audio_only = len(parts) > 1 and parts[1].lower() == "audio"
    output_format = "mp3" if audio_only else "mp4"
    
    # Папка для загрузки
    download_folder = "/tmp/downloads"
    os.makedirs(download_folder, exist_ok=True)

    # Создаём задачу загрузки
    task = DownloadTask(
        url=url,
        resolution="720p",  # Можно сделать выбор разрешения позже
        folder=download_folder,
        proxy="",  # Можно добавить прокси через профиль
        audio_only=audio_only,
        playlist=False,
        subtitles=False,
        output_format=output_format
    )

    # Настройка yt_dlp
    ydl_opts = {
        "outtmpl": os.path.join(task.folder, "%(title)s.%(ext)s"),
        "noplaylist": not task.playlist,
        "retries": 10,
        "fragment_retries": 10,
        "retry_sleep_functions": lambda retries: 5,
        "ignoreerrors": True,
        "proxy": task.proxy if task.proxy else None,
        "socket_timeout": 10
    }
    if task.audio_only:
        ydl_opts["final_ext"] = "mp3"
        ydl_opts["format"] = "ba/b"
        ydl_opts["postprocessors"] = [{"key": "FFmpegExtractAudio", "nopostoverwrites": False, "preferredcodec": "mp3", "preferredquality": "0"}]
    else:
        if task.output_format.lower() == "mp4":
            ydl_opts["format_sort"] = ["ext"]
        else:
            ydl_opts["format"] = "bv*+ba/b"
            ydl_opts["merge_output_format"] = task.output_format
    if task.subtitles:
        ydl_opts["writesubtitles"] = True
        ydl_opts["allsubtitles"] = True

    # Загружаем файл
    try:
        await message.answer("Начинаю загрузку...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(task.url, download=True)
            filename = ydl.prepare_filename(info)
        
        # Отправляем файл в Telegram
        with open(filename, "rb") as file:
            await message.answer_document(document=types.InputFile(file, filename=os.path.basename(filename)))
        await message.answer("Загрузка завершена! 🎉")
        
        # Удаляем файл после отправки
        os.remove(filename)
    except Exception as e:
        await message.answer(f"Ошибка при загрузке: {str(e)}")
        logger.error(f"Download error for {url}: {str(e)}")

# Запуск бота
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())