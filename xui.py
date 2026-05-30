import json
import os
import asyncio

try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

from pyrogram import Client, filters

api_id = 23797809          
api_hash = "b06c3efcc0c022d31054bab5a280f46a"

CONFIG_FILE = "config.json"

# ---------- работа с конфигом ----------
def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            try:
                cfg = json.load(f)
                if "keywords" not in cfg:
                    cfg["keywords"] = []
                return cfg
            except Exception:
                pass
    return {"groups": [], "ids": [], "queue": [], "keywords": []}

def save_config(cfg):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

config = load_config()

app = Client("my_account", api_id=api_id, api_hash=api_hash)

# ---------- /addgroup ----------
@app.on_message(filters.me & filters.command("addgroup", prefixes="/"))
async def add_group(client, message):
    gid = message.chat.id
    if gid not in config["groups"]:
        config["groups"].append(gid)
        save_config(config)
        await message.edit_text(f"✅ <b>Группа успешно добавлена в список:</b>\n🌐 ID: <code>{gid}</code>")
    else:
        await message.edit_text("⚠️ <b>Эта группа уже находится в списке отслеживания!</b>")

# ---------- /delgroup ----------
@app.on_message(filters.me & filters.command("delgroup", prefixes="/"))
async def delete_group(client, message):
    if len(message.command) > 1:
        try:
            gid = int(message.command)
        except ValueError:
            await message.edit_text("❌ <b>Некорректный ID группы. Вводите только цифры!</b>")
            return
    else:
        gid = message.chat.id

    if gid in config["groups"]:
        config["groups"].remove(gid)
        save_config(config)
        await message.edit_text(f"🗑️ <b>Группа удалена из списка:</b>\n🌐 ID: <code>{gid}</code>")
    else:
        await message.edit_text("🤷‍♂️ <b>Этой группы не было в списке отслеживания.</b>")

# ---------- /addid (ИСПРАВЛЕНО: берем первый элемент списка) ----------
@app.on_message(filters.me & filters.command("addid", prefixes="/"))
async def add_id(client, message):
    if len(message.command) < 2:
        await message.edit_text("ℹ️ <b>Напишите ID через пробел:</b>\n<code>/addid 123456789</code>")
        return

    try:
        # message.command[1] берет именно строку с цифрами из списка аргументов
        target = int(message.command[1])
    except ValueError:
        await message.edit_text("❌ <b>Некорректный ID цели. Должны быть только цифры!</b>")
        return

    if target not in config["ids"]:
        config["ids"].append(target)
        save_config(config)
        await message.edit_text(f"🎯 <b>ID успешно добавлен:</b>\n👤 ID: <code>{target}</code>")
    else:
        await message.edit_text("⚠️ <b>Этот пользователь уже находится в списке целей!</b>")

# ---------- /idremove (ИСПРАВЛЕНО: берем первый элемент списка) ----------
@app.on_message(filters.me & filters.command("idremove", prefixes="/"))
async def remove_id(client, message):
    if len(message.command) < 2:
        await message.edit_text("ℹ️ <b>Напишите ID через пробел:</b>\n<code>/idremove 123456789</code>")
        return

    try:
        target = int(message.command[1])
    except ValueError:
        await message.edit_text("❌ <b>Некорректный ID. Должны быть только цифры!</b>")
        return

    if target in config["ids"]:
        config["ids"].remove(target)
        save_config(config)
        await message.edit_text(f"🗑️ <b>ID успешно удален из списка:</b>\n👤 ID: <code>{target}</code>")
    else:
        await message.edit_text("🤷‍♂️ <b>Этого ID не было в списке ваших целей.</b>")

# ---------- /addword (ИСПРАВЛЕНО ЧЕРЕЗ COMMAND) ----------
@app.on_message(filters.me & filters.command("addword", prefixes="/"))
async def add_word(client, message):
    if len(message.command) < 2:
        await message.edit_text("ℹ️ <b>Укажите ключевое слово:</b>\n<code>/addword сыр</code>")
        return
    
    # message.command[1] берет ПЕРВОЕ слово после команды автоматически
    word = message.command[1].strip().lower()
    
    if word not in config["keywords"]:
        config["keywords"].append(word)
        save_config(config)
        await message.edit_text(f"🔑 <b>Ключевое слово добавлено:</b> <code>{word}</code>")
    else:
        await message.edit_text(f"⚠️ <b>Это ключевое слово уже отслеживается!</b>")
    
    word = message.text.split(None, 1).strip().lower()
    if word not in config["keywords"]:
        config["keywords"].append(word)
        save_config(config)
        await message.edit_text(f"🔑 <b>Ключевое слово добавлено:</b> <code>{word}</code>")
    else:
        await message.edit_text("⚠️ <b>Это ключевое слово уже отслеживается!</b>")

# ---------- /clearwords ----------
@app.on_message(filters.me & filters.command("clearwords", prefixes="/"))
async def clear_words(client, message):
    config["keywords"].clear()
    save_config(config)
    await message.edit_text("🧹 <b>Список ключевых слов полностью очищен!</b>")

# ---------- /addnum (ИСПРАВЛЕННЫЙ ВАРИАНТ) ----------
@app.on_message(filters.me & filters.command("addnum", prefixes="/"))
async def add_num(client, message):
    if len(message.command) < 2:
        await message.edit_text("ℹ️ <b>Напишите текст ответа (можно несколько строк через Shift+Enter):</b>\n<code>/addnum Текст</code>")
        return
    
    # Разделяем команду и текст (берём только текст после команды — индекс [1])
    full_text = message.text.split(None, 1)[1]
    
    # Теперь спокойно делим чистый текст на строки
    raw_lines = full_text.split("\n")
    new_messages = [line.strip() for line in raw_lines if line.strip()]
    
    if not new_messages:
        await message.edit_text("❌ <b>Ошибка: отправлены пустые строки!</b>")
        return

    config["queue"].extend(new_messages)
    save_config(config)
    
    await message.edit_text(
        f"📥 <b>Номер успешно добавлены!</b>\n"
        f"➕ Добавлено строк: <code>{len(new_messages)}</code>\n"
        f"📦 Всего в очереди: <code>{len(config['queue'])}</code>"
    )


# ---------- /o ----------
@app.on_message(filters.me & filters.command("o", prefixes="/"))
async def return_to_queue(client, message):
    target_text = ""
    
    if message.reply_to_message and message.reply_to_message.text:
        target_text = message.reply_to_message.text.strip()
    elif len(message.command) > 1:
        target_text = message.text.split(None, 1).strip()
        
    if not target_text:
        await message.edit_text("ℹ️ <b>Напишите текст после команды или ответьте на нужное сообщение:</b>\n<code>/o Текст</code>")
        return

    config["queue"].insert(0, target_text)
    save_config(config)
    
    await message.edit_text(
        f"↩️ <b>Сообщение возвращено в НАЧАЛО очереди (приоритет):</b>\n"
        f"📝 Текст: <code>{target_text}</code>\n"
        f"📦 Всего в очереди: <code>{len(config['queue'])}</code>"
    )

# ---------- /delnum ----------
@app.on_message(filters.me & filters.command("delnum", prefixes="/"))
async def delete_num(client, message):
    if not config["queue"]:
        await message.edit_text("🤷‍♂️ <b>Очередь номеров и так пуста.</b>")
        return

    if message.reply_to_message and message.reply_to_message.text:
        target_text = message.reply_to_message.text.strip()
        if target_text in config["queue"]:
            config["queue"].remove(target_text)
            save_config(config)
            await message.edit_text(f"🗑️ <b>Номер удален из очереди по совпадению текста:</b>\n<code>{target_text}</code>")
        else:
            await message.edit_text("⚠️ <b>Такого номера нет в текущей очереди.</b>")
        return

    if len(message.command) < 2:
        await message.edit_text("ℹ️ <b>Укажите номер строки из /listnum или точный текст:</b>\n<code>/delnum 2</code>")
        return

    argument = message.text.split(None, 1).strip()

    if argument.isdigit():
        index = int(argument) - 1
        if 0 <= index < len(config["queue"]):
            removed_text = config["queue"].pop(index)
            save_config(config)
            await message.edit_text(f"🗑️ <b>Удален номер №{argument}:</b>\n<code>{removed_text}</code>")
        else:
            await message.edit_text(f"❌ <b>Ошибочный номер строки! Всего номеров в списке: {len(config['queue'])}</b>")
        return

    if argument in config["queue"]:
        config["queue"].remove(argument)
        save_config(config)
        await message.edit_text(f"🗑️ <b>Номер удален из очереди:</b>\n<code>{argument}</code>")
    else:
        await message.edit_text("⚠️ <b>Такого номера нет в текущей очереди.</b>")

# ---------- вспомогательные команды ----------
@app.on_message(filters.me & filters.command("listnum", prefixes="/"))
async def list_num(client, message):
    if not config["queue"]:
        await message.edit_text("📦 <b>Очередь номеров сейчас пуста.</b>")
        return
    txt = "\n".join(f"<b>{i+1}.</b> <code>{m}</code>" for i, m in enumerate(config["queue"]))
    await message.edit_text(f"📋 <b>Текущая очередь номеров:</b>\n\n{txt}")

@app.on_message(filters.me & filters.command("clearnum", prefixes="/"))
async def clear_num(client, message):
    config["queue"].clear()
    save_config(config)
    await message.edit_text("🧹 <b>Очередь номеров полностью очищена!</b>")

# ---------- /ping (проверка скорости работы бота) ----------
@app.on_message(filters.me & filters.command("ping", prefixes="/"))
async def ping_pong(client, message):
    import time
    
    # Засекаем время до отправки
    start_time = time.perf_counter()
    
    # Отправляем тестовое сообщение
    msg = await message.edit_text("⏳ <b>Понг...</b>")
    
    # Считаем разницу во времени
    end_time = time.perf_counter()
    ping = (end_time - start_time) * 1000
    
    # Обновляем сообщение с точным результатом
    await msg.edit_text(f"🏓 <b>Понг!</b>\n⚡ Скорость ответа: <code>{ping:.2f} мс</code>")


@app.on_message(filters.me & filters.command("status", prefixes="/"))
async def status(client, message):
    groups_formatted = ", ".join(f"<code>{g}</code>" for g in config['groups']) if config['groups'] else "Нет"
    ids_formatted = ", ".join(f"<code>{i}</code>" for i in config['ids']) if config['ids'] else "Нет"
    words_formatted = ", ".join(f"<code>{w}</code>" for w in config['keywords']) if config['keywords'] else "Нет"
    
    await message.edit_text(
        f"📊 <b>ТЕКУЩИЙ СТАТУС:</b>\n\n"
        f"🌐 <b>Группы:</b> {groups_formatted}\n"
        f"🎯 <b>Офисники (ID):</b> {ids_formatted}\n"
        f"🔑 <b>Ключевые слова:</b> {words_formatted}\n"
        f"📦 <b>В очереди номеров:</b> <code>{len(config['queue'])}</code>"
    )

# ---------- основная логика снайпа ----------
@app.on_message(group=1)
async def sniper(client, message):
    if message.chat.id not in config["groups"]:
        return

    sender_id = None
    if message.from_user:
        sender_id = message.from_user.id
    elif message.sender_chat:
        sender_id = message.sender_chat.id

    if sender_id not in config["ids"]:
        return
    if not config["queue"]:
        return
    if not message.text:
        return

    # Переводим текст сообщения цели в нижний регистр для точного поиска
    msg_text_lower = message.text.strip().lower()

    if config["keywords"]:
        # Проверяем строгое соответствие: текст сообщения цели должен быть РАВЕН ключевому слову
        has_keyword = any(word == msg_text_lower for word in config["keywords"])
        if not has_keyword:
            return

    raw_item = config["queue"].pop(0)
    save_config(config)

    if isinstance(raw_item, list):
        text = str(raw_item) if raw_item else ""
    else:
        text = str(raw_item)

    if not text:
        return

    sent_msg = None
    try:
        sent_msg = await message.reply_text(text, quote=True)
    except Exception as e:
        print(f"Ошибка ответа в группу: {e}")

    try:
        if sent_msg:
            clean_chat_id = str(message.chat.id).replace("-100", "")
            msg_link = f"https://t.me{clean_chat_id}/{sent_msg.id}"
        else:
            msg_link = "Сообщение не было отправлено"

        await client.send_message(
            chat_id="me",
            text=(
                f"⚡ <b>[Номер отправлен]</b> ⚡\n\n"
                f"👥 <b>Группа:</b> <i>{message.chat.title}</i>\n"
                f"👤 <b>Отправитель ID:</b> <code>{sender_id}</code>\n"
                f"🔥 <b>Ваш номер:</b> <code>{text}</code>\n\n"
                f"🔗 <b>Ссылка на сообщение:</b> <a href='{msg_link}'>Перейти к ответу</a>"
            ),
            disable_web_page_preview=True
        )
    except Exception as e:
        print(f"Критическая ошибка отправки в Избранное: {e}")



# --- ЭТИ СТРОКИ ДОЛЖНЫ СТОЯТЬ БЕЗ ОТСТУПОВ В САМОМ КОНЦЕ ФАЙЛА ---
print("Скрипт запущен...")
app.run()
