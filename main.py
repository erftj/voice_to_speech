import telebot
import subprocess
import wave
import json
from vosk import Model, KaldiRecognizer

TELE_TOKEN = "8362582325:AAEXKCjGyl6TetoklFQxFvOuhlq81CCbtPo"

bot = telebot.TeleBot(TELE_TOKEN)

# بارگذاری مدل فارسی
model = Model("vosk-model-small-fa-0.4")


def convert_ogg_to_wav(ogg_path, wav_path):
    # با ffmpeg ویس ogg رو به wav تبدیل می‌کنیم
    subprocess.run(["ffmpeg", "-i", ogg_path, wav_path, "-y"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def speech_to_text(wav_path):
    wf = wave.open(wav_path, "rb")
    rec = KaldiRecognizer(model, wf.getframerate())
    text_result = ""

    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            text_result += result.get("text", "") + " "

    result = json.loads(rec.FinalResult())
    text_result += result.get("text", "")
    return text_result.strip()


@bot.message_handler(commands=["start"])
def say_hello(message):
    bot.reply_to(message, text="سلام به ربات ما خوش امدید")


@bot.message_handler(commands=["help"])
def say_info(message):
    bot.reply_to(message, text="ربات ما برای تبدیل ویس به متن طراحی شده است\n"
                               "یک ویس برای شروع ارسال بکنید")


@bot.message_handler(content_types=['voice'])
def voice_handler(message):
    # دانلود ویس
    file_info = bot.get_file(message.voice.file_id)
    downloaded_file = bot.download_file(file_info.file_path)

    with open("voice.ogg", "wb") as f:
        f.write(downloaded_file)

    # تبدیل به wav
    convert_ogg_to_wav("voice.ogg", "voice.wav")

    # تبدیل گفتار به متن
    text = speech_to_text("voice.wav")

    # ارسال متن به کاربر
    bot.reply_to(message, text if text else "please send voice again")


print("started bot...")
bot.infinity_polling()
