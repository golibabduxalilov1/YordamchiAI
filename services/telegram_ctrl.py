import logging
import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from io import BytesIO

from telethon import TelegramClient
from telethon import utils as tg_utils
from telethon.tl.functions.contacts import GetContactsRequest, SearchRequest
from config import settings
from services.tts import synthesize_speech

logger = logging.getLogger(__name__)


@dataclass
class TelegramTarget:
    entity: object
    name: str
    score: int


class TelegramController:
    def __init__(self):
        self.client = TelegramClient(
            settings.TELEGRAM_SESSION,
            settings.TELEGRAM_API_ID,
            settings.TELEGRAM_API_HASH,
        )

    async def start(self):
        await self.client.start(phone=settings.TELEGRAM_PHONE)

    async def stop(self):
        await self.client.disconnect()

    async def send_message(self, recipient_name: str, text: str, send_as_voice: bool = False) -> str:
        try:
            target, alternatives = await self._find_contact(recipient_name)
            if not target:
                return f"'{recipient_name}' topilmadi"

            if alternatives:
                names = ", ".join(alternatives[:5])
                return f"Bir nechta o'xshash chat topildi: {names}. Qaysi biriga yuborishni aniqlashtiring."

            if send_as_voice:
                audio = await synthesize_speech(text)
                if not audio:
                    return "Ovozli xabar yaratilmadi, xabar yuborilmadi."
                voice_file = BytesIO(audio)
                voice_file.name = "message.ogg"
                await self.client.send_file(target.entity, voice_file, voice_note=True)
                return f"Ovozli xabar '{target.name}' ga yuborildi"

            await self.client.send_message(target.entity, text)
            return f"Xabar '{target.name}' ga yuborildi"
        except Exception as e:
            logger.exception("Failed to send Telegram message to %s", recipient_name)
            return f"Xabar yuborishda xato: {str(e)}"

    async def _find_contact(self, name: str):
        query = self._normalize_query(name)
        candidates = await self._collect_candidates(name)
        matches = sorted(
            (target for target in candidates if target.score >= 58),
            key=lambda target: target.score,
            reverse=True,
        )

        if not matches:
            logger.info("No Telegram target found for query=%s normalized=%s", name, query)
            return None, []

        top = matches[0]
        alternatives = [match.name for match in matches[1:] if top.score - match.score <= 7]
        return top, alternatives

    async def search_chats(self, name: str, limit: int = 10) -> str:
        candidates = await self._collect_candidates(name)
        matches = sorted(
            (target for target in candidates if target.score >= 45),
            key=lambda target: target.score,
            reverse=True,
        )[:limit]
        if not matches:
            return f"'{name}' bo'yicha chat yoki kontakt topilmadi"
        return "\n".join(f"- {match.name}" for match in matches)

    async def _collect_candidates(self, name: str) -> list[TelegramTarget]:
        seen: set[int] = set()
        candidates: list[TelegramTarget] = []

        async def add_entity(entity, fallback_name: str | None = None):
            if not entity:
                return
            try:
                peer_id = tg_utils.get_peer_id(entity)
            except Exception:
                peer_id = id(entity)
            if peer_id in seen:
                return
            seen.add(peer_id)

            display_name = self._entity_display_name(entity, fallback_name)
            score = self._score_match(name, display_name, entity)
            candidates.append(TelegramTarget(entity=entity, name=display_name, score=score))

        try:
            contacts = await self.client(GetContactsRequest(hash=0))
            for user in contacts.users:
                await add_entity(user)
        except Exception:
            logger.exception("Failed to load Telegram contacts")

        dialogs = await self.client.get_dialogs(limit=None)
        for dialog in dialogs:
            await add_entity(dialog.entity, dialog.name)

        try:
            result = await self.client(SearchRequest(q=name, limit=5))
            for user in result.users:
                await add_entity(user)
            for chat in result.chats:
                await add_entity(chat)
        except Exception:
            logger.exception("Failed to search Telegram contact: %s", name)

        return candidates

    @staticmethod
    def _entity_display_name(entity, fallback_name: str | None = None) -> str:
        if fallback_name:
            return fallback_name
        first_name = getattr(entity, "first_name", "") or ""
        last_name = getattr(entity, "last_name", "") or ""
        title = getattr(entity, "title", "") or ""
        username = getattr(entity, "username", "") or ""
        full_name = " ".join(part for part in [first_name, last_name] if part).strip()
        return full_name or title or username or "Nomsiz chat"

    @classmethod
    def _score_match(cls, query: str, display_name: str, entity) -> int:
        normalized_query = cls._normalize_query(query)
        searchable_parts = [
            display_name,
            getattr(entity, "username", "") or "",
            getattr(entity, "phone", "") or "",
        ]
        normalized_names = [cls._normalize_text(part) for part in searchable_parts if part]
        if not normalized_query or not normalized_names:
            return 0

        best = 0
        for normalized_name in normalized_names:
            if normalized_query == normalized_name:
                best = max(best, 100)
            elif normalized_name.startswith(normalized_query):
                best = max(best, 92)
            elif normalized_query in normalized_name:
                best = max(best, 84)
            elif any(token.startswith(normalized_query) for token in normalized_name.split()):
                best = max(best, 78)
            else:
                best = max(best, int(SequenceMatcher(None, normalized_query, normalized_name).ratio() * 70))
        return best

    @classmethod
    def _normalize_query(cls, value: str) -> str:
        normalized = cls._normalize_text(value)
        words = []
        honorifics = {
            "aka",
            "akaga",
            "akani",
            "opa",
            "opaga",
            "opani",
            "uka",
            "ukaga",
            "singil",
            "singilga",
            "domla",
            "ustoz",
        }
        for word in normalized.split():
            if word not in honorifics:
                words.append(word)
        return " ".join(words) or normalized

    @staticmethod
    def _normalize_text(value: str) -> str:
        value = value.lower().replace("'", "").replace("`", "")
        value = re.sub(r"[^\w\s]+", " ", value, flags=re.UNICODE)
        value = value.replace("_", " ")
        return re.sub(r"\s+", " ", value).strip()
