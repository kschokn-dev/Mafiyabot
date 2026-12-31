import asyncio, sqlite3, random, os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command, CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(TOKEN)
dp = Dispatcher()

db = sqlite3.connect("myth.db")
db.row_factory = sqlite3.Row
cur = db.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, username TEXT, name TEXT,
    dollar INTEGER DEFAULT 0, olmos INTEGER DEFAULT 0, coin INTEGER DEFAULT 0,
    galaba INTEGER DEFAULT 0, oyin INTEGER DEFAULT 0,
    banned INTEGER DEFAULT 0, referrer INTEGER, ref_count INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS user_roles(
    user_id INTEGER, role TEXT, count INTEGER DEFAULT 0,
    PRIMARY KEY(user_id, role)
);
CREATE TABLE IF NOT EXISTS roles(
    key TEXT PRIMARY KEY, name TEXT, team TEXT,
    price_olmos INTEGER DEFAULT 0, price_coin INTEGER DEFAULT 0,
    action_text TEXT DEFAULT '', max_count INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS groups(id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE IF NOT EXISTS bonuses(
    code TEXT PRIMARY KEY, olmos INTEGER DEFAULT 0,
    coin INTEGER DEFAULT 0, role TEXT, uses INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS bonus_used(code TEXT, user_id INTEGER, PRIMARY KEY(code,user_id));
""")
db.commit()

for k, v in {
    "majburiy_obuna": "0", "obuna_kanal": "",
    "stars_narx": "10", "olmos_coin": "100",
    "ref_olmos": "1", "ref_coin": "0", "ref_role": "",
}.items():
    cur.execute("INSERT OR IGNORE INTO settings VALUES(?,?)", (k, v))
db.commit()

def get_setting(k):
    r = cur.execute("SELECT value FROM settings WHERE key=?", (k,)).fetchone()
    return r["value"] if r else ""

def set_setting(k, v):
    cur.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (k, str(v)))
    db.commit()

def get_user(uid, username="", name=""):
    cur.execute("INSERT OR IGNORE INTO users(id,username,name) VALUES(?,?,?)",
                (uid, username, name))
    cur.execute("UPDATE users SET username=?, name=? WHERE id=?", (username, name, uid))
    db.commit()
    return cur.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()

def find_user(username):
    return cur.execute("SELECT * FROM users WHERE lower(username)=lower(?)",
                       (username.lstrip("@"),)).fetchone()

def add_money(uid, field, amount):
    cur.execute(f"UPDATE users SET {field}={field}+? WHERE id=?", (amount, uid))
    db.commit()

def add_role(uid, role, count=1):
    cur.execute("""INSERT INTO user_roles VALUES(?,?,?)
        ON CONFLICT(user_id,role) DO UPDATE SET count=count+?""",
        (uid, role, count, count))
    db.commit()

def use_role(uid, role):
    # faqat o'sha rolning o'zi berilgandagina chaqiriladi
    cur.execute("UPDATE user_roles SET count=count-1 WHERE user_id=? AND role=? AND count>0",
                (uid, role))
    db.commit()
    return cur.rowcount > 0

def my_roles(uid):
    return cur.execute("SELECT * FROM user_roles WHERE user_id=? AND count>0",
                       (uid,)).fetchall()

def is_admin(uid):
    return uid == ADMIN_ID

@dp.message(CommandStart())
async def start_cmd(m: Message):
    u = get_user(m.from_user.id, m.from_user.username or "", m.from_user.full_name)
    if u["banned"]:
        return await m.answer("🚫 Sen botdan banlangansan.")

    parts = m.text.split()
    if len(parts) > 1 and parts[1].isdigit():
        ref_id = int(parts[1])
        if ref_id != m.from_user.id and not u["referrer"]:
            cur.execute("UPDATE users SET referrer=? WHERE id=?", (ref_id, m.from_user.id))
            cur.execute("UPDATE users SET ref_count=ref_count+1 WHERE id=?", (ref_id,))
            db.commit()
            add_money(ref_id, "olmos", int(get_setting("ref_olmos") or 0))
            add_money(ref_id, "coin", int(get_setting("ref_coin") or 0))
            if get_setting("ref_role"):
                add_role(ref_id, get_setting("ref_role"))

    await m.answer(
        f"👋 Salom, {m.from_user.full_name}!\n\n"
        f"🤵🏼 Mafia botiga xush kelibsan.\n"
        f"👤 Profil: /profile\n"
        f"🔗 Referal havolang:\nhttps://t.me/{(await bot.me()).username}?start={m.from_user.id}"
    )

@dp.message(Command("profile"))
async def profile_cmd(m: Message):
    u = get_user(m.from_user.id, m.from_user.username or "", m.from_user.full_name)
    roles = my_roles(m.from_user.id)
    roles_text = "\n".join(f"• {r['role']}: {r['count']} ta" for r in roles) or "Yo'q"
    await m.answer(
        f"👤 <b>{u['name']}</b>\n"
        f"🆔 ID: <code>{u['id']}</code>\n\n"
        f"💵 Dollar: {u['dollar']}\n"
        f"💎 Olmos: {u['olmos']}\n"
        f"🪙 Coin: {u['coin']}\n\n"
        f"🎮 O'yinlar: {u['oyin']}\n"
        f"🏆 G'alabalar: {u['galaba']}\n"
        f"👥 Referallar: {u['ref_count']}\n\n"
        f"🎭 Rollarim:\n{roles_text}",
        parse_mode="HTML"
    )
    class AdminState(StatesGroup):
        waiting = State()

def admin_kb():
    obuna = "✅ Yoqilgan" if get_setting("majburiy_obuna") == "1" else "❌ O'chirilgan"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚫 Ban", callback_data="adm:ban"),
         InlineKeyboardButton(text="✅ Unban", callback_data="adm:unban")],
        [InlineKeyboardButton(text="➕ Pul berish", callback_data="adm:add"),
         InlineKeyboardButton(text="➖ Pul olish", callback_data="adm:sub")],
        [InlineKeyboardButton(text="🎭 Rol berish", callback_data="adm:addrole"),
         InlineKeyboardButton(text="🎭 Rol olish", callback_data="adm:subrole")],
        [InlineKeyboardButton(text=f"📢 Majburiy obuna: {obuna}", callback_data="adm:subtoggle")],
        [InlineKeyboardButton(text="📢 Kanal belgilash", callback_data="adm:subchannel")],
        [InlineKeyboardButton(text="📊 Statistika", callback_data="adm:stats")],
    ])

@dp.message(Command("admin"))
async def admin_cmd(m: Message):
    if not is_admin(m.from_user.id):
        return
    await m.answer("🛠 <b>Admin panel</b>", reply_markup=admin_kb(), parse_mode="HTML")

@dp.callback_query(F.data.startswith("adm:"))
async def admin_cb(c: CallbackQuery, state: FSMContext):
    if not is_admin(c.from_user.id):
        return await c.answer("Sen admin emassan", show_alert=True)
    action = c.data.split(":")[1]

    if action == "subtoggle":
        new = "0" if get_setting("majburiy_obuna") == "1" else "1"
        set_setting("majburiy_obuna", new)
        await c.message.edit_reply_markup(reply_markup=admin_kb())
        return await c.answer("O'zgartirildi ✅")

    if action == "stats":
        users = cur.execute("SELECT COUNT(*) n FROM users").fetchone()["n"]
        banned = cur.execute("SELECT COUNT(*) n FROM users WHERE banned=1").fetchone()["n"]
        groups = cur.execute("SELECT COUNT(*) n FROM groups").fetchone()["n"]
        await c.message.answer(
            f"📊 <b>Statistika</b>\n\n👥 Foydalanuvchilar: {users}\n"
            f"🚫 Banlanganlar: {banned}\n💬 Guruhlar: {groups}",
            parse_mode="HTML")
        return await c.answer()

    texts = {
        "ban": "🚫 Banlanadigan username yoz:\nMasalan: <code>@username</code>",
        "unban": "✅ Bandan chiqariladigan username yoz:\nMasalan: <code>@username</code>",
        "add": "➕ Pul berish:\n<code>@username olmos 100</code>\nPul turlari: dollar, olmos, coin",
        "sub": "➖ Pul olish:\n<code>@username olmos 100</code>\nPul turlari: dollar, olmos, coin",
        "addrole": "🎭 Rol berish:\n<code>@username don 1</code>",
        "subrole": "🎭 Rol olish:\n<code>@username don 1</code>",
        "subchannel": "📢 Kanal username yoz:\nMasalan: <code>@kanalim</code>",
    }
    await state.set_state(AdminState.waiting)
    await state.update_data(action=action)
    await c.message.answer(texts[action], parse_mode="HTML")
    await c.answer()

@dp.message(AdminState.waiting)
async def admin_input(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id):
        return
    action = (await state.get_data())["action"]
    await state.clear()
    p = m.text.split()

    if action == "subchannel":
        set_setting("obuna_kanal", p[0])
        return await m.answer(f"✅ Kanal belgilandi: {p[0]}")

    user = find_user(p[0])
    if not user:
        return await m.answer("❌ Bunday foydalanuvchi topilmadi. U avval botga /start bosgan bo'lishi kerak.")

    if action in ("ban", "unban"):
        cur.execute("UPDATE users SET banned=? WHERE id=?",
                    (1 if action == "ban" else 0, user["id"]))
        db.commit()
        return await m.answer("🚫 Banlandi" if action == "ban" else "✅ Bandan chiqarildi")

    if action in ("add", "sub"):
        if len(p) < 3 or p[1] not in ("dollar", "olmos", "coin") or not p[2].isdigit():
            return await m.answer("❌ Format: <code>@username olmos 100</code>", parse_mode="HTML")
        amount = int(p[2]) if action == "add" else -int(p[2])
        add_money(user["id"], p[1], amount)
        return await m.answer(f"✅ {p[0]} ga {p[2]} {p[1]} {'berildi' if action=='add' else 'olindi'}")

    if action in ("addrole", "subrole"):
        if len(p) < 3 or not p[2].isdigit():
            return await m.answer("❌ Format: <code>@username don 1</code>", parse_mode="HTML")
        count = int(p[2]) if action == "addrole" else -int(p[2])
        add_role(user["id"], p[1].lower(), count)
        return await m.answer(f"✅ {p[0]}: {p[1]} roli {'berildi' if action=='addrole' else 'olindi'} ({p[2]} ta)")

async def check_obuna(uid):
    if get_setting("majburiy_obuna") != "1" or not get_setting("obuna_kanal"):
        return True
    try:
        member = await bot.get_chat_member(get_setting("obuna_kanal"), uid)
        return member.status not in ("left", "kicked")
    except Exception:
        return True
DEFAULT_ROLES = [
    # key, nomi, jamoa, olmos narxi, coin narxi, max soni
    ("don",      "🤵🏻 Don",      "mafia", 50, 0,    1),
    ("mafia",    "🤵🏼 Mafia",    "mafia", 30, 0,    3),
    ("komissar", "🕵🏻 Komissar", "tinch", 40, 0,    1),
    ("doktor",   "👨🏻‍⚕️ Doktor",   "tinch", 25, 0,    1),
    ("tinch",    "👨🏻 Tinch",    "tinch", 0,  1000, 99),
]
for key, name, team, po, pc, mx in DEFAULT_ROLES:
    cur.execute("INSERT OR IGNORE INTO roles(key,name,team,price_olmos,price_coin,max_count) VALUES(?,?,?,?,?,?)",
                (key, name, team, po, pc, mx))
db.commit()

def get_role(key):
    return cur.execute("SELECT * FROM roles WHERE key=?", (key,)).fetchone()

def all_roles():
    return cur.execute("SELECT * FROM roles").fetchall()

# ---------- DO'KON ----------
@dp.message(Command("shop"))
async def shop_cmd(m: Message):
    u = get_user(m.from_user.id, m.from_user.username or "", m.from_user.full_name)
    if u["banned"]:
        return await m.answer("🚫 Sen botdan banlangansan.")
    if not await check_obuna(m.from_user.id):
        return await m.answer(f"📢 Avval kanalga obuna bo'l: {get_setting('obuna_kanal')}")

    rows = []
    for r in all_roles():
        if r["price_olmos"]:
            rows.append([InlineKeyboardButton(
                text=f"{r['name']} — {r['price_olmos']} 💎",
                callback_data=f"buy:{r['key']}:olmos")])
        if r["price_coin"]:
            rows.append([InlineKeyboardButton(
                text=f"{r['name']} — {r['price_coin']} 🪙",
                callback_data=f"buy:{r['key']}:coin")])
    await m.answer(
        f"🛒 <b>Do'kon</b>\n\n💎 Olmosing: {u['olmos']}\n🪙 Coining: {u['coin']}\n\n"
        f"Sotib olgan roling o'yinda aynan o'sha rol berilsagina sarflanadi.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
        parse_mode="HTML")

@dp.callback_query(F.data.startswith("buy:"))
async def buy_cb(c: CallbackQuery):
    _, key, currency = c.data.split(":")
    role = get_role(key)
    u = get_user(c.from_user.id, c.from_user.username or "", c.from_user.full_name)
    price = role["price_olmos"] if currency == "olmos" else role["price_coin"]

    if u[currency] < price:
        return await c.answer(f"❌ {currency} yetmaydi! Kerak: {price}, senda: {u[currency]}",
                              show_alert=True)
    add_money(c.from_user.id, currency, -price)
    add_role(c.from_user.id, key, 1)
    await c.answer(f"✅ {role['name']} sotib olindi!", show_alert=True)
    await c.message.answer(f"✅ {role['name']} rolingga qo'shildi. /profile da ko'rishing mumkin.")

@dp.message(Command("roles"))
async def roles_cmd(m: Message):
    text = "🎭 <b>Rollar</b>\n\n"
    for r in all_roles():
        narx = f"{r['price_olmos']} 💎" if r["price_olmos"] else f"{r['price_coin']} 🪙"
        text += f"{r['name']} — {narx} (max {r['max_count']} ta)\n"
    await m.answer(text, parse_mode="HTML")

# ---------- ADMIN: ROL QO'SHISH / O'CHIRISH ----------
@dp.message(Command("addrole"))
async def addrole_cmd(m: Message):
    # /addrole key Nomi jamoa max olmos coin
    # masalan: /addrole qotil 🔪Qotil mafia 1 60 0
    if not is_admin(m.from_user.id):
        return
    p = m.text.split()
    if len(p) < 7:
        return await m.answer(
            "Format:\n<code>/addrole key Nomi jamoa max olmos coin</code>\n"
            "Masalan:\n<code>/addrole qotil 🔪Qotil mafia 1 60 0</code>\n"
            "Jamoa: mafia yoki tinch", parse_mode="HTML")
    cur.execute("""INSERT OR REPLACE INTO roles(key,name,team,max_count,price_olmos,price_coin)
                   VALUES(?,?,?,?,?,?)""",
                (p[1].lower(), p[2], p[3].lower(), int(p[4]), int(p[5]), int(p[6])))
    db.commit()
    await m.answer(f"✅ Rol qo'shildi: {p[2]}")

@dp.message(Command("delrole"))
async def delrole_cmd(m: Message):
    if not is_admin(m.from_user.id):
        return
    p = m.text.split()
    if len(p) < 2:
        return await m.answer("Format: <code>/delrole don</code>", parse_mode="HTML")
    cur.execute("DELETE FROM roles WHERE key=?", (p[1].lower(),))
    db.commit()
    await m.answer("🗑 Rol o'chirildi" if cur.rowcount else "❌ Bunday rol yo'q")

@dp.message(Command("setprice"))
async def setprice_cmd(m: Message):
    # /setprice don olmos 100
    if not is_admin(m.from_user.id):
        return
    p = m.text.split()
    if len(p) < 4 or p[2] not in ("olmos", "coin"):
        return await m.answer("Format: <code>/setprice don olmos 100</code>", parse_mode="HTML")
    cur.execute(f"UPDATE roles SET price_{p[2]}=? WHERE key=?", (int(p[3]), p[1].lower()))
    db.commit()
    await m.answer("✅ Narx o'zgartirildi" if cur.rowcount else "❌ Bunday rol yo'q")

from aiogram.types import LabeledPrice, PreCheckoutQuery

# ---------- ALMASHTIRISH: olmos -> coin ----------
@dp.message(Command("exchange"))
async def exchange_cmd(m: Message):
    # /exchange 5  ->  5 olmos coin ga aylanadi
    p = m.text.split()
    rate = int(get_setting("olmos_coin") or 100)
    if len(p) < 2 or not p[1].isdigit():
        return await m.answer(
            f"💱 1 💎 = {rate} 🪙\nFormat: <code>/exchange 5</code>", parse_mode="HTML")
    amount = int(p[1])
    u = get_user(m.from_user.id, m.from_user.username or "", m.from_user.full_name)
    if u["olmos"] < amount:
        return await m.answer(f"❌ Olmos yetmaydi. Senda: {u['olmos']} 💎")
    add_money(m.from_user.id, "olmos", -amount)
    add_money(m.from_user.id, "coin", amount * rate)
    await m.answer(f"✅ {amount} 💎 → {amount * rate} 🪙 bo'ldi")

# ---------- STARS BILAN OLMOS SOTIB OLISH ----------
@dp.message(Command("stars"))
async def stars_cmd(m: Message):
    # /stars 10  ->  10 Stars to'laydi
    p = m.text.split()
    rate = int(get_setting("stars_narx") or 10)
    if len(p) < 2 or not p[1].isdigit():
        return await m.answer(
            f"⭐ 1 Stars = {rate} 💎\nFormat: <code>/stars 10</code>", parse_mode="HTML")
    stars = int(p[1])
    await bot.send_invoice(
        chat_id=m.chat.id,
        title="💎 Olmos",
        description=f"{stars} ⭐ = {stars * rate} 💎 olmos",
        payload=f"olmos:{stars}",
        currency="XTR",
        prices=[LabeledPrice(label="Olmos", amount=stars)],
    )

@dp.pre_checkout_query()
async def pre_checkout(q: PreCheckoutQuery):
    await q.answer(ok=True)

@dp.message(F.successful_payment)
async def paid(m: Message):
    stars = m.successful_payment.total_amount
    rate = int(get_setting("stars_narx") or 10)
    get_user(m.from_user.id, m.from_user.username or "", m.from_user.full_name)
    add_money(m.from_user.id, "olmos", stars * rate)
    await m.answer(f"✅ To'lov qabul qilindi!\n⭐ {stars} Stars → 💎 {stars * rate} olmos qo'shildi")

# ---------- PUL BERISH ----------
async def transfer(m: Message, username, currency, amount):
    if amount <= 0:
        return await m.answer("❌ Miqdor 0 dan katta bo'lishi kerak")
    target = find_user(username)
    if not target:
        return await m.answer("❌ Bunday foydalanuvchi topilmadi, u avval /start bosgan bo'lishi kerak")
    if target["id"] == m.from_user.id:
        return await m.answer("❌ O'zingga bera olmaysan")
    u = get_user(m.from_user.id, m.from_user.username or "", m.from_user.full_name)
    if u[currency] < amount:
        return await m.answer(f"❌ {currency} yetmaydi. Senda: {u[currency]}")
    add_money(m.from_user.id, currency, -amount)
    add_money(target["id"], currency, amount)
    await m.answer(f"✅ {username} ga {amount} {currency} berildi")
    try:
        await bot.send_message(target["id"],
            f"💸 {m.from_user.full_name} senga {amount} {currency} berdi!")
    except Exception:
        pass

@dp.message(Command("give"))
async def give_cmd(m: Message):
    # /give @username olmos 10
    p = m.text.split()
    if len(p) < 4 or p[2] not in ("dollar", "olmos", "coin") or not p[3].isdigit():
        return await m.answer("Format: <code>/give @username olmos 10</code>", parse_mode="HTML")
    await transfer(m, p[1], p[2], int(p[3]))

@dp.message(Command("coin"))
async def coin_cmd(m: Message):
    # /coin @username 100
    p = m.text.split()
    if len(p) < 3 or not p[2].isdigit():
        return await m.answer("Format: <code>/coin @username 100</code>", parse_mode="HTML")
    await transfer(m, p[1], "coin", int(p[2]))

# ---------- ADMIN: KURSLAR ----------
@dp.message(Command("setrate"))
async def setrate_cmd(m: Message):
    # /setrate stars 10   -> 1 Stars = 10 olmos
    # /setrate coin 100   -> 1 olmos = 100 coin
    if not is_admin(m.from_user.id):
        return
    p = m.text.split()
    if len(p) < 3 or p[1] not in ("stars", "coin") or not p[2].isdigit():
        return await m.answer(
            "Format:\n<code>/setrate stars 10</code>\n<code>/setrate coin 100</code>",
            parse_mode="HTML")
    set_setting("stars_narx" if p[1] == "stars" else "olmos_coin", p[2])
    await m.answer("✅ Kurs o'zgartirildi")
    # ---------- BONUS KODLAR ----------
@dp.message(Command("bonus"))
async def bonus_cmd(m: Message):
    # /bonus KOD
    p = m.text.split()
    if len(p) < 2:
        return await m.answer("Format: <code>/bonus KOD</code>", parse_mode="HTML")
    code = p[1].upper()
    b = cur.execute("SELECT * FROM bonuses WHERE code=?", (code,)).fetchone()
    if not b or b["uses"] <= 0:
        return await m.answer("❌ Bunday bonus kod yo'q yoki tugagan")

    used = cur.execute("SELECT 1 FROM bonus_used WHERE code=? AND user_id=?",
                       (code, m.from_user.id)).fetchone()
    if used:
        return await m.answer("❌ Sen bu kodni allaqachon ishlatgansan")

    get_user(m.from_user.id, m.from_user.username or "", m.from_user.full_name)
    cur.execute("INSERT INTO bonus_used VALUES(?,?)", (code, m.from_user.id))
    cur.execute("UPDATE bonuses SET uses=uses-1 WHERE code=?", (code,))
    db.commit()

    text = "🎁 <b>Bonus olindi!</b>\n"
    if b["olmos"]:
        add_money(m.from_user.id, "olmos", b["olmos"])
        text += f"💎 +{b['olmos']} olmos\n"
    if b["coin"]:
        add_money(m.from_user.id, "coin", b["coin"])
        text += f"🪙 +{b['coin']} coin\n"
    if b["role"]:
        add_role(m.from_user.id, b["role"], 1)
        role = get_role(b["role"])
        text += f"🎭 +1 {role['name'] if role else b['role']}\n"
    await m.answer(text, parse_mode="HTML")

@dp.message(Command("bonuscreate"))
async def bonuscreate_cmd(m: Message):
    # /bonuscreate KOD olmos coin rol uses
    # rol kerak bo'lmasa - yozasan
    # masalan: /bonuscreate MYTH2026 10 500 don 100
    # masalan: /bonuscreate SOVGA 5 0 - 50
    if not is_admin(m.from_user.id):
        return
    p = m.text.split()
    if len(p) < 6:
        return await m.answer(
            "Format:\n<code>/bonuscreate KOD olmos coin rol uses</code>\n"
            "Masalan:\n<code>/bonuscreate MYTH2026 10 500 don 100</code>\n"
            "Rol kerak bo'lmasa <code>-</code> yozasan", parse_mode="HTML")
    code = p[1].upper()
    role = None if p[4] == "-" else p[4].lower()
    cur.execute("INSERT OR REPLACE INTO bonuses VALUES(?,?,?,?,?)",
                (code, int(p[2]), int(p[3]), role, int(p[5])))
    db.commit()
    await m.answer(f"✅ Bonus yaratildi: <code>{code}</code> ({p[5]} kishi olishi mumkin)",
                   parse_mode="HTML")

@dp.message(Command("bonuslist"))
async def bonuslist_cmd(m: Message):
    if not is_admin(m.from_user.id):
        return
    rows = cur.execute("SELECT * FROM bonuses").fetchall()
    if not rows:
        return await m.answer("Bonus kodlar yo'q")
    text = "🎁 <b>Bonus kodlar</b>\n\n"
    for b in rows:
        text += (f"<code>{b['code']}</code> — 💎{b['olmos']} 🪙{b['coin']} "
                 f"🎭{b['role'] or '-'} | qoldi: {b['uses']}\n")
    await m.answer(text, parse_mode="HTML")

@dp.message(Command("bonusdel"))
async def bonusdel_cmd(m: Message):
    if not is_admin(m.from_user.id):
        return
    p = m.text.split()
    if len(p) < 2:
        return await m.answer("Format: <code>/bonusdel KOD</code>", parse_mode="HTML")
    cur.execute("DELETE FROM bonuses WHERE code=?", (p[1].upper(),))
    db.commit()
    await m.answer("🗑 Bonus o'chirildi" if cur.rowcount else "❌ Bunday kod yo'q")
# ---------- O'YIN ----------
games = {}  # chat_id -> o'yin ma'lumoti

def alive_players(g):
    return [uid for uid in g["players"] if uid in g["alive"]]

def team_of(role_key):
    r = get_role(role_key)
    return r["team"] if r else "tinch"

@dp.message(Command("game"))
async def game_cmd(m: Message):
    if m.chat.type == "private":
        return await m.answer("🎮 O'yin guruhda boshlanadi, botni guruhga qo'sh")
    cur.execute("INSERT OR IGNORE INTO groups VALUES(?,?)", (m.chat.id, m.chat.title or ""))
    db.commit()
    if m.chat.id in games:
        return await m.answer("⚠️ Bu guruhda o'yin allaqachon bor. /stop bilan to'xtat")
    games[m.chat.id] = {
        "players": {}, "roles": {}, "alive": set(),
        "state": "lobby", "votes": {}, "night": {},
    }
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="➕ O'yinga qo'shilish", callback_data="join")]])
    await m.answer(
        "🎮 <b>Mafia o'yini boshlanmoqda!</b>\n\n"
        "Qo'shilish uchun tugmani bos.\n"
        "Kamida 4 kishi kerak.\n"
        "Boshlash: /boshlash",
        reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data == "join")
async def join_cb(c: CallbackQuery):
    g = games.get(c.message.chat.id)
    if not g or g["state"] != "lobby":
        return await c.answer("O'yin topilmadi", show_alert=True)
    u = get_user(c.from_user.id, c.from_user.username or "", c.from_user.full_name)
    if u["banned"]:
        return await c.answer("🚫 Sen banlangansan", show_alert=True)
    if c.from_user.id in g["players"]:
        return await c.answer("Sen allaqachon o'yindasan", show_alert=True)
    g["players"][c.from_user.id] = c.from_user.full_name
    await c.answer("✅ Qo'shilding!")
    names = "\n".join(f"• {n}" for n in g["players"].values())
    await c.message.answer(f"➕ {c.from_user.full_name} qo'shildi ({len(g['players'])} kishi)\n\n{names}")

@dp.message(Command("stop"))
async def stop_cmd(m: Message):
    if m.chat.id in games:
        del games[m.chat.id]
        await m.answer("🛑 O'yin to'xtatildi")
    else:
        await m.answer("Bu guruhda o'yin yo'q")

def make_slots(n):
    mafia_total = max(1, n // 4)
    slots = ["don"] + ["mafia"] * (mafia_total - 1)
    if n >= 5:
        slots.append("komissar")
    if n >= 6:
        slots.append("doktor")
    while len(slots) < n:
        slots.append("tinch")
    return slots[:n]

@dp.message(Command("boshlash"))
async def boshlash_cmd(m: Message):
    g = games.get(m.chat.id)
    if not g or g["state"] != "lobby":
        return await m.answer("Avval /game yoz")
    players = list(g["players"].keys())
    if len(players) < 4:
        return await m.answer(f"❌ Kamida 4 kishi kerak, hozir {len(players)} kishi")

    slots = make_slots(len(players))
    assigned = {}
    remaining = players[:]

    # 1) Sotib olganlarga o'sha rol beriladi, faqat shunda sarflanadi
    #    Masalan 2 kishi Don olgan bo'lsa, birinchisi Don, ikkinchisi Mafia bo'ladi
    #    va ikkinchisining Doni kamaymaydi
    for slot in slots[:]:
        for uid in remaining[:]:
            owned = {r["role"]: r["count"] for r in my_roles(uid)}
            if owned.get(slot, 0) > 0:
                assigned[uid] = slot
                use_role(uid, slot)
                remaining.remove(uid)
                slots.remove(slot)
                break

    # 2) Qolganlarga tasodifiy rol
    random.shuffle(slots)
    random.shuffle(remaining)
    for uid, slot in zip(remaining, slots):
        assigned[uid] = slot

    g["roles"] = assigned
    g["alive"] = set(players)
    g["state"] = "night"

    for uid in players:
        cur.execute("UPDATE users SET oyin=oyin+1 WHERE id=?", (uid,))
    db.commit()

    for uid, role_key in assigned.items():
        role = get_role(role_key)
        try:
            await bot.send_message(uid,
                f"🎭 Sening roling: <b>{role['name'] if role else role_key}</b>",
                parse_mode="HTML")
        except Exception:
            await m.answer(f"⚠️ {g['players'][uid]} botga /start bosmagan, rolini ko'ra olmaydi")

    await m.answer(
        f"🎮 <b>O'yin boshlandi!</b> {len(players)} kishi qatnashyapti.\n"
        f"Rollar shaxsiy xabarda yuborildi.\n\n🌙 Tun boshlandi...",
        parse_mode="HTML")
    await start_night(m.chat.id)
# ---------- TUN ----------
async def start_night(chat_id):
    g = games.get(chat_id)
    if not g:
        return
    g["state"] = "night"
    g["night"] = {}
    g["expected"] = set()

    for uid in alive_players(g):
        role = g["roles"][uid]
        if role in ("don", "mafia"):
            action, text = "kill", "🔫 Kimni o'ldiramiz?"
        elif role == "komissar":
            action, text = "check", "🕵🏻 Kimni tekshirasan?"
        elif role == "doktor":
            action, text = "heal", "👨🏻‍⚕️ Kimni davolaysan?"
        else:
            continue
        targets = [t for t in alive_players(g) if t != uid]
        if role == "doktor":
            targets = alive_players(g)
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=g["players"][t],
                                  callback_data=f"night:{action}:{t}:{chat_id}")]
            for t in targets])
        g["expected"].add(uid)
        try:
            await bot.send_message(uid, text, reply_markup=kb)
        except Exception:
            g["expected"].discard(uid)

    if not g["expected"]:
        await resolve_night(chat_id)

@dp.callback_query(F.data.startswith("night:"))
async def night_cb(c: CallbackQuery):
    _, action, target, chat_id = c.data.split(":")
    target, chat_id = int(target), int(chat_id)
    g = games.get(chat_id)
    if not g or g["state"] != "night" or c.from_user.id not in g["alive"]:
        return await c.answer("Hozir harakat qilib bo'lmaydi", show_alert=True)

    if action == "check":
        team = team_of(g["roles"][target])
        result = "🤵🏼 Mafia jamoasidan" if team == "mafia" else "👨🏻 Tinch jamoadan"
        await c.message.answer(f"🕵🏻 {g['players'][target]} — {result}")

    g["night"][c.from_user.id] = (action, target)
    await c.answer("✅ Qabul qilindi")
    await c.message.edit_reply_markup(reply_markup=None)

    if g["expected"] <= set(g["night"].keys()):
        await resolve_night(chat_id)

async def resolve_night(chat_id):
    g = games.get(chat_id)
    if not g:
        return
    kill_target = None
    heal_target = None

    # Donning qarori ustun, bo'lmasa mafialar ko'pchiligi
    mafia_votes = []
    for uid, (action, target) in g["night"].items():
        if action == "kill" and g["roles"][uid] == "don":
            kill_target = target
        elif action == "kill":
            mafia_votes.append(target)
        elif action == "heal":
            heal_target = target
    if kill_target is None and mafia_votes:
        kill_target = max(set(mafia_votes), key=mafia_votes.count)

    text = "☀️ <b>Kun boshlandi!</b>\n\n"
    if kill_target and kill_target != heal_target:
        g["alive"].discard(kill_target)
        role = get_role(g["roles"][kill_target])
        text += f"💀 Kechasi {g['players'][kill_target]} o'ldirildi. Roli: {role['name'] if role else ''}\n"
    elif kill_target:
        text += "👨🏻‍⚕️ Doktor kimnidir qutqarib qoldi, hech kim o'lmadi!\n"
    else:
        text += "🌙 Kechasi hech kim o'lmadi.\n"

    await bot.send_message(chat_id, text, parse_mode="HTML")
    if await check_win(chat_id):
        return
    await start_day(chat_id)

# ---------- KUN: OVOZ BERISH ----------
async def start_day(chat_id):
    g = games[chat_id]
    g["state"] = "day"
    g["votes"] = {}
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=g["players"][t], callback_data=f"vote:{t}:{chat_id}")]
        for t in alive_players(g)])
    await bot.send_message(chat_id,
        "🗳 <b>Ovoz berish!</b> Kimni osamiz? Hamma ovoz bersin.",
        reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data.startswith("vote:"))
async def vote_cb(c: CallbackQuery):
    _, target, chat_id = c.data.split(":")
    target, chat_id = int(target), int(chat_id)
    g = games.get(chat_id)
    if not g or g["state"] != "day":
        return await c.answer("Hozir ovoz berib bo'lmaydi", show_alert=True)
    if c.from_user.id not in g["alive"]:
        return await c.answer("Sen o'yinda emassan yoki o'lgansan", show_alert=True)
    g["votes"][c.from_user.id] = target
    await c.answer(f"✅ {g['players'][target]} ga ovoz berding")

    if len(g["votes"]) >= len(g["alive"]):
        counts = {}
        for t in g["votes"].values():
            counts[t] = counts.get(t, 0) + 1
        lynched = max(counts, key=counts.get)
        g["alive"].discard(lynched)
        role = get_role(g["roles"][lynched])
        await bot.send_message(chat_id,
            f"⚖️ {g['players'][lynched]} osildi ({counts[lynched]} ovoz). "
            f"Roli: {role['name'] if role else ''}")
        if await check_win(chat_id):
            return
        await bot.send_message(chat_id, "🌙 Tun boshlandi...")
        await start_night(chat_id)

# ---------- G'ALABA ----------
async def check_win(chat_id):
    g = games.get(chat_id)
    if not g:
        return True
    mafia = [u for u in g["alive"] if team_of(g["roles"][u]) == "mafia"]
    tinch = [u for u in g["alive"] if team_of(g["roles"][u]) != "mafia"]

    if mafia and len(mafia) < len(tinch):
        return False
    winner_team = "tinch" if not mafia else "mafia"
    winners = [u for u in g["players"] if team_of(g["roles"][u]) == winner_team]

    text = "🏆 <b>O'yin tugadi!</b>\n"
    text += "👨🏻 Tinchlar g'alaba qozondi!\n\n" if winner_team == "tinch" \
        else "🤵🏼 Mafialar g'alaba qozondi!\n\n"
    for uid in g["players"]:
        role = get_role(g["roles"][uid])
        text += f"• {g['players'][uid]} — {role['name'] if role else g['roles'][uid]}\n"
    text += "\n🎁 G'oliblar +100 🪙 oldi"
    await bot.send_message(chat_id, text, parse_mode="HTML")

    for uid in winners:
        cur.execute("UPDATE users SET galaba=galaba+1 WHERE id=?", (uid,))
        add_money(uid, "coin", 100)
    db.commit()
    del games[chat_id]
    return True

if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))
