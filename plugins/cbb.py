#(©)Codexbotz

from pyrogram import __version__
from bot import Bot
from config import OWNER_ID
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

@Bot.on_callback_query()
async def cb_handler(client: Bot, query: CallbackQuery):
    data = query.data
    if data == "about":
        about_text = (
            f"○ Creator : This Person\n"
            f"○ Language : Python3\n"
            f"○ Library : Pyrogram asyncio {__version__}\n"
            f"○ Source Code : Click here\n"
            f"○ Channel : @CodeXBotz\n"
            f"○ Support Group : @CodeXBotzSupport"
        )
        await query.message.edit_text(
            text = about_text,
            disable_web_page_preview = True,
            reply_markup = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton("🔒 Close", callback_data = "close")
                    ]
                ]
            )
        )
    elif data == "close":
        await query.message.delete()
        try:
            await query.message.reply_to_message.delete()
        except:
            pass
