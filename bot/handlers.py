import logging

from aiogram import Router, Bot, F
from aiogram.types import BufferedInputFile, ErrorEvent, Message
from agent.brain import process_message
from services.stt import transcribe_audio
from services.tts import synthesize_speech
from services.telegram_ctrl import TelegramController

router = Router()
logger = logging.getLogger(__name__)


@router.message(F.text)
async def handle_text(message: Message, bot: Bot, telegram_ctrl: TelegramController):
    try:
        response = await process_message(message.text, telegram_ctrl)
        if not response or not response.strip():
            response = "Javob shakllantira olmadim."
        await message.answer(response)
        audio = await synthesize_speech(response)
        if audio:
            await bot.send_voice(message.chat.id, BufferedInputFile(audio, "response.ogg"))
    except Exception as e:
        logger.exception("Text message handling failed")
        await message.answer(f"Xato: {str(e)}")


@router.message(F.voice)
async def handle_voice(message: Message, bot: Bot, telegram_ctrl: TelegramController):
    try:
        file = await bot.get_file(message.voice.file_id)
        file_bytes = await bot.download_file(file.file_path)
        text = await transcribe_audio(file_bytes.read())
        response = await process_message(text, telegram_ctrl)
        if not response or not response.strip():
            response = "Javob shakllantira olmadim."
        await message.answer(response)
        audio = await synthesize_speech(response)
        if audio:
            await bot.send_voice(message.chat.id, BufferedInputFile(audio, "response.ogg"))
    except Exception as e:
        logger.exception("Voice message handling failed")
        await message.answer(f"Xato: {str(e)}")


@router.errors()
async def handle_update_error(event: ErrorEvent):
    logger.exception("Unhandled update error", exc_info=event.exception)
