# MYTH MAFIYA - FINAL - FADEHOST - GAPLASHGANIMIZDEK
# Flask YO'Q, Port YO'Q, Cheklov YO'Q!

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import random, json, os, datetime

# ===== ENVIRONMENT - FAQAT 2 TA! =====
BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = os.environ.get("ADMIN_ID")
ADMINS = [int(x) for x in ADMIN_ID.split(",")] if ADMIN_ID else []
bot = telebot.TeleBot(BOT_TOKEN)

DATA = "/data" if os.path.exists("/data") else "."
def path(n): return os.path.join(DATA, n)
def load(n, d):
    p = path(n)
    return json.load(open(p)) if os.path.exists(p) else d

users = load("users.json", {})
channels = load("channels.json", []) # CHEKLOV YO'Q! XOHLAGANCHA!
promos = load("promo.json", {"MYTH777": 100})
sett = load("settings.json", {"bonus1": 10, "bonus7": 100, "ref_tanga": 30, "ref_olmoz": 2, "min_players": 6, "win_tanga": 50, "win_olmoz": 5})

def save():
    json.dump(users, open(path("users.json"),"w"))
    json.dump(channels, open(path("channels.json"),"w"))
    json.dump(promos, open(path("promo.json"),"w"))
    json.dump(sett, open(path("settings.json"),"w"))

def get_user(uid, name=""):
    uid = str(uid)
    if uid not in users:
        users[uid] = {"name": name, "tanga": 100, "olmoz": 5, "win": 0, "day": 0, "last": "", "ref": 0, "role_buy": None}
        save()
    return users[uid]

ROLES = {
    "oddiy": ("👤 Oddiy Odam", 0, 0), "mafiya": ("🔪 Mafiya", 0, 0),
    "don": ("👑 DON", 0, 10), "doktor": ("👨‍⚕️ Doktor", 100, 0),
    "sherif": ("🕵️ Sherif", 150, 0), "advokat": ("👨‍⚖️ Advokat", 120, 0),
    "bomba": ("💣 Bomba", 200, 0), "manyak": ("🤡 Manyak", 0, 12),
    "vampir": ("🧛 Vampir", 0, 15), "farishta": ("😇 Farishta", 0, 20),
    "qoriqchi": ("🦸 Qo'riqchi", 180, 0), "qiz": ("💃 Qiz", 150, 0),
    "folbin": ("🔮 Folbin", 200, 0), "jurnalist": ("📰 Jurnalist", 170, 0),
    "qabr": ("🪦 Qabr Qazuvchi", 130, 0),
}

game = {"on": False, "chat": None, "players": {}, "phase": "", "votes": {}, "night": {}, "day_num": 0}
wait = {}

def main_kb():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🎮  O'YINGA QO'SHILISH  ", callback_data="join"))
    kb.add(InlineKeyboardButton("🛒  DO'KON - ROL SOTIB OLISH  ", callback_data="shop"))
    kb.add(InlineKeyboardButton("👤  MENING PROFILIM  ", callback_data="profile"))
    kb.add(InlineKeyboardButton("🏆  TOP O'YINCHILAR  ", callback_data="top"))
    kb.add(InlineKeyboardButton("🎁  KUNLIK BONUSNI OLISH  ", callback_data="bonus"))
    kb.add(InlineKeyboardButton("🎁  PROMO-KOD KIRITISH  ", callback_data="promo"))
    return kb

def admin_kb():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("💰  PUL BERISH  ", callback_data="a_money"))
    kb.add(InlineKeyboardButton("🎭  ROL QO'SHISH / O'CHIRISH  ", callback_data="a_role"))
    kb.add(InlineKeyboardButton("🎁  BONUSNI BOSHQARISH  ", callback_data="a_bonus"))
    kb.add(InlineKeyboardButton("📢  MAJBURIY OBUNA - XOHLAGANCHA KANAL  ", callback_data="a_sub"))
    kb.add(InlineKeyboardButton("🎁  PROMO-KOD YARATISH  ", callback_data="a_promo"))
    kb.add(InlineKeyboardButton("📢  HAMMAGA XABAR YUBORISH  ", callback_data="a_xabar"))
    kb.add(InlineKeyboardButton("⚙️  O'YIN SOZLAMALARI - MINIMALKA  ", callback_data="a_settings"))
    kb.add(InlineKeyboardButton("🚫  BAN QILISH  ", callback_data="a_ban"))
    kb.add(InlineKeyboardButton("📊  STATISTIKA  ", callback_data="a_stat"))
    kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="back"))
    return kb

def sub_kb():
    kb = InlineKeyboardMarkup()
    for ch in channels:
        kb.add(InlineKeyboardButton(f"📢  {ch} - OBUNA BO'LISH  ", url=f"https://t.me/{ch.replace('@','')}"))
    kb.add(InlineKeyboardButton("✅  TEKSHIRISH  ", callback_data="check_sub"))
    return kb

def check_sub(uid):
    if not channels: return True
    for ch in channels:
        try:
            if bot.get_chat_member(ch, uid).status in ["left","kicked"]:
                return False
        except: continue
    return True

def alive():
    return {k:v for k,v in game["players"].items() if v["alive"]}

def send_all(text, kb=None):
    for pid in alive():
        try: bot.send_message(pid, text, reply_markup=kb)
        except: pass
    if game["chat"]:
        try: bot.send_message(game["chat"], text, reply_markup=kb)
        except: pass

def check_win():
    al = alive()
    maf = [p for p in al.values() if p["role"] in ["mafiya","don","manyak","vampir"]]
    odd = [p for p in al.values() if p["role"] not in ["mafiya","don","manyak","vampir"]]
    if not maf:
        for pid in al:
            u = get_user(pid); u["win"] += 1; u["tanga"] += sett["win_tanga"]; u["olmoz"] += sett["win_olmoz"]
        save(); send_all(f"🎉 ODDIY ODAMLAR YUTDI!\n\nHar biriga +{sett['win_tanga']} 🪙 +{sett['win_olmoz']} 💎"); game["on"] = False; game["players"] = {}; return True
    if len(maf) >= len(odd):
        for pid in al:
            if game["players"][pid]["role"] in ["mafiya","don","manyak","vampir"]:
                u = get_user(pid); u["win"] += 1; u["tanga"] += sett["win_tanga"]; u["olmoz"] += sett["win_olmoz"]
        save(); send_all(f"🔪 MAFIYA YUTDI!\n\nMafiya jamoasiga +{sett['win_tanga']} 🪙 +{sett['win_olmoz']} 💎"); game["on"] = False; game["players"] = {}; return True
    return False

# ===== START =====
@bot.message_handler(commands=['start'])
def start(m):
    u = get_user(m.from_user.id, m.from_user.first_name)
    a = m.text.split()
    if len(a) > 1 and a[1] in users and a[1] != str(m.from_user.id):
        users[a[1]]["tanga"] += sett["ref_tanga"]; users[a[1]]["olmoz"] += sett["ref_olmoz"]; users[a[1]]["ref"] += 1; save()
    if not check_sub(m.from_user.id):
        bot.send_message(m.chat.id, "⚠️ O'ynash uchun avval hamma kanalga obuna bo'l!", reply_markup=sub_kb()); return
    bot.send_message(m.chat.id, f"🔥 MYTH MAFIYA GA XUSH KELIBSIZ!\n\n👤 {u['name']}\n🪙 Tanga: {u['tanga']}\n💎 Olmoz: {u['olmoz']}\n🏆 Yutgan: {u['win']} ta", reply_markup=main_kb())

@bot.message_handler(commands=['admin'])
def admin(m):
    if m.from_user.id not in ADMINS: bot.reply_to(m, "Sen Admin emassan! ⛔"); return
    bot.send_message(m.chat.id, "👑 ADMIN PANEL - MYTH MAFIYA", reply_markup=admin_kb())

@bot.message_handler(func=lambda m: m.from_user.id in wait)
def wait_handler(m):
    w = wait.pop(m.from_user.id)
    if w == "min":
        try: sett["min_players"] = int(m.text); save(); bot.reply_to(m, f"✅ Minimalka: {sett['min_players']} ta!")
        except: bot.reply_to(m, "Faqat raqam yoz! Masalan: 6")
    elif w == "xabar":
        cnt = 0
        for uid in list(users.keys()):
            try: bot.send_message(uid, f"📢 MYTH MAFIYA XABARI!\n\n{m.text}"); cnt += 1
            except: pass
        bot.reply_to(m, f"✅ {cnt} ta odamga yuborildi!")
    elif w == "promo":
        try:
            code, val = m.text.split(); promos[code.upper()] = int(val); save(); bot.reply_to(m, f"✅ Promo: {code.upper()} = +{val} 🪙")
        except: bot.reply_to(m, "Xato! Masalan: BONUS100 100")
    elif w == "money":
        try:
            u = get_user(m.from_user.id); u["tanga"] += int(m.text); save(); bot.reply_to(m, f"✅ +{m.text} tanga!")
        except: bot.reply_to(m, "Faqat raqam!")

# ===== O'YIN =====
@bot.message_handler(commands=['join'])
def join_cmd(m):
    if game["on"]: bot.reply_to(m, "O'yin allaqachon boshlangan!"); return
    if m.from_user.id in game["players"]: bot.reply_to(m, "Sen allaqachon o'yindasan!"); return
    game["players"][m.from_user.id] = {"name": m.from_user.first_name, "role": None, "alive": True}
    game["chat"] = m.chat.id
    bot.reply_to(m, f"✅ Qo'shilding {m.from_user.first_name}!\nHozir {len(game['players'])} ta odam.\nMinimalka: {sett['min_players']} ta\nBoshlash: /start_game")

@bot.message_handler(commands=['start_game'])
def start_game(m):
    if len(game["players"]) < sett["min_players"]:
        bot.reply_to(m, f"Kamida {sett['min_players']} kishi kerak! Hozir {len(game['players'])} ta."); return
    n = len(game["players"])
    roles_list = ["mafiya","mafiya","don","doktor","sherif"] + ["oddiy"]*(n-5)
    if n >= 8: roles_list += ["manyak"]
    if n >= 10: roles_list += ["vampir","advokat"]
    if n >= 12: roles_list += ["bomba","folbin"]
    random.shuffle(roles_list)
    for (pid, p), r in zip(game["players"].items(), roles_list):
        buy = users.get(str(pid), {}).get("role_buy")
        if buy: r = buy
        p["role"] = r
        try: bot.send_message(pid, f"🎭 SENING ROLING: {ROLES[r][0]}\n\nHech kimga aytma! 🤫")
        except: pass
    game["on"] = True; game["day_num"] = 1
    send_all(f"🎮 O'YIN BOSHLANDI! {n} ta odam!\n\n🌙 1-KECHA BOSHLANDI!\nMafiya, Doktor, Sherif - o'z ishini qilsin!")
    start_night()

def start_night():
    game["phase"] = "night"; game["night"] = {}; game["votes"] = {}
    kb = InlineKeyboardMarkup()
    for pid, p in alive().items():
        kb.add(InlineKeyboardButton(f"🎯 {p['name']}", callback_data=f"night_{pid}"))
    for pid, p in alive().items():
        if p["role"] in ["mafiya","don"]:
            try: bot.send_message(pid, "🌙 KECHA - Kimni o'ldirasan? Tanla!", reply_markup=kb)
            except: pass
        if p["role"] == "doktor":
            try: bot.send_message(pid, "👨‍⚕️ KECHA - Kimni davolaysan? Tanla!", reply_markup=kb)
            except: pass
        if p["role"] == "sherif":
            try: bot.send_message(pid, "🕵️ KECHA - Kimni tekshirasan? Tanla!", reply_markup=kb)
            except: pass
    send_all("🌙 KECHA BO'LYAPTI... 30 soniya kuting!")

def finish_night():
    if game["phase"] != "night": return
    night = game["night"]
    killed = night.get("mafiya")
    healed = night.get("doktor")
    if killed and killed != healed:
        game["players"][killed]["alive"] = False
        # Bomba portlashi
        if game["players"][killed]["role"] == "bomba":
            send_all(f"💣 BOMBA PORTLADI! {game['players'][killed]['name']} o'ldi va Mafiyani ham olib ketdi!")
            # Mafiyani ham o'ldiramiz - birinchi mafiyani topamiz
            for pid, p in alive().items():
                if p["role"] in ["mafiya","don"]:
                    p["alive"] = False; break
        else:
            send_all(f"☀️ KUNDUZ BO'LDI!\n\n💀 Kecha {game['players'][killed]['name']} o'ldi! Roli: {ROLES[game['players'][killed]['role']][0]}")
    else:
        send_all("☀️ KUNDUZ BO'LDI!\n\n😇 Kecha hech kim o'lmadi! Doktor davoladi!")
    if check_win(): return
    start_day()

def start_day():
    game["phase"] = "day"; game["votes"] = {}
    kb = InlineKeyboardMarkup()
    for pid, p in alive().items():
        kb.add(InlineKeyboardButton(f"🗳️ {p['name']} - CHIQARISH", callback_data=f"vote_{pid}"))
    send_all(f"☀️ {game['day_num']}-KUNDUZ - OVOZ BERISH!\n\nKimni o'yindan chiqaramiz? Ovoz ber!", reply_markup=kb)

def finish_day():
    if game["phase"] != "day": return
    if not game["votes"]:
        send_all("Hech kim ovoz bermadi! Kecha bo'ladi!"); game["day_num"] += 1; start_night(); return
    # Eng ko'p ovoz olgan
    target = max(game["votes"], key=game["votes"].get)
    game["players"][target]["alive"] = False
    send_all(f"🗳️ Ovoz bilan {game['players'][target]['name']} chiqarildi! Roli: {ROLES[game['players'][target]['role']][0]}")
    if check_win(): return
    game["day_num"] += 1
    send_all(f"🌙 {game['day_num']}-KECHA BOSHLANDI!")
    start_night()

# ===== CALLBACKLAR =====
@bot.callback_query_handler(func=lambda c: True)
def call(c):
    uid = str(c.from_user.id)
    u = get_user(c.from_user.id, c.from_user.first_name)
    d = c.data
    if d == "check_sub":
        if check_sub(c.from_user.id):
            bot.edit_message_text("✅ Obuna bo'lding! Endi o'ynay olasan!", c.message.chat.id, c.message.message_id, reply_markup=main_kb())
        else: bot.answer_callback_query(c.id, "Hali hamma kanalga obuna bo'lmading! ⚠️")
        return
    if d == "join":
        if c.from_user.id in game["players"]: bot.answer_callback_query(c.id, "Sen allaqachon o'yindasan!"); return
        game["players"][c.from_user.id] = {"name": c.from_user.first_name, "role": None, "alive": True}
        game["chat"] = c.message.chat.id
        bot.edit_message_text(f"✅ Qo'shilding! Hozir {len(game['players'])} ta. Minimalka: {sett['min_players']} ta", c.message.chat.id, c.message.message_id, reply_markup=main_kb())
        return
    if d.startswith("night_"):
        target = int(d[6:])
        role = game["players"].get(c.from_user.id, {}).get("role")
        if role in ["mafiya","don"]: game["night"]["mafiya"] = target
        elif role == "doktor": game["night"]["doktor"] = target
        elif role == "sherif":
            r = game["players"][target]["role"]
            bot.answer_callback_query(c.id, f"Bu odam: {ROLES[r][0]}")
            return
        bot.answer_callback_query(c.id, "Tanlading! ✅")
        # Hamma tanlasa - kechani tugatamiz
        if "mafiya" in game["night"] and "doktor" in game["night"]:
            finish_night()
        return
    if d.startswith("vote_"):
        target = int(d[5:])
        if c.from_user.id not in alive(): bot.answer_callback_query(c.id, "Sen o'lgansan!"); return
        game["votes"][target] = game["votes"].get(target, 0) + 1
        bot.answer_callback_query(c.id, "Ovoz berding! ✅")
        if len(game["votes"]) >= len(alive()):
            finish_day()
        return
    if d == "shop":
        kb = InlineKeyboardMarkup()
        for k, (name, t, o) in ROLES.items():
            price = f"{t} 🪙" if t else f"{o} 💎" if o else "TEKIN"
            kb.add(InlineKeyboardButton(f"{name} - {price}", callback_data=f"buy_{k}"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="back"))
        bot.edit_message_text("🛒 DO'KON - Qaysi rolni olasan?", c.message.chat.id, c.message.message_id, reply_markup=kb)
        return
    if d.startswith("buy_"):
        k = d[4:]; name, t, o = ROLES[k]
        if u["tanga"] < t or u["olmoz"] < o: bot.answer_callback_query(c.id, "Puling yetmaydi! ⚠️"); return
        u["tanga"] -= t; u["olmoz"] -= o; u["role_buy"] = k; save()
        bot.answer_callback_query(c.id, f"{name} ni sotib olding! 🎉")
        bot.edit_message_text(f"✅ {name} ni sotib olding!", c.message.chat.id, c.message.message_id, reply_markup=main_kb())
        return
    if d == "profile":
        bot.edit_message_text(f"👤 PROFILING:\n\nIsm: {u['name']}\n🪙 Tanga: {u['tanga']}\n💎 Olmoz: {u['olmoz']}\n🏆 Yutgan: {u['win']} ta\n👥 Do'st: {u['ref']} ta\n🔗 Referal: https://t.me/{bot.get_me().username}?start={uid}", c.message.chat.id, c.message.message_id, reply_markup=main_kb())
        return
    if d == "top":
        top = sorted(users.items(), key=lambda x: x[1]["win"], reverse=True)[:10]
        txt = "🏆 TOP 10:\n\n"
        for i, (k, v) in enumerate(top, 1): txt += f"{i}. {v['name']} - {v['win']} ta\n"
        bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=main_kb())
        return
    if d == "bonus":
        today = str(datetime.date.today())
        if u["last"] == today: bot.answer_callback_query(c.id, "Bugungi bonusni olding!"); return
        u["day"] = u["day"] + 1 if u["day"] < 7 else 1
        bonus = sett["bonus7"] if u["day"] == 7 else sett["bonus1"] + (u["day"]-1)*5
        u["tanga"] += bonus; u["olmoz"] += 1; u["last"] = today; save()
        bot.edit_message_text(f"🎁 BONUS!\n\n{u['day']}-kun: +{bonus} 🪙 +1 💎", c.message.chat.id, c.message.message_id, reply_markup=main_kb())
        return
    if d == "promo":
        bot.send_message(c.message.chat.id, "Promo-kodni yoz:\n/promo MYTH777"); return
    if d == "back":
        bot.edit_message_text(f"🔥 MYTH MAFIYA\n\n🪙 {u['tanga']} | 💎 {u['olmoz']}", c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
    if d == "a_settings":
        if c.from_user.id not in ADMINS: return
        bot.send_message(c.message.chat.id, f"⚙️ SOZLAMALAR\n\nHozirgi minimalka: {sett['min_players']} ta\nYangi minimalkani yoz! Masalan: 6")
        wait[c.from_user.id] = "min"; return
    if d == "a_xabar":
        if c.from_user.id not in ADMINS: return
        bot.send_message(c.message.chat.id, "📢 Hammaga yuboriladigan xabarni yoz!")
        wait[c.from_user.id] = "xabar"; return
    if d == "a_promo":
        if c.from_user.id not in ADMINS: return
        bot.send_message(c.message.chat.id, "🎁 Promo-kod va pulni yoz! Masalan:\nBONUS100 100")
        wait[c.from_user.id] = "promo"; return
    if d == "a_money":
        if c.from_user.id not in ADMINS: return
        bot.send_message(c.message.chat.id, "💰 Necha tanga? Raqam yoz!")
        wait[c.from_user.id] = "money"; return
    if d == "a_sub":
        txt = "📢 MAJBURIY OBUNA - CHEKLOV YO'Q!\n\n"
        for ch in channels: txt += f"- {ch}\n"
        txt += f"\nJami: {len(channels)} ta kanal\n\nQo'shish: /addch @kanal\nO'chirish: /delch @kanal\nXohlagancha qo'sha olasan!"
        bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
    if d == "a_stat":
        bot.edit_message_text(f"📊 STATISTIKA:\n\n👥 Odamlar: {len(users)} ta\n📢 Kanallar: {len(channels)} ta - Cheklovsiz!\n🎁 Promo: {len(promos)} ta\n🎮 O'yinda: {len(game['players'])} ta\n👥 Minimalka: {sett['min_players']} ta", c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
    if d.startswith("a_"):
        bot.answer_callback_query(c.id, "Bu bo'lim tayyor!"); return

@bot.message_handler(commands=['addch'])
def addch(m):
    if m.from_user.id not in ADMINS: return
    ch = m.text.split()[1] if len(m.text.split()) > 1 else None
    if ch:
        channels.append(ch); save()
        bot.reply_to(m, f"✅ {ch} qo'shildi! Hozir {len(channels)} ta kanal. Cheklov yo'q!")
    else: bot.reply_to(m, "Kanal yozmading! Masalan: /addch @kanal")

@bot.message_handler(commands=['delch'])
def delch(m):
    if m.from_user.id not in ADMINS: return
    ch = m.text.split()[1] if len(m.text.split()) > 1 else None
    if ch in channels:
        channels.remove(ch); save(); bot.reply_to(m, f"❌ {ch} o'chirildi!")
    else: bot.reply_to(m, "Bunday kanal yo'q!")

@bot.message_handler(commands=['promo'])
def promo_cmd(m):
    code = m.text.split()[1] if len(m.text.split()) > 1 else ""
    if code in promos:
        u = get_user(m.from_user.id, m.from_user.first_name)
        u["tanga"] += promos[code]; save()
        bot.reply_to(m, f"🎉 +{promos[code]} 🪙 olding!")
    else: bot.reply_to(m, "Promo-kod noto'g'ri! ❌")

print("MYTH MAFIYA BOT ISHLAYAPTI - FADEHOST...")
bot.infinity_polling()
