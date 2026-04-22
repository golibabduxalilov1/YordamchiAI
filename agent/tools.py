TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "send_telegram_message",
            "description": "Telegram orqali biror odamga xabar yuborish",
            "parameters": {
                "type": "object",
                "properties": {
                    "recipient_name": {
                        "type": "string",
                        "description": "Qabul qiluvchining ismi",
                    },
                    "message_text": {
                        "type": "string",
                        "description": "Yuborilnadigan xabar matni",
                    },
                    "send_as_voice": {
                        "type": "boolean",
                        "description": "Agar foydalanuvchi ovozli xabar yuborishni so'rasa true bo'ladi",
                        "default": False,
                    },
                },
                "required": ["recipient_name", "message_text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_telegram_chats",
            "description": "Telegram kontaktlar va chatlar ichidan ism bo'yicha qidirish",
            "parameters": {
                "type": "object",
                "properties": {
                    "recipient_name": {
                        "type": "string",
                        "description": "Qidiriladigan kontakt yoki chat nomi",
                    },
                },
                "required": ["recipient_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_calendar_event",
            "description": "Google Kalendariga yangi tadbir qo'shish",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Tadbir sarlavhasi",
                    },
                    "start_datetime": {
                        "type": "string",
                        "description": "Boshlanish vaqti ISO format: 2024-01-15T10:00:00",
                    },
                    "end_datetime": {
                        "type": "string",
                        "description": "Tugash vaqti ISO format: 2024-01-15T12:00:00",
                    },
                    "description": {
                        "type": "string",
                        "description": "Tadbir tavsifi (ixtiyoriy)",
                    },
                },
                "required": ["title", "start_datetime", "end_datetime"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_calendar_events",
            "description": "Google Kalendaridagi tadbirlarni ko'rish",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "Sana: bugun, ertaga yoki ISO format (2024-01-15)",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Ko'rsatiladigan tadbirlar soni",
                        "default": 5,
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_calendar_event",
            "description": "Google Kalendaridan tadbir o'chirish",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_title": {
                        "type": "string",
                        "description": "O'chiriladigan tadbir nomi",
                    },
                },
                "required": ["event_title"],
            },
        },
    },
]
