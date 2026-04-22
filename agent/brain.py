import json
from openai import APIStatusError
from config import settings
from agent.prompts import SYSTEM_PROMPT
from agent.tools import TOOLS
from services import calendar as cal_service
from services.openai_client import create_openai_client

client = create_openai_client()


async def process_message(user_text: str, telegram_ctrl) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]
    try:
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            max_tokens=500,
        )
    except APIStatusError as e:
        if e.status_code == 402:
            return (
                f"Tanlangan model uchun kredit yo'q: {settings.OPENAI_MODEL}. "
                "MegaLLM balansini tekshiring yoki OPENAI_MODEL qiymatini kredit bor modelga almashtiring."
            )
        raise
    assistant_msg = response.choices[0].message
    if not assistant_msg.tool_calls:
        return assistant_msg.content or "Javob shakllantira olmadim."

    messages.append(assistant_msg)
    tool_results = []
    for tool_call in assistant_msg.tool_calls:
        args = json.loads(tool_call.function.arguments)
        result = await _execute_tool(tool_call.function.name, args, telegram_ctrl)
        result_text = str(result)
        tool_results.append(result_text)
        messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result_text})

    try:
        followup = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=messages,
            max_tokens=500,
        )
    except APIStatusError as e:
        if e.status_code == 402:
            return (
                f"Tanlangan model uchun kredit yo'q: {settings.OPENAI_MODEL}. "
                "MegaLLM balansini tekshiring yoki OPENAI_MODEL qiymatini kredit bor modelga almashtiring."
            )
        raise
    content = followup.choices[0].message.content
    if content and content.strip():
        return content
    if tool_results:
        return "\n".join(result for result in tool_results if result.strip())
    return "Bajarildi."


async def _execute_tool(name: str, args: dict, telegram_ctrl) -> str:
    if name == "send_telegram_message":
        return await telegram_ctrl.send_message(
            args["recipient_name"],
            args["message_text"],
            args.get("send_as_voice", False),
        )
    if name == "search_telegram_chats":
        return await telegram_ctrl.search_chats(args["recipient_name"])
    if name == "add_calendar_event":
        return await cal_service.add_event(
            args["title"], args["start_datetime"], args["end_datetime"], args.get("description", "")
        )
    if name == "get_calendar_events":
        return await cal_service.get_events(args.get("date", "today"), args.get("limit", 5))
    if name == "delete_calendar_event":
        return await cal_service.delete_event(args["event_title"])
    return "Noma'lum tool"
