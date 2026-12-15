from pyrogram import Client, filters
from config import OWNER_ID
from settings import settings

owner_only = filters.private & filters.user(OWNER_ID)


def _parse_id(message):
    """ID dari argumen, atau dari pengguna yang dibalas."""
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    if len(message.command) == 2 and message.command[1].lstrip("-").isdigit():
        return int(message.command[1])
    return None


@Client.on_message(owner_only & filters.command("settings"))
async def show_settings(client, message):
    await message.reply(
        f"Wajib masuk: {settings.force_sub or 'dinonaktifkan'}\n"
        f"Saluran DB: {settings.channel_id}\n"
        f"Admin: {len(settings.admins)}\n\n"
        "/admins, /addadmin, /deladmin\n"
        "/setforcesub , /setdbchannel "
    )


@Client.on_message(owner_only & filters.command("admins"))
async def list_admins(client, message):
    await message.reply("Admin:\n" + "\n".join(f"{a}" for a in sorted(settings.admins)))


@Client.on_message(owner_only & filters.command("addadmin"))
async def add_admin(client, message):
    uid = _parse_id(message)
    if uid is None:
        return await message.reply("Penggunaan: /addadmin  (atau balas pesan pengguna)")
    settings.add_admin(uid)
    await message.reply(f"Menambahkan admin {uid}")


@Client.on_message(owner_only & filters.command("deladmin"))
async def del_admin(client, message):
    uid = _parse_id(message)
    if uid is None:
        return await message.reply("Penggunaan: /deladmin  (atau balas pesan pengguna)")
    ok = settings.del_admin(uid)
    await message.reply(f"Menghapus {uid}" if ok else "Bukan admin, atau itu adalah pemilik (tidak dapat dihapus).")


@Client.on_message(owner_only & filters.command("setforcesub"))
async def set_forcesub(client, message):
    if len(message.command) != 2 or not message.command[1].lstrip("-").isdigit():
        return await message.reply("Penggunaan: /setforcesub  (0 = nonaktifkan)")
    cid = int(message.command[1])
    if cid == 0:
        settings.set_force_sub(0)
        client.invitelink = None
        return await message.reply("Wajib masuk dinonaktifkan.")
    try:
        chat = await client.get_chat(cid)
        link = chat.invite_link or await client.export_chat_invite_link(cid)
    except Exception as e:
        return await message.reply(
            f"Tidak dapat menggunakan saluran itu: {e}\n"
            "Pastikan bot adalah admin di sana dengan izin Undang Pengguna Melalui Tautan."
        )
    client.invitelink = link
    settings.set_force_sub(cid)
    await message.reply(f"Wajib masuk diatur ke {cid}")


@Client.on_message(owner_only & filters.command("setdbchannel"))
async def set_dbchannel(client, message):
    if len(message.command) != 2 or not message.command[1].lstrip("-").isdigit():
        return await message.reply("Penggunaan: /setdbchannel ")
    cid = int(message.command[1])
    try:
        chat = await client.get_chat(cid)
        test = await client.send_message(chat.id, "Pesan Uji Coba")
        await test.delete()
    except Exception as e:
        return await message.reply(f"Bot tidak dapat mengirim pesan di saluran itu: {e}")
    client.db_channel = chat
    settings.set_channel(cid)
    await message.reply(
        f"Saluran DB diatur ke {cid}.\n\n"
        "⚠️ Tautan yang dibuat sebelum perubahan ini akan berhenti berfungsi."
    )
