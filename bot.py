import asyncio, os, random, sqlite3
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, LabeledPrice, PreCheckoutQuery

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
if not TOKEN:
    raise SystemExit("BOT_TOKEN environmentda yo'q")

bot = Bot(TOKEN)
dp = Dispatcher()
db = sqlite3.connect("bot2.db", check_same_thread=False)
db.row_factory = sqlite3.Row
c = db.cursor()
c.executescript("""
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT,coin INT DEFAULT 100,diamond INT DEFAULT 0,wins INT DEFAULT 0,games INT DEFAULT 0,ref INT DEFAULT 0);
CREATE TABLE IF NOT EXISTS inv(user_id INT,item TEXT,qty INT DEFAULT 0,PRIMARY KEY(user_id,item));
CREATE TABLE IF NOT EXISTS bonus(code TEXT PRIMARY KEY,coin INT,diamond INT);
CREATE TABLE IF NOT EXISTS used_bonus(user_id INT,code TEXT,PRIMARY KEY(user_id,code));
CREATE TABLE IF NOT EXISTS channels(ch TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY,v TEXT);
CREATE TABLE IF NOT EXISTS prices(item TEXT PRIMARY KEY,price INT);
CREATE TABLE IF NOT EXISTS admins(id INTEGER PRIMARY KEY);
CREATE TABLE IF NOT EXISTS roles(name TEXT PRIMARY KEY,emoji TEXT,side TEXT,ability TEXT,min_players INT,enabled INT DEFAULT 1);
CREATE TABLE IF NOT EXISTS next_role(user_id INTEGER PRIMARY KEY,item TEXT);
""")
db.commit()

SHOP = {
 "himoya": "🛡 Himoya", "hujjat": "📄 Hujjat", "osish": "⚖️ Osishdan himoya", "aqlli_oq": "🎯 Aqlli o'q",
 "qotil_himoya": "⛑️ Qotildan himoya", "miltiq": "🔫 Miltiq",
 "dori_himoya": "💊 Doridan himoya", "verbana": "🧪 Verbana",
 "maska": "🎭 Maska", "geroy_himoya": "🔰 Geroydan himoya",
 "rol_don": "🤵🏻 Don roli", "rol_komissar": "🕵🏼 Komissar roli",
 "rol_qotil": "🔪 Qotil roli", "rol_vampir": "🧛🏻 Vampir roli",
 "rol_mafia": "🤵🏼 Mafia roli", "rol_advokat": "👨🏼‍⚖️ Advokat roli",
 "rol_doktor": "👨🏼‍⚕️ Doktor roli", "rol_anistizolog": "💊 Anistizolog roli",
 "rol_mashuqa": "💃 Ma'shuqa roli", "rol_daydi": "🧙‍♂️ Daydi roli",
 "rol_alikhanov": "🎅🏻 Alikhanov roli", "rol_afsungar": "💣 Afsungar roli",
 "rol_koldun": "⚡️ Koldun roli", "rol_suidsid": "🤦🏼 Suidsid roli",
 "rol_buqalamun": "🦎 Buqalamun roli",
}
DEFAULT_PRICES = {"himoya":3000,"hujjat":2000,"osish":10,"aqlli_oq":8000,
 "qotil_himoya":6000,"miltiq":10000,"dori_himoya":4000,"verbana":7000,
 "maska":5000,"geroy_himoya":20,
 "rol_don":20,"rol_komissar":20,"rol_qotil":30,"rol_vampir":20,
 "rol_mafia":10,"rol_advokat":5000,"rol_doktor":6000,"rol_anistizolog":5000,
 "rol_mashuqa":5000,"rol_daydi":4000,"rol_alikhanov":4000,"rol_afsungar":20,
 "rol_koldun":10,"rol_suidsid":20,"rol_buqalamun":10}
CURRENCY = {"osish":"diamond","geroy_himoya":"diamond","rol_don":"diamond",
 "rol_komissar":"diamond","rol_qotil":"diamond","rol_vampir":"diamond",
 "rol_mafia":"diamond","rol_afsungar":"diamond","rol_koldun":"diamond",
 "rol_suidsid":"diamond","rol_buqalamun":"diamond"}
for k, v in DEFAULT_PRICES.items():
    c.execute("INSERT OR IGNORE INTO prices VALUES(?,?)", (k, v))

ROLES = [
 ("Don","🤵🏻","mafia","kill",4), ("Mafia","🤵🏼","mafia","kill",6),
 ("Advokat","👨🏼‍💼","mafia","advokat",8), ("Komissar katani","🕵🏼","town","check",4),
 ("Doktor","👨🏼‍⚕️","town","heal",4), ("Anistizolog","💊","town","sleep",7),
 ("Ma'shuqa","💃","town","block",7), ("Daydi","🧙‍♂️","town","watch",8),
 ("Alikhanov","🎅🏻","town","gift",9), ("Afsungar","💣","town","bomb",9),
 ("Koldun","⚡️","town","curse",10), ("Qotil","🔪","solo","kill",6),
 ("Suidsid","🤦🏼","solo","suicide",8), ("Vampir","🧛🏻","solo","kill",8),
 ("Buqalamun","🦎","solo","copy",9), ("Tinch aholi","👨🏼","town","none",4),
]
for r in ROLES:
    c.execute("INSERT OR IGNORE INTO roles VALUES(?,?,?,?,?,1)", r)

DEFAULT_SETTINGS = {"night":"45","day":"60","vote":"30","min_players":"4","ref_coin":"100",
 "ref_diamond":"5","win_coin":"100","win_diamond":"2","wallet":"",
 "profile_text":"👤 {name}\n🆔 {id}\n🪙 Coin: {coin}\n💎 Almaz: {diamond}\n🏆 Yutuq: {wins}/{games}",
 "win_text":"🎉 Siz yutdingiz!\nYutganingiz uchun 💶 {coin} 🎯 {diamond} berildi!\n\n👤 {name}\n\n💶 Dollar: {dollar}\n💎 Olmos: {olmos}\n\n🛡 Himoya: {himoya}\n📁 Hujjat: {hujjat}\n⚖️ Osishdan himoya: {osish}\n🔰 Geroydan himoya: {geroy}\n😎 Pichoq: {pichoq}\n\n🎯 G'alaba: {wins}\n🎲 Barcha o'yinlar: {games}"}
for k, v in DEFAULT_SETTINGS.items():
    c.execute("INSERT OR IGNORE INTO settings VALUES(?,?)", (k, v))
c.execute("INSERT OR IGNORE INTO admins VALUES(?)", (ADMIN_ID,))
db.commit()

games, auctions, wait = {}, {}, {}

def setting(k):
    r = c.execute("SELECT v FROM settings WHERE k=?", (k,)).fetchone()
    return r[0] if r else DEFAULT_SETTINGS.get(k, "")

def set_setting(k, v):
    c.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (k, str(v))); db.commit()

def price(item):
    r = c.execute("SELECT price FROM prices WHERE item=?", (item,)).fetchone()
    return r[0] if r else DEFAULT_PRICES[item]

def cur(item):
    return CURRENCY.get(item, "coin")

def cur_icon(item):
    return "💎" if cur(item) == "diamond" else "💶"

def is_admin(uid):
    return uid == ADMIN_ID or c.execute("SELECT id FROM admins WHERE id=?", (uid,)).fetchone() is not None

def user(uid, name=""):
    c.execute("INSERT OR IGNORE INTO users(id,name) VALUES(?,?)", (uid, name))
    if name:
        c.execute("UPDATE users SET name=? WHERE id=?", (name, uid))
    db.commit()
    return c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()

def add(uid, coin=0, diamond=0):
    user(uid)
    c.execute("UPDATE users SET coin=coin+?,diamond=diamond+? WHERE id=?", (coin, diamond, uid))
    db.commit()

def give_item(uid, item, qty=1):
    c.execute("INSERT INTO inv VALUES(?,?,?) ON CONFLICT(user_id,item) DO UPDATE SET qty=qty+?", (uid, item, qty, qty))
    db.commit()

def qty(uid, item):
    r = c.execute("SELECT qty FROM inv WHERE user_id=? AND item=?", (uid, item)).fetchone()
    return r[0] if r else 0

def ikb(rows):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, url=d) if d.startswith("http")
         else InlineKeyboardButton(text=t, callback_data=d) for t, d in row]
        for row in rows])

def main_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="👤 Profil"), KeyboardButton(text="🛒 Do'kon")],
        [KeyboardButton(text="🏆 Top"), KeyboardButton(text="👥 Referal")],
        [KeyboardButton(text="🎁 Bonus kod"), KeyboardButton(text="💎 Almaz olish")],
    ], resize_keyboard=True)

def admin_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="📢 Kanal"), KeyboardButton(text="🎁 Bonus kod")],
        [KeyboardButton(text="👤 Userlar"), KeyboardButton(text="📊 Statistika")],
        [KeyboardButton(text="📣 Hammaga xabar"), KeyboardButton(text="⚙️ Sonlar")],
        [KeyboardButton(text="🛒 Do'kon narxi"), KeyboardButton(text="🎭 Rollar")],
        [KeyboardButton(text="🪙 Kripto hamyon"), KeyboardButton(text="👤 Profil matni")],
        [KeyboardButton(text="➕ Admin qo'shish"), KeyboardButton(text="🏆 Yutuq matni")],
        [KeyboardButton(text="⬅️ Orqaga")],
    ], resize_keyboard=True)

async def subscribed(uid):
    for (ch,) in c.execute("SELECT ch FROM channels").fetchall():
        try:
            m = await bot.get_chat_member(ch, uid)
            if m.status in ("left", "kicked"):
                return False
        except Exception:
            pass
    return True

async def join_link(chat_id):
    me = await bot.get_me()
    return f"https://t.me/{me.username}?start=join_{chat_id}"

def roster_text(g):
    names = "\n".join(f"{i+1}. {p['name']}" for i, p in enumerate(g["players"].values()))
    return f"🎮 Ro'yxat ({len(g['players'])} kishi):\n" + names

@dp.message(CommandStart(), F.chat.type == "private")
async def cmd_start(m: Message):
    u = user(m.from_user.id, m.from_user.first_name)
    p = (m.text or "").split()
    if len(p) > 1 and p[1].startswith("join_"):
        chat_id = int(p[1][5:])
        g = games.get(chat_id)
        if not g or g["started"]:
            await m.answer("❌ Ro'yxat yopilgan yoki o'yin yo'q"); return
        if m.from_user.id in g["players"]:
            await m.answer("⚠️ Siz allaqachon ro'yxatdasiz"); return
        g["players"][m.from_user.id] = {"name": m.from_user.first_name, "role": None, "alive": True}
        await m.answer("✅ Siz muvaffaqiyatli qo'shildingiz!\n\n" + roster_text(g))
        try:
            await bot.edit_message_text(roster_text(g), chat_id=chat_id, message_id=g["msg_id"],
                reply_markup=ikb([[("➕ Ro'yxatga qo'shilish", await join_link(chat_id))]]))
        except Exception:
            pass
        return
    if len(p) > 1 and p[1].isdigit() and int(p[1]) != m.from_user.id and not u["ref"]:
        ref = int(p[1]); user(ref)
        c.execute("UPDATE users SET ref=? WHERE id=?", (ref, m.from_user.id)); db.commit()
        add(ref, int(setting("ref_coin")), int(setting("ref_diamond")))
        try: await bot.send_message(ref, f"👥 Referal keldi: 💎 {setting('ref_diamond')} + 🪙 {setting('ref_coin')}")
        except Exception: pass
    if not await subscribed(m.from_user.id):
        chs = [r[0] for r in c.execute("SELECT ch FROM channels").fetchall()]
        await m.answer("📢 Avval obuna bo'l:\n" + "\n".join(chs)); return
    await m.answer("👋 Salom! Mafiya o'yiniga xush kelibsan 🎭\n\nDo'stlaring bilan birga o'ynaysan, yashirin rollar bo'ladi, kim mafiya ekanini topishga harakat qilasan 😄\n\nBoshlash uchun meni guruhga qo'shib, /game deb yoz!", reply_markup=main_kb())

@dp.message(F.text == "👤 Profil")
async def profile(m: Message):
    u = user(m.from_user.id, m.from_user.first_name)
    uid = u["id"]
    role_items = [("rol_don","🤵🏻 Don"),("rol_komissar","🕵🏼 Komissar"),("rol_qotil","🔪 Qotil"),
                  ("rol_vampir","🧛🏻 Vampir"),("rol_mafia","🤵🏼 Mafia"),("rol_advokat","👨🏼‍⚖️ Advokat"),
                  ("rol_doktor","👨🏼‍⚕️ Doktor"),("rol_anistizolog","💊 Anistizolog"),("rol_mashuqa","💃 Ma'shuqa"),
                  ("rol_daydi","🧙‍♂️ Daydi"),("rol_alikhanov","🎅🏻 Alikhanov"),("rol_afsungar","💣 Afsungar"),
                  ("rol_koldun","⚡️ Koldun"),("rol_suidsid","🤦🏼 Suidsid"),("rol_buqalamun","🦎 Buqalamun")]
    sel = c.execute("SELECT item FROM next_role WHERE user_id=?", (uid,)).fetchone()
    sel = sel[0] if sel and qty(uid, sel[0]) > 0 else None
    next_role = next((name for item, name in role_items if item == sel), "-")
    if next_role == "-":
        next_role = next((name for item, name in role_items if qty(uid, item) > 0), "-")
    role_rows = [[(("✅ " if sel == item else "") + f"{name} x{qty(uid, item)}", "pick_role:" + item)]
                 for item, name in role_items if qty(uid, item) > 0]
    await m.answer(
        f"⭐ ID: {uid}\n\n👤 {u['name']}\n\n"
        f"💵 Dollar: {u['coin']}\n💎 Olmos: {u['diamond']}\n\n"
        f"🛡 Himoya: {qty(uid, 'himoya')}\n"
        f"⛑️ Qotildan himoya: {qty(uid, 'qotil_himoya')}\n"
        f"⚖️ Ovoz berishni himoya qilish: {qty(uid, 'osish')}\n"
        f"🔫 Miltiq: {qty(uid, 'miltiq')}\n"
        f"🎯 Aqlli o'q: {qty(uid, 'aqlli_oq')}\n\n"
        f"🎭 Maska: {qty(uid, 'maska')}\n"
        f"📁 Soxta hujjat: {qty(uid, 'hujjat')}\n"
        f"🃏 Keyingi o'yindagi rolingiz: {next_role}\n\n"
        f"🏆 Yutuq: {u['wins']}/{u['games']}\nPowered by Myth777",
        reply_markup=ikb(role_rows) if role_rows else None)
    
@dp.callback_query(F.data.startswith("pick_role:"))
async def pick_role(cb: CallbackQuery):
    item = cb.data.split(":", 1)[1]
    if qty(cb.from_user.id, item) < 1:
        await cb.answer("Bu rol senda yo'q", show_alert=True); return
    c.execute("INSERT OR REPLACE INTO next_role VALUES(?,?)", (cb.from_user.id, item)); db.commit()
    await cb.answer(SHOP[item] + " tanlandi ✅", show_alert=True)
    
@dp.message(F.text == "🛒 Do'kon")
async def shop(m: Message):
    rows = [[(f"{name} - {cur_icon(k)}{price(k)}", "buy:" + k)] for k, name in SHOP.items()]
    await m.answer("🛒 Do'kon", reply_markup=ikb(rows))

@dp.callback_query(F.data.startswith("buy:"))
async def buy(cb: CallbackQuery):
    item = cb.data.split(":", 1)[1]
    if user(cb.from_user.id)[cur(item)] < price(item):
        await cb.answer(f"{cur_icon(item)} Yetmaydi", show_alert=True); return
    if cur(item) == "diamond":
        add(cb.from_user.id, 0, -price(item))
    else:
        add(cb.from_user.id, -price(item))
    give_item(cb.from_user.id, item)
    await cb.answer(SHOP[item] + " olindi ✅", show_alert=True)

@dp.message(F.text == "🏆 Top")
async def top(m: Message):
    rows = c.execute("SELECT name,wins,coin FROM users ORDER BY wins DESC,coin DESC LIMIT 10").fetchall()
    await m.answer("🏆 Top 10\n" + "\n".join(f"{i+1}. {r['name']} - 🏆{r['wins']} 🪙{r['coin']}" for i, r in enumerate(rows)))

@dp.message(F.text == "👥 Referal")
async def referral(m: Message):
    me = await bot.get_me()
    await m.answer(f"👥 Havolang:\nhttps://t.me/{me.username}?start={m.from_user.id}\nHar bir referal: 💎 {setting('ref_diamond')} + 🪙 {setting('ref_coin')}")

@dp.message(F.text == "🎁 Bonus kod")
async def bonus_ask(m: Message):
    if is_admin(m.from_user.id) and m.chat.type == "private":
        wait[m.from_user.id] = "admin:🎁 Bonus kod"
        await m.answer("KOD coin diamond yoz. Misol: START 100 5")
        return
    wait[m.from_user.id] = "bonus"
    await m.answer("🎁 Bonus kodni yoz:")

@dp.message(F.text == "💎 Almaz olish")
async def diamond_menu(m: Message):
    await m.answer("💎 Almaz olish\n🪙 Kripto hamyon: " + (setting("wallet") or "hali qo'yilmagan"),
        reply_markup=ikb([[("⭐ 10 almaz - 50 Stars", "stars:10:50")],
                          [("⭐ 50 almaz - 200 Stars", "stars:50:200")],
                          [("⭐ 100 almaz - 350 Stars", "stars:100:350")]]))

@dp.callback_query(F.data.startswith("stars:"))
async def stars_buy(cb: CallbackQuery):
    _, amount, stars = cb.data.split(":")
    await bot.send_invoice(cb.from_user.id, title="💎 Almaz", description=f"{amount} ta almaz",
        payload=f"diamond:{amount}", currency="XTR",
        prices=[LabeledPrice(label="Almaz", amount=int(stars))])
    await cb.answer()

@dp.pre_checkout_query()
async def pre_checkout(q: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(q.id, ok=True)

@dp.message(F.successful_payment)
async def paid(m: Message):
    payload = m.successful_payment.invoice_payload
    if payload.startswith("diamond:"):
        amount = int(payload.split(":")[1])
        add(m.from_user.id, 0, amount)
        await m.answer(f"✅ 💎 {amount} almaz qo'shildi")

@dp.message(Command("coin"))
async def coin_cmd(m: Message):
    u = user(m.from_user.id)
    await m.answer(f"🪙 Coin: {u['coin']}\n💎 Almaz: {u['diamond']}")

@dp.message(Command("give"))
async def give_cmd(m: Message):
    p = (m.text or "").split()
    if len(p) != 3 or not p[2].isdigit() or not m.reply_to_message:
        await m.answer("Beradigan odamning xabariga reply qilib yoz: /give coin 100\nyoki /give diamond 5"); return
    target = m.reply_to_message.from_user.id
    amount = int(p[2]); user(target)
    if p[1] == "coin" and user(m.from_user.id)["coin"] >= amount:
        add(m.from_user.id, -amount); add(target, amount)
    elif p[1] == "diamond" and user(m.from_user.id)["diamond"] >= amount:
        add(m.from_user.id, 0, -amount); add(target, 0, amount)
    else:
        await m.answer("Yetmaydi yoki xato yozding"); return
    await m.answer("✅ Berildi")

@dp.message(Command("game"))
async def game_cmd(m: Message):
    if m.chat.type == "private":
        await m.answer("🎮 O'yin guruhda bo'ladi"); return
    if m.chat.id in games:
        g = games[m.chat.id]
        if g["started"]:
            await m.answer("🎮 O'yin allaqachon ketayapti"); return
        sent = await m.answer(roster_text(g),
                       reply_markup=ikb([[("➕ Ro'yxatga qo'shilish", await join_link(m.chat.id))]]))
        g["msg_id"] = sent.message_id
        return
    user(m.from_user.id, m.from_user.first_name)
    games[m.chat.id] = {"players": {m.from_user.id: {"name": m.from_user.first_name, "role": None, "alive": True}},
                        "started": False, "actions": {}, "votes": {}, "last_heal": None, "last_word": set(), "phase": "day"}
    sent = await m.answer(roster_text(games[m.chat.id]),
                   reply_markup=ikb([[("➕ Ro'yxatga qo'shilish", await join_link(m.chat.id))]]))
    games[m.chat.id]["msg_id"] = sent.message_id

async def is_group_admin(chat_id, uid):
    try:
        m = await bot.get_chat_member(chat_id, uid)
        return m.status in ("creator", "administrator")
    except Exception:
        return False

@dp.message(Command("start"))
async def start_game(m: Message):
    if m.chat.type == "private":
        return
    if not await is_group_admin(m.chat.id, m.from_user.id):
        await m.answer("▶️ /start faqat guruh admini qiladi"); return
    g = games.get(m.chat.id)
    if not g or g["started"]:
        await m.answer("Avval /game bilan ro'yxat och"); return
    if len(g["players"]) < int(setting("min_players")):
        await m.answer(f"Kamida {setting('min_players')} ta o'yinchi kerak"); return
    g["started"] = True
    ids = list(g["players"]); random.shuffle(ids)
    pool = [dict(r) for r in c.execute(
        "SELECT * FROM roles WHERE enabled=1 AND min_players<=? AND name!='Tinch aholi' ORDER BY min_players",
        (len(ids),)).fetchall()]
    chosen = []
    max_mafia = max(1, len(ids) // 4)
    for role in pool:
        if len(chosen) >= len(ids):
            break
        if role["side"] == "mafia" and sum(r["side"] == "mafia" for r in chosen) >= max_mafia:
            continue
        if role["side"] == "solo" and sum(r["side"] == "solo" for r in chosen) >= 1:
            continue
        chosen.append(role)
    town = dict(c.execute("SELECT * FROM roles WHERE name='Tinch aholi'").fetchone())
    while len(chosen) < len(ids):
        chosen.append(town)
    forced = {"rol_don":"Don","rol_komissar":"Komissar katani","rol_qotil":"Qotil","rol_vampir":"Vampir",
              "rol_mafia":"Mafia","rol_advokat":"Advokat","rol_doktor":"Doktor","rol_anistizolog":"Anistizolog",
              "rol_mashuqa":"Ma'shuqa","rol_daydi":"Daydi","rol_alikhanov":"Alikhanov","rol_afsungar":"Afsungar",
              "rol_koldun":"Koldun","rol_suidsid":"Suidsid","rol_buqalamun":"Buqalamun"}
    assigned = {}
    rest_ids = []
    for uid in ids:
        got = None
        sel = c.execute("SELECT item FROM next_role WHERE user_id=?", (uid,)).fetchone()
        order = list(forced.items())
        if sel and sel[0] in forced:
            order.sort(key=lambda x: x[0] != sel[0])
        for item, role_name in order:
            if qty(uid, item) > 0:
                role = next((r for r in chosen if r["name"] == role_name), None)
                if role:
                    chosen.remove(role); assigned[uid] = role
                    give_item(uid, item, -1); got = role
                break
        if not got:
            rest_ids.append(uid)
    random.shuffle(chosen)
    for uid, role in zip(rest_ids, chosen):
        assigned[uid] = role
    for uid in ids:
        role = assigned[uid]
        g["players"][uid]["role"] = role
        c.execute("UPDATE users SET games=games+1 WHERE id=?", (uid,)); db.commit()
        try: await bot.send_message(uid, f"🎭 Roling: {role['emoji']} {role['name']}")
        except Exception: pass
    mafia = [g["players"][i]["name"] for i in ids if g["players"][i]["role"]["side"] == "mafia"]
    for uid in ids:
        if g["players"][uid]["role"]["side"] == "mafia":
            try: await bot.send_message(uid, "🤵🏻 Sheriklaring: " + ", ".join(mafia))
            except Exception: pass
    await m.answer("🎮 O'yin boshlandi! Rollar botda yuborildi")
    asyncio.create_task(game_loop(m.chat.id))

@dp.message(Command("stop"))
async def stop_game(m: Message):
    if m.chat.type != "private" and not await is_group_admin(m.chat.id, m.from_user.id):
        await m.answer("⛔ /stop faqat guruh admini qiladi"); return
    games.pop(m.chat.id, None)
    await m.answer("⛔ O'yin to'xtatildi")

def alive(g):
    return {i: p for i, p in g["players"].items() if p["alive"]}

def winner(g):
    a = alive(g)
    mafia = [p for p in a.values() if p["role"]["side"] == "mafia"]
    solo = [p for p in a.values() if p["role"]["side"] == "solo"]
    town = [p for p in a.values() if p["role"]["side"] == "town"]
    if not mafia and not solo: return "town"
    if mafia and len(mafia) >= len(town) + len(solo): return "mafia"
    if solo and not mafia and not town: return "solo"
    return None

async def kill_player(chat_id, g, uid, reason="o'ldi"):
    p = g["players"][uid]
    if not p["alive"]:
        return
    p["alive"] = False
    g["last_word"].add(uid)
    await bot.send_message(chat_id, f"💀 {p['name']} {reason}. Roli: {p['role']['emoji']} {p['role']['name']}\n💬 So'nggi so'zingni yoz, bitta xabar mumkin")
    for other, q in alive(g).items():
        if q["role"]["ability"] == "copy":
            q["role"] = p["role"]
            try: await bot.send_message(other, f"🦎 Roling o'zgardi: {p['role']['emoji']} {p['role']['name']}")
            except Exception: pass

async def finish(chat_id, g, win):
    names = {"town": "👨🏼 Tinch aholi", "mafia": "🤵🏻 Mafiya", "solo": "🔪 Yolg'izlar"}
    await bot.send_message(chat_id, f"🏆 {names[win]} yutdi!")
    for uid, p in g["players"].items():
        won = p["role"]["side"] == win
        if won:
            mult = 2 if await subscribed(uid) else 1
            coin = int(setting("win_coin")) * mult
            diamond = int(setting("win_diamond")) * mult
            add(uid, coin, diamond)
            c.execute("UPDATE users SET wins=wins+1 WHERE id=?", (uid,)); db.commit()
            u = user(uid)
            try:
                text = setting("win_text").format(
                    coin=coin, diamond=diamond, name=u["name"], dollar=u["coin"],
                    olmos=u["diamond"], himoya=qty(uid, "himoya"), hujjat=qty(uid, "hujjat"),
                    osish=qty(uid, "osish"), geroy=qty(uid, "geroy_himoya"),
                    pichoq="bor" if qty(uid, "miltiq") else "yo'q",
                    wins=u["wins"], games=u["games"],
                    role=f"{p['role']['emoji']} {p['role']['name']}")
            except Exception:
                text = f"🎉 Siz yutdingiz! 💶 {coin} 🎯 {diamond} berildi!"
            if mult == 1:
                text += "\n\n@bloodymafiabotnews kanalga obuna bo'lsangiz sizga 2x mukofot beriladi!"
        else:
            text = f"💀 Yutqazding\n🎭 Roling: {p['role']['emoji']} {p['role']['name']}\n{names[win]} yutdi"
        try:
            await bot.send_message(uid, text, reply_markup=ikb([[("👤 Profil", "profile"), ("🎮 Yana o'ynash", f"again:{chat_id}")]]))
        except Exception: pass
    games.pop(chat_id, None)

@dp.callback_query(F.data == "profile")
async def cb_profile(cb: CallbackQuery):
    u = user(cb.from_user.id)
    await cb.message.answer(f"👤 {u['name']}\n🪙 {u['coin']}  💎 {u['diamond']}\n🏆 {u['wins']}/{u['games']}")
    await cb.answer()

@dp.callback_query(F.data.startswith("again:"))
async def again(cb: CallbackQuery):
    chat_id = int(cb.data.split(":")[1])
    if chat_id in games:
        await cb.answer("Ro'yxat allaqachon ochiq", show_alert=True); return
    games[chat_id] = {"players": {cb.from_user.id: {"name": cb.from_user.first_name, "role": None, "alive": True}},
                      "started": False, "actions": {}, "votes": {}, "last_heal": None, "last_word": set(), "phase": "day"}
    sent = await bot.send_message(chat_id, roster_text(games[chat_id]),
                           reply_markup=ikb([[("➕ Ro'yxatga qo'shilish", await join_link(chat_id))]]))
    games[chat_id]["msg_id"] = sent.message_id
    await cb.answer("Ro'yxat ochildi ✅")

async def game_loop(chat_id):
    while chat_id in games:
        g = games[chat_id]
        if winner(g):
            await finish(chat_id, g, winner(g)); return
        # ---------- TUN ----------
        g["actions"] = {}
        g["phase"] = "night"
        await bot.send_message(chat_id, f"🌙 Tun boshlandi, {setting('night')} soniya. Harakat botda, guruhda yozish mumkin emas.")
        for uid, p in alive(g).items():
            if p["role"]["ability"] != "none" or qty(uid, "miltiq") > 0 or qty(uid, "aqlli_oq") > 0:
                rows = [[(q["name"], f"act:{chat_id}:{tid}")] for tid, q in alive(g).items() if tid != uid]
                try: await bot.send_message(uid, "🌙 Kimni tanlaysan?", reply_markup=ikb(rows))
                except Exception: pass
        await asyncio.sleep(int(setting("night")))
        if chat_id not in games: return
        g = games[chat_id]
        blocked = set()
        for uid, t in g["actions"].items():
            ability = g["players"][uid]["role"]["ability"]
            if ability == "block":
                blocked.add(t)
            elif ability == "sleep":
                if qty(t, "dori_himoya") > 0:
                    give_item(t, "dori_himoya", -1)
                    try: await bot.send_message(t, "💊 Doridan himoya ishladi, uxlamading")
                    except Exception: pass
                else:
                    blocked.add(t)
        acts = {uid: t for uid, t in g["actions"].items() if uid not in blocked and g["players"][uid]["alive"]}
        heal = next((t for uid, t in acts.items() if g["players"][uid]["role"]["ability"] == "heal"), None)
        g["last_heal"] = heal
        for uid, t in acts.items():
            ability = g["players"][uid]["role"]["ability"]
            if ability == "watch":
                visitors = [g["players"][u]["name"] for u, target in acts.items() if target == t and u != uid]
                try: await bot.send_message(uid, f"🧙‍♂️ {g['players'][t]['name']}ga kelganlar: " + (", ".join(visitors) or "hech kim"))
                except Exception: pass
            if ability == "gift":
                add(t, 20)
                try: await bot.send_message(t, "🎅🏻 Alikhanov senga 🪙 20 berdi")
                except Exception: pass
            if ability == "check":
                advokat = any(g["players"][u]["role"]["ability"] == "advokat" and target == t
                              for u, target in acts.items())
                hidden = advokat
                if qty(t, "maska") > 0:
                    give_item(t, "maska", -1); hidden = True
                elif qty(t, "hujjat") > 0:
                    give_item(t, "hujjat", -1); hidden = True
                side = "🤵🏻 Mafiya" if g["players"][t]["role"]["side"] == "mafia" and not hidden else "👨🏼 Tinch"
                try: await bot.send_message(uid, f"🕵🏼 Tekshiruv: {g['players'][t]['name']} - {side}")
                except Exception: pass
        mafia_targets = [t for uid, t in acts.items()
                         if g["players"][uid]["role"]["side"] == "mafia" and g["players"][uid]["role"]["ability"] == "kill"]
        don_target = next((t for uid, t in acts.items() if g["players"][uid]["role"]["name"] == "Don"), None)
        targets = []
        if don_target:
            targets.append((don_target, "mafia"))
        elif mafia_targets:
            targets.append((max(set(mafia_targets), key=mafia_targets.count), "mafia"))
        for uid, t in acts.items():
            role = g["players"][uid]["role"]
            if role["side"] == "solo" and role["ability"] == "kill":
                targets.append((t, "solo"))
            if role["ability"] == "curse":
                targets.append((t, "curse"))
            if role["ability"] == "none" and qty(uid, "miltiq") > 0:
                give_item(uid, "miltiq", -1); targets.append((t, "miltiq"))
            elif role["ability"] == "none" and qty(uid, "aqlli_oq") > 0:
                give_item(uid, "aqlli_oq", -1)
                if g["players"][t]["role"]["side"] == "mafia":
                    targets.append((t, "miltiq"))
                else:
                    try: await bot.send_message(uid, "🎯 Aqlli o'q: u mafiya emas, o'q bo'sh ketdi")
                    except Exception: pass
        dead_any = False
        for target, kind in targets:
            if not g["players"][target]["alive"] or target == heal:
                continue
            saved = False
            for item, kinds in [("himoya", ("mafia", "solo", "curse", "miltiq")),
                                ("qotil_himoya", ("solo",)), ("geroy_himoya", ("mafia",)),
                                ("verbana", ("solo",))]:
                if kind in kinds and qty(target, item) > 0:
                    give_item(target, item, -1); saved = True; break
            if saved:
                await bot.send_message(chat_id, f"🛡 {g['players'][target]['name']} himoya bilan tirik qoldi"); continue
            bomb = g["players"][target]["role"]["ability"] == "bomb"
            await kill_player(chat_id, g, target); dead_any = True
            if bomb:
                for k in [uid for uid, t in acts.items() if t == target and g["players"][uid]["alive"]]:
                    await kill_player(chat_id, g, k, "portlab o'ldi")
        if not dead_any:
            await bot.send_message(chat_id, "☀️ Tun tinch o'tdi, hech kim o'lmadi")
        if winner(g):
            await finish(chat_id, g, winner(g)); return
        # ---------- KUN ----------
        g["phase"] = "day"
        alive_names = "\n".join(f"{i+1}. {p['name']}" for i, p in enumerate(alive(g).values()))
        await bot.send_message(chat_id, f"☀️ Kun boshlandi, {setting('day')} soniya muhokama.\n\nTiriklar:\n{alive_names}")
        await asyncio.sleep(int(setting("day")))
        if chat_id not in games: return
        g = games[chat_id]
        # ---------- OVOZ BERISH ----------
        g["votes"] = {}
        g["phase"] = "vote"
        rows = [[(p["name"], f"vote:{chat_id}:{uid}")] for uid, p in alive(g).items()]
        await bot.send_message(chat_id, f"🗳 Ovoz berish, {setting('vote')} soniya. Kimni osamiz?", reply_markup=ikb(rows))
        await asyncio.sleep(int(setting("vote")))
        if chat_id not in games: return
        g = games[chat_id]
        if g["votes"]:
            counts = {}
            for t in g["votes"].values():
                if g["players"][t]["alive"]:
                    counts[t] = counts.get(t, 0) + 1
            top_votes = max(counts.values())
            leaders = [t for t, n in counts.items() if n == top_votes]
            if len(leaders) > 1:
                await bot.send_message(chat_id, "🗳 Ovozlar teng bo'ldi, hech kim osilmadi")
            else:
                target = leaders[0]
                await bot.send_message(chat_id, f"🗳 {g['players'][target]['name']} {top_votes} ovoz oldi")
                if g["players"][target]["role"]["ability"] == "suicide":
                    await kill_player(chat_id, g, target, "osildi")
                    add(target, int(setting("win_coin")), int(setting("win_diamond")))
                    await bot.send_message(chat_id, "🤦🏼 Suidsid yutdi, mukofot oldi!")
                elif qty(target, "osish") > 0:
                    give_item(target, "osish", -1)
                    await bot.send_message(chat_id, f"⚖️ {g['players'][target]['name']} osishdan himoya ishlatdi, tirik qoldi")
                else:
                    await kill_player(chat_id, g, target, "osildi")
        else:
            await bot.send_message(chat_id, "🗳 Hech kim ovoz bermadi, hech kim osilmadi")
        if winner(g):
            await finish(chat_id, g, winner(g)); return

@dp.callback_query(F.data.startswith("act:"))
async def act(cb: CallbackQuery):
    _, chat_id, target = cb.data.split(":"); chat_id, target = int(chat_id), int(target)
    g = games.get(chat_id)
    if not g or cb.from_user.id not in alive(g) or g.get("phase") != "night":
        await cb.answer("Hozir harakat qilib bo'lmaydi", show_alert=True); return
    role = g["players"][cb.from_user.id]["role"]
    if role["ability"] == "heal" and g["last_heal"] == target:
        await cb.answer("Ketma-ket bitta odamni davolay olmaysan", show_alert=True); return
    g["actions"][cb.from_user.id] = target
    if role["side"] == "mafia":
        for uid, p in alive(g).items():
            if p["role"]["side"] == "mafia" and uid != cb.from_user.id:
                try: await bot.send_message(uid, f"🤵🏻 {cb.from_user.first_name} o'lja tanladi: {g['players'][target]['name']}")
                except Exception: pass
    await cb.answer("Tanlandi ✅")

@dp.callback_query(F.data.startswith("vote:"))
async def vote(cb: CallbackQuery):
    _, chat_id, target = cb.data.split(":"); chat_id, target = int(chat_id), int(target)
    g = games.get(chat_id)
    if not g or cb.from_user.id not in alive(g) or g.get("phase") != "vote":
        await cb.answer("Ovoz berolmaysan", show_alert=True); return
    g["votes"][cb.from_user.id] = target
    await cb.answer("Ovozing qabul qilindi ✅")

# ---------- AUKSION ----------
@dp.message(Command("auction"))
async def auction_cmd(m: Message):
    if m.chat.type == "private":
        await m.answer("🔨 Auksion guruhda /auction bilan boshlanadi"); return
    if m.chat.id in auctions:
        await m.answer("🔨 Auksion allaqachon ketayapti"); return
    rows = [[(name, f"auc_item:{m.chat.id}:{k}")] for k, name in SHOP.items() if qty(m.from_user.id, k) > 0]
    if not rows:
        await m.answer("Senda auksionga qo'yadigan narsa yo'q"); return
    try:
        await bot.send_message(m.from_user.id, "🔨 O'zingda bor narsani tanla:", reply_markup=ikb(rows))
        await m.answer("🔨 Auksion sozlash botga yuborildi")
    except Exception:
        await m.answer("Avval botga /start yoz")

@dp.callback_query(F.data.startswith("auc_item:"))
async def auc_item(cb: CallbackQuery):
    _, chat_id, item = cb.data.split(":"); chat_id = int(chat_id)
    if chat_id in auctions:
        await cb.answer("Auksion ketayapti", show_alert=True); return
    if qty(cb.from_user.id, item) < 1:
        await cb.answer("Bu narsa senda yo'q", show_alert=True); return
    wait[cb.from_user.id] = f"auc_setup:{chat_id}:{item}"
    await cb.message.answer("Valyuta, boshlang'ich narx va vaqtni yoz.\nMisol: coin 100 60\nyoki: diamond 5 120")
    await cb.answer()

def auction_text(a):
    icon = "💎" if a["currency"] == "diamond" else "💶"
    bidder = a["bidder_name"] or "hali yo'q"
    return (f"🔨 Auksion: {SHOP[a['item']]}\nSotuvchi: {a['seller_name']}\n"
            f"Eng katta tikish: {bidder} - {icon} {a['price']}")

def auction_kb(chat_id):
    return ikb([[("+10", f"bid:{chat_id}:10"), ("+50", f"bid:{chat_id}:50"), ("+100", f"bid:{chat_id}:100")],
                [("✍️ Maxsus", f"bid_custom:{chat_id}")]])

@dp.callback_query(F.data.startswith("bid_custom:"))
async def bid_custom(cb: CallbackQuery):
    chat_id = int(cb.data.split(":")[1])
    if chat_id not in auctions:
        await cb.answer("Auksion tugagan", show_alert=True); return
    wait[cb.from_user.id] = f"bid_custom:{chat_id}"
    try:
        await bot.send_message(cb.from_user.id, "✍️ Stavkangni yoz, hozirgi narxdan katta bo'lsin:")
        await cb.answer("Botga yoz")
    except Exception:
        await cb.answer("Avval botga /start yoz", show_alert=True)

@dp.callback_query(F.data.startswith("bid:"))
async def bid(cb: CallbackQuery):
    _, chat_id, amount = cb.data.split(":"); chat_id, amount = int(chat_id), int(amount)
    await place_bid(chat_id, cb.from_user, None, amount, cb)

async def place_bid(chat_id, bidder_user, exact, plus, cb=None):
    a = auctions.get(chat_id)
    if not a:
        if cb: await cb.answer("Auksion tugagan", show_alert=True)
        return False
    if bidder_user.id == a["seller"]:
        if cb: await cb.answer("O'zingnikiga tika olmaysan", show_alert=True)
        return False
    new_price = exact if exact is not None else a["price"] + plus
    if new_price <= a["price"]:
        if cb: await cb.answer("Stavka hozirgi narxdan katta bo'lsin", show_alert=True)
        return False
    if user(bidder_user.id)[a["currency"]] < new_price:
        if cb: await cb.answer("❌ Balansing yetmaydi", show_alert=True)
        return False
    a["price"], a["bidder"], a["bidder_name"] = new_price, bidder_user.id, bidder_user.first_name
    try:
        await bot.edit_message_text(auction_text(a), chat_id=chat_id, message_id=a["msg_id"],
                                    reply_markup=auction_kb(chat_id))
    except Exception:
        pass
    if cb: await cb.answer("Tikding ✅")
    return True

async def auction_finish(chat_id, seconds):
    await asyncio.sleep(seconds)
    a = auctions.pop(chat_id, None)
    if not a:
        return
    if not a["bidder"] or user(a["bidder"])[a["currency"]] < a["price"] or qty(a["seller"], a["item"]) < 1:
        await bot.send_message(chat_id, "🔨 Auksion tugadi, hech kim olmadi"); return
    if a["currency"] == "diamond":
        add(a["bidder"], 0, -a["price"]); add(a["seller"], 0, a["price"])
    else:
        add(a["bidder"], -a["price"]); add(a["seller"], a["price"])
    give_item(a["seller"], a["item"], -1); give_item(a["bidder"], a["item"])
    icon = "💎" if a["currency"] == "diamond" else "💶"
    await bot.send_message(chat_id, f"🔨 {SHOP[a['item']]} {icon} {a['price']} ga {a['bidder_name']}ga sotildi!")
    try: await bot.send_message(a["bidder"], f"🔨 Auksionda yutding!\n{SHOP[a['item']]} olding, {icon} {a['price']} yechildi")
    except Exception: pass
    try: await bot.send_message(a["seller"], f"🔨 Auksioning sotildi!\n{SHOP[a['item']]} {icon} {a['price']} ga {a['bidder_name']} oldi, pul balansingga tushdi")
    except Exception: pass
        
# ---------- ADMIN PANEL ----------
@dp.message(Command("admin"))
async def admin_cmd(m: Message):
    if not is_admin(m.from_user.id):
        await m.answer("👑 Faqat admin"); return
    await m.answer("👑 Admin panel", reply_markup=admin_kb())

@dp.message(F.text == "⬅️ Orqaga")
async def back(m: Message):
    await m.answer("Menyu", reply_markup=main_kb())

@dp.message(F.text == "⚙️ Sonlar")
async def numbers(m: Message):
    if not is_admin(m.from_user.id): return
    labels = [("🌙 Tun", "night"), ("☀️ Kun", "day"), ("🗳 Ovoz", "vote"), ("👥 Kamida o'yinchi", "min_players"),
              ("👥 Referal coin", "ref_coin"), ("👥 Referal almaz", "ref_diamond"),
              ("🏆 Yutuq coin", "win_coin"), ("🏆 Yutuq almaz", "win_diamond")]
    rows = [[(f"{t}: {setting(k)}", "setnum:" + k)] for t, k in labels]
    await m.answer("⚙️ Sonlar, o'zgartirish uchun bos:", reply_markup=ikb(rows))

@dp.callback_query(F.data.startswith("setnum:"))
async def setnum(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): return
    wait[cb.from_user.id] = "setnum:" + cb.data.split(":")[1]
    await cb.message.answer("Yangi sonni yoz:")
    await cb.answer()

@dp.message(F.text == "🛒 Do'kon narxi")
async def prices_menu(m: Message):
    if not is_admin(m.from_user.id): return
    rows = [[(f"{name}: {cur_icon(k)}{price(k)}", "setprice:" + k)] for k, name in SHOP.items()]
    await m.answer("🛒 Narxni o'zgartirish uchun bos:", reply_markup=ikb(rows))

@dp.callback_query(F.data.startswith("setprice:"))
async def setprice(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): return
    wait[cb.from_user.id] = "setprice:" + cb.data.split(":")[1]
    await cb.message.answer("Yangi narxni yoz:")
    await cb.answer()

@dp.message(F.text == "🎭 Rollar")
async def roles_menu(m: Message):
    if not is_admin(m.from_user.id): return
    rows = c.execute("SELECT * FROM roles").fetchall()
    text = "\n".join(f"{'✅' if r['enabled'] else '❌'} {r['emoji']} {r['name']} | {r['side']} | {r['ability']} | {r['min_players']}+" for r in rows)
    await m.answer(text, reply_markup=ikb([
        [("➕ Rol yaratish", "role_add"), ("✏️ Rol edit", "role_edit")],
        [("🔛 Yoqish/o'chirish", "role_toggle"), ("🗑 Rol o'chirish", "role_del")]]))

@dp.callback_query(F.data.in_({"role_add", "role_edit", "role_toggle", "role_del"}))
async def role_ask(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): return
    wait[cb.from_user.id] = cb.data
    hints = {
        "role_add": "Shunaqa yoz:\nNomi | emoji | tomon | qobiliyat | nechta o'yinchidan\nMisol: Geroy | 🔰 | town | kill | 8\nTomon: mafia, town, solo\nQobiliyat: kill, check, heal, block, sleep, watch, gift, bomb, curse, advokat, suicide, copy, none",
        "role_edit": "Edit ham xuddi shunaqa, nomi eski rol nomi bo'lsin:\nNomi | emoji | tomon | qobiliyat | nechta o'yinchidan",
        "role_toggle": "Rol nomini yoz, yoqilgan bo'lsa o'chadi, o'chgan bo'lsa yoqiladi:",
        "role_del": "O'chiriladigan rol nomini yoz:"}
    await cb.message.answer(hints[cb.data])
    await cb.answer()

@dp.message(F.text.in_({"📢 Kanal", "📣 Hammaga xabar",
                        "🪙 Kripto hamyon", "👤 Profil matni", "➕ Admin qo'shish",
                        "🏆 Yutuq matni"}))
async def admin_ask(m: Message):
    if not is_admin(m.from_user.id): return
    wait[m.from_user.id] = "admin:" + m.text
    hints = {"📢 Kanal": "@kanal yoz",
             "📣 Hammaga xabar": "Xabarni yoz", "🪙 Kripto hamyon": "Hamyon manzilini yoz",
             "👤 Profil matni": "Profil matnini yoz. {name} {id} {coin} {diamond} {wins} {games} ishlatsa bo'ladi",
             "🏆 Yutuq matni": "Yutuq matnini yoz. {coin} {diamond} {name} {dollar} {olmos} {himoya} {hujjat} {osish} {geroy} {pichoq} {wins} {games} {role} ishlatsa bo'ladi",
             "➕ Admin qo'shish": "User ID yoz"}
    await m.answer(hints[m.text])

@dp.message(F.text == "📊 Statistika")
async def stats(m: Message):
    if not is_admin(m.from_user.id): return
    n = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    await m.answer(f"📊 Userlar: {n}\n🎮 O'yinlar: {len(games)}\n🔨 Auksionlar: {len(auctions)}")

@dp.message(F.text == "👤 Userlar")
async def users_list(m: Message):
    if not is_admin(m.from_user.id): return
    rows = c.execute("SELECT id,name,coin,diamond FROM users LIMIT 50").fetchall()
    await m.answer("\n".join(f"{r['id']} {r['name']} 🪙{r['coin']} 💎{r['diamond']}" for r in rows) or "Bo'sh",
                   reply_markup=ikb([[("💎 Almaz berish", "give_admin:diamond"),
                                       ("🪙 Coin berish", "give_admin:coin"),
                                       ("🎭 Rol berish", "give_admin:role")]]))

@dp.callback_query(F.data.startswith("give_admin:"))
async def give_admin_ask(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): return
    kind = cb.data.split(":")[1]
    wait[cb.from_user.id] = "give_admin:" + kind
    await cb.message.answer("ID va son yoz. Misol: 123456 100" if kind != "role"
                            else "ID va rol itemi yoz. Misol: 123456 rol_don")
    await cb.answer()

# ---------- MATN ----------
@dp.message(F.text)
async def text_handler(m: Message):
    action = wait.pop(m.from_user.id, None)
    if action and action.startswith("auc_setup:"):
        _, chat_id, item = action.split(":"); chat_id = int(chat_id)
        p = m.text.split()
        if len(p) == 3 and p[0] in ("coin", "diamond") and p[1].isdigit() and p[2].isdigit() and qty(m.from_user.id, item) > 0 and chat_id not in auctions:
            auctions[chat_id] = {"seller": m.from_user.id, "seller_name": m.from_user.first_name,
                                 "item": item, "currency": p[0], "price": int(p[1]),
                                 "bidder": None, "bidder_name": None}
            sent = await bot.send_message(chat_id, auction_text(auctions[chat_id]) + f"\n⏱ {p[2]} soniya",
                                          reply_markup=auction_kb(chat_id))
            auctions[chat_id]["msg_id"] = sent.message_id
            asyncio.create_task(auction_finish(chat_id, int(p[2])))
            await m.answer("✅ Auksion guruhga tashlandi")
        else:
            await m.answer("Xato. Misol: coin 100 60")
        return
    if action and action.startswith("bid_custom:"):
        chat_id = int(action.split(":")[1])
        if m.text.strip().isdigit():
            ok = await place_bid(chat_id, m.from_user, int(m.text.strip()), None)
            await m.answer("Tikding ✅" if ok else "❌ Qo'yilmadi, narxdan katta va balansing yetadigan son yoz")
        else:
            await m.answer("Faqat son yoz")
        return
    if action == "bonus" and m.chat.type == "private":
        r = c.execute("SELECT * FROM bonus WHERE code=?", (m.text.strip(),)).fetchone()
        if not r:
            await m.answer("❌ Kod topilmadi"); return
        try:
            c.execute("INSERT INTO used_bonus VALUES(?,?)", (m.from_user.id, r["code"])); db.commit()
        except sqlite3.IntegrityError:
            await m.answer("Bu kodni ishlatgansan"); return
        add(m.from_user.id, r["coin"], r["diamond"])
        await m.answer(f"🎁 Olding: 🪙 {r['coin']} + 💎 {r['diamond']}"); return
    if action and action.startswith("setnum:") and is_admin(m.from_user.id):
        if m.text.strip().isdigit():
            set_setting(action.split(":")[1], m.text.strip())
            await m.answer("✅ Saqlandi")
        else:
            await m.answer("Faqat son yoz")
        return
    if action and action.startswith("setprice:") and is_admin(m.from_user.id):
        if m.text.strip().isdigit():
            c.execute("INSERT OR REPLACE INTO prices VALUES(?,?)",
                      (action.split(":")[1], int(m.text.strip()))); db.commit()
            await m.answer("✅ Narx saqlandi")
        else:
            await m.answer("Faqat son yoz")
        return
    if action in ("role_add", "role_edit") and is_admin(m.from_user.id):
        p = [x.strip() for x in m.text.split("|")]
        if len(p) == 5 and p[4].isdigit() and p[2] in ("mafia", "town", "solo"):
            c.execute("INSERT OR REPLACE INTO roles VALUES(?,?,?,?,?,1)",
                      (p[0], p[1], p[2], p[3], int(p[4]))); db.commit()
            await m.answer("✅ Rol saqlandi")
        else:
            await m.answer("Xato yozding, misolga qarab yoz")
        return
    if action == "role_toggle" and is_admin(m.from_user.id):
        c.execute("UPDATE roles SET enabled=1-enabled WHERE name=?", (m.text.strip(),)); db.commit()
        await m.answer("✅ O'zgartirildi"); return
    if action == "role_del" and is_admin(m.from_user.id):
        c.execute("DELETE FROM roles WHERE name=?", (m.text.strip(),)); db.commit()
        await m.answer("🗑 O'chirildi"); return
    if action and action.startswith("give_admin:") and is_admin(m.from_user.id):
        p = m.text.split(); kind = action.split(":")[1]
        if len(p) == 2 and p[0].isdigit():
            uid = int(p[0]); user(uid)
            if kind == "coin" and p[1].lstrip("-").isdigit(): add(uid, int(p[1]))
            elif kind == "diamond" and p[1].lstrip("-").isdigit(): add(uid, 0, int(p[1]))
            elif kind == "role" and p[1] in SHOP: give_item(uid, p[1])
            else:
                await m.answer("Xato yozding"); return
            await m.answer("✅ Berildi")
            given = {"coin": f"🪙 {p[1]} coin", "diamond": f"💎 {p[1]} almaz"}.get(kind, SHOP.get(p[1], p[1]))
            try: await bot.send_message(uid, f"🎁 Admin senga berdi: {given}")
            except Exception: pass
        else:
            await m.answer("Xato yozding")
        return
    if action and action.startswith("admin:") and is_admin(m.from_user.id):
        kind = action[6:]
        if kind == "📢 Kanal":
            c.execute("INSERT OR IGNORE INTO channels VALUES(?)", (m.text.strip(),)); db.commit()
            await m.answer("✅ Kanal qo'shildi")
        elif kind == "🎁 Bonus kod":
            p = m.text.split()
            if len(p) == 3 and p[1].isdigit() and p[2].isdigit():
                c.execute("INSERT OR REPLACE INTO bonus VALUES(?,?,?)", (p[0], int(p[1]), int(p[2]))); db.commit()
                await m.answer("✅ Bonus yaratildi")
            else:
                await m.answer("Xato. Misol: START 100 5")
        elif kind == "🪙 Kripto hamyon":
            set_setting("wallet", m.text.strip())
            await m.answer("✅ Hamyon saqlandi")
        elif kind == "👤 Profil matni":
            set_setting("profile_text", m.text)
            await m.answer("✅ Profil matni saqlandi")
        elif kind == "🏆 Yutuq matni":
            set_setting("win_text", m.text)
            await m.answer("✅ Yutuq matni saqlandi")
        elif kind == "➕ Admin qo'shish":
            if m.text.strip().isdigit():
                c.execute("INSERT OR IGNORE INTO admins VALUES(?)", (int(m.text.strip()),)); db.commit()
                await m.answer("✅ Admin qo'shildi")
            else:
                await m.answer("Faqat ID yoz")
        elif kind == "📣 Hammaga xabar":
            sent = 0
            for (uid,) in c.execute("SELECT id FROM users").fetchall():
                try:
                    await bot.send_message(uid, m.text); sent += 1
                except Exception: pass
            await m.answer(f"✅ {sent} kishiga yuborildi")
        return
    # O'yin ichida: o'lganlar va tun
    g = games.get(m.chat.id)
    if g and g["started"] and m.from_user.id in g["players"]:
        if not g["players"][m.from_user.id]["alive"]:
            if m.from_user.id in g["last_word"]:
                g["last_word"].discard(m.from_user.id)
                return
            try: await m.delete()
            except Exception: pass
        elif g.get("phase") == "night":
            try: await m.delete()
            except Exception: pass

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
