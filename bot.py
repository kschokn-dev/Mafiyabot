import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import random, json, os, datetime, threading

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = os.environ.get("ADMIN_ID")
ADMINS = [int(x) for x in ADMIN_ID.split(",")] if ADMIN_ID else []
bot = telebot.TeleBot(BOT_TOKEN)
BOT_USERNAME = bot.get_me().username

DATA = "/data" if os.path.exists("/data") else "."
def path(n): return os.path.join(DATA, n)
def load(n, d):
    p = path(n)
    return json.load(open(p)) if os.path.exists(p) else d

users = load("users.json", {})
channels = load("channels.json", [])
promos = load("promo.json", {"MYTH777": 100})
sett = load("settings.json", {"bonus1": 10, "bonus7": 100, "win_tanga": 50, "win_olmoz": 5, "ref_tanga": 30, "ref_olmoz": 2, "min_players": 6, "tanga_to_olmoz": 100, "olmoz_to_tanga": 80, "buy_tanga_amount": 1000, "buy_tanga_stars": 50, "buy_olmoz_amount": 20, "buy_olmoz_stars": 100, "total_games": 0})
CUSTOM_ROLES = load("custom_roles.json", {})
SHOP_ITEMS = load("shop_items.json", {
    "himoya": {"name": "🛡 Himoya", "price": 100, "type": "tanga", "on": True},
    "hujjat": {"name": "📁 Hujjat", "price": 50, "type": "tanga", "on": True},
    "osish_himoya": {"name": "⚖️ Osishdan himoya qilish", "price": 150, "type": "tanga", "on": True},
    "qotil_himoya": {"name": "⛑️ Qotildan himoya", "price": 200, "type": "tanga", "on": True},
    "miltiq": {"name": "🔫 Miltiq", "price": 5, "type": "olmoz", "on": True},
    "dori_himoya": {"name": "💊 Doridan himoya", "price": 120, "type": "tanga", "on": True},
    "maska": {"name": "🎭 Maska", "price": 3, "type": "olmoz", "on": True},
    "sirpanish_himoya": {"name": "🪤 Sirpanishdan himoya", "price": 100, "type": "tanga", "on": True},
    "geroy_himoya": {"name": "🔰 Geroydan himoya", "price": 180, "type": "tanga", "on": True},
})
for k, v in {"buy_tanga_amount": 1000, "buy_tanga_stars": 50, "buy_olmoz_amount": 20, "buy_olmoz_stars": 100, "tanga_to_olmoz": 100, "olmoz_to_tanga": 80}.items():
    if k not in sett:
        sett[k] = v
def save():
    json.dump(users, open(path("users.json"),"w")); json.dump(channels, open(path("channels.json"),"w"))
    json.dump(promos, open(path("promo.json"),"w")); json.dump(sett, open(path("settings.json"),"w"))
    json.dump(CUSTOM_ROLES, open(path("custom_roles.json"),"w")); json.dump(SHOP_ITEMS, open(path("shop_items.json"),"w"))

def get_user(uid, name="", username=""):
    uid = str(uid)
    if uid not in users:
        users[uid] = {"name": name, "username": username, "tanga": 100, "olmoz": 5, "oltin": 0, "himoya": 0, "hujjat": 0, "osish_himoya": 0, "qotil_himoya": 0, "miltiq": 0, "dori_himoya": 0, "maska": 0, "sirpanish_himoya": 0, "geroy_himoya": 0, "win": 0, "all_games": 0, "day": 0, "last": "", "ref": 0, "ref_list": [], "role_buy": None, "active_roles": []}
        save()
    else:
        if name: users[uid]["name"] = name
        if username: users[uid]["username"] = username
        for k,v in {"oltin":0,"himoya":0,"hujjat":0,"osish_himoya":0,"qotil_himoya":0,"miltiq":0,"dori_himoya":0,"maska":0,"sirpanish_himoya":0,"geroy_himoya":0,"all_games":0,"active_roles":[]}.items():
            if k not in users[uid]: users[uid][k]=v
    return users[uid]

ROLES = load("roles.json", {"oddiy": ("👤 Oddiy Odam", 0, 0), "mafiya": ("🔪 Mafiya", 0, 0), "don": ("👑 DON", 0, 10), "doktor": ("👨‍⚕️ Doktor", 100, 0), "sherif": ("🕵️ Sherif", 150, 0), "advokat": ("👨‍⚖️ Advokat", 120, 0), "bomba": ("💣 Bomba", 200, 0), "manyak": ("🤡 Manyak", 0, 12), "vampir": ("🧛 Vampir", 0, 15), "farishta": ("😇 Farishta", 0, 20), "qoriqchi": ("🦸 Qo'riqchi", 180, 0), "qiz": ("💃 Qiz", 150, 0), "folbin": ("🔮 Folbin", 200, 0), "jurnalist": ("📰 Jurnalist", 170, 0), "qabr": ("🪦 Qabr Qazuvchi", 130, 0)})
def save_roles(): json.dump(ROLES, open(path("roles.json"),"w"))

NIGHT_TEXT = {"Don": "🤵🏻 Don o'ljasini tanladi.", "Yollanma qotil": "🥷 Yollanma qotil tungi ovga ketdi!", "Qorbobo": "🎅🏻 Qorbobo kimgadir sovg'a berishga ketdi!", "Komissar": "🕵🏼 Komissar katani yovuzlarni qidirishga ketdi!", "Joker": "🤡 Joker hursandchilik qilishga ketdi!", "Robin Gud": "🏹 Robin Gud nishonini tanladi!", "Oshpaz": "👨🏼‍🍳 Oshpaz maxsus ovqatini olib, ko'chaga chiqdi!", "Mafiya": "🔪 Mafiya o'ljasini tanladi!", "Doktor": "👨‍⚕️ Doktor kimnidir davolashga ketdi!", "Sherif": "🕵️ Sherif tekshirishga ketdi!"}

game = {"on": False, "chat": None, "players": {}, "phase": "", "votes": {}, "night": {}, "day_num": 0}
lobby = {"msg_id": None, "chat_id": None, "players": {}}
wait = {}

def is_group_admin(chat_id, user_id):
    try: return bot.get_chat_member(chat_id, user_id).status in ["creator","administrator"]
    except: return False

def main_kb():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🛒  DO'KON  ", callback_data="shop"))
    kb.add(InlineKeyboardButton("👤  MENING PROFILIM  ", callback_data="profile"))
    kb.add(InlineKeyboardButton("🏆  TOP O'YINCHILAR  ", callback_data="top"))
    kb.add(InlineKeyboardButton("👥  DO'ST CHAQIRISH - PUL OLISH  ", callback_data="referal"))
    kb.add(InlineKeyboardButton("🎁  KUNLIK BONUSNI OLISH  ", callback_data="bonus"))
    kb.add(InlineKeyboardButton("🎁  PROMO-KOD KIRITISH  ", callback_data="promo"))
    return kb

def admin_kb():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("💰  PUL BERISH  ", callback_data="a_money"))
    kb.add(InlineKeyboardButton("🎭  ROL QO'SHISH / O'CHIRISH  ", callback_data="a_role"))
    kb.add(InlineKeyboardButton("🃏  YANGI ROL YARATISH  ", callback_data="a_create_role"))
    kb.add(InlineKeyboardButton("🛒  HIMoya BUYUMLARI  ", callback_data="a_shop_items"))
    kb.add(InlineKeyboardButton("🎁  HAMMA BONUSNI BOSHQARISH  ", callback_data="a_bonus"))
    kb.add(InlineKeyboardButton("🛒  DO'KON NARX / KURS  ", callback_data="a_shop_set"))
    kb.add(InlineKeyboardButton("📢  MAJBURIY OBUNA  ", callback_data="a_sub"))
    kb.add(InlineKeyboardButton("🎁  PROMO-KOD YARATISH  ", callback_data="a_promo"))
    kb.add(InlineKeyboardButton("📢  HAMMAGA XABAR  ", callback_data="a_xabar"))
    kb.add(InlineKeyboardButton("⚙️  O'YIN SOZLAMALARI  ", callback_data="a_settings"))
    kb.add(InlineKeyboardButton("📊  STATISTIKA  ", callback_data="a_stat"))
    kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="back"))
    return kb

def sub_kb():
    kb = InlineKeyboardMarkup()
    for ch in channels: kb.add(InlineKeyboardButton(f"📢  {ch} - OBUNA BO'LISH  ", url=f"https://t.me/{ch.replace('@','')}"))
    kb.add(InlineKeyboardButton("✅  TEKSHIRISH  ", callback_data="check_sub"))
    return kb

def check_sub(uid):
    if not channels: return True
    for ch in channels:
        try:
            if bot.get_chat_member(ch, uid).status in ["left","kicked"]: return False
        except: continue
    return True

def alive(): return {k:v for k,v in game["players"].items() if v["alive"]}
def send_all(text, kb=None):
    if game["chat"]:
        try: bot.send_message(game["chat"], text, reply_markup=kb)
        except: pass

def check_win():
    al = alive()
    maf = [p for p in al.values() if p["role"] in ["mafiya","don","manyak","vampir"] or CUSTOM_ROLES.get(p["role"],{}).get("group")=="mafiya"]
    odd = [p for p in al.values() if p["role"] not in ["mafiya","don","manyak","vampir"] and CUSTOM_ROLES.get(p["role"],{}).get("group")!="mafiya"]
    if not maf:
        for pid in al:
            u = get_user(pid); u["win"] += 1; u["tanga"] += sett["win_tanga"]; u["olmoz"] += sett["win_olmoz"]; u["all_games"] += 1
        sett["total_games"] = sett.get("total_games",0)+1; save()
        send_all(f"🎉 ODDIY ODAMLAR YUTDI!\n\nHar biriga +{sett['win_tanga']} 🪙 +{sett['win_olmoz']} 💎"); game["on"]=False; game["players"]={}; lobby["players"]={}; return True
    if len(maf) >= len(odd):
        for pid in al:
            if game["players"][pid]["role"] in ["mafiya","don","manyak","vampir"]:
                u = get_user(pid); u["win"] += 1; u["tanga"] += sett["win_tanga"]; u["olmoz"] += sett["win_olmoz"]; u["all_games"] += 1
        sett["total_games"] = sett.get("total_games",0)+1; save()
        send_all(f"🔪 MAFIYA YUTDI!\n\nMafiya jamoasiga +{sett['win_tanga']} 🪙 +{sett['win_olmoz']} 💎"); game["on"]=False; game["players"]={}; lobby["players"]={}; return True
    return False

def lobby_text():
    txt = "🎮 MAFIYA O'YINI BOSHLANMOQDA!\n\n"
    if lobby["players"]:
        txt += f"👥 Ishtirokchilar ({len(lobby['players'])} ta):\n"
        for uid, uname in lobby["players"].items(): txt += f"{uname}\n"
    else: txt += "👥 Ishtirokchilar: Hali hech kim yo'q!\n"
    txt += f"\nMinimalka: {sett['min_players']} ta\nBoshlash: /start_game"
    return txt

def lobby_kb():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🎮  O'YINGA QO'SHILISH  ", url=f"https://t.me/{BOT_USERNAME}?start=join_{lobby.get('chat_id',0)}"))
    return kb

# SO'NGI SO'Z - 45 SEKUND
def kill_player(victim_id, killer_role="Mafiya"):
    game["players"][victim_id]["alive"] = False
    bot.send_message(victim_id, f"💀 Sizni {killer_role} shavfqatsizlarcha o'ldirdi!\nSo'nggi so'zingizni aytish uchun sizda 45 soniya vaqt bor.")
    wait[victim_id] = f"lastword_{victim_id}"
    def after_45():
        if wait.get(victim_id, "").startswith("lastword_"):
            wait.pop(victim_id, None)
            send_all(f"💀 {game['players'][victim_id]['name']} hech narsa demay o'ldi...")
            start_day()
    threading.Timer(45, after_45).start()

@bot.message_handler(commands=['start'])
def start(m):
    u = get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    a = m.text.split()
    # JOIN - Guruhdan kelgan
    if len(a) > 1 and a[1].startswith("join_"):
        chat_id = int(a[1].replace("join_",""))
        uname = f"@{m.from_user.username}" if m.from_user.username else m.from_user.first_name
        if m.from_user.id not in lobby["players"]:
            lobby["players"][m.from_user.id] = uname
            game["players"][m.from_user.id] = {"name": m.from_user.first_name, "role": None, "alive": True}; game["chat"] = chat_id
            try: bot.edit_message_text(lobby_text(), chat_id, lobby["msg_id"], reply_markup=lobby_kb())
            except: pass
        kb = InlineKeyboardMarkup()
        try:
            chat = bot.get_chat(chat_id)
            link = f"https://t.me/{chat.username}" if chat.username else bot.export_chat_invite_link(chat_id)
        except: link = "https://t.me/"
        kb.add(InlineKeyboardButton("Guruhga o'tish", url=link))
        bot.send_message(m.chat.id, "Siz o'yinga muvaffaqiyatli qo'shildingiz!", reply_markup=kb)
        return
    if len(a) > 1 and a[1] in users and a[1] != str(m.from_user.id):
        if str(m.from_user.id) not in users[a[1]].get("ref_list", []):
            users[a[1]]["tanga"] += sett["ref_tanga"]; users[a[1]]["olmoz"] += sett["ref_olmoz"]; users[a[1]]["ref"] += 1
            users[a[1]].setdefault("ref_list", []).append(str(m.from_user.id)); save()
            try: bot.send_message(int(a[1]), f"🎉 Yangi do'sting keldi: {m.from_user.first_name}!\n+{sett['ref_tanga']} 🪙 +{sett['ref_olmoz']} 💎 olding!")
            except: pass
    if m.chat.type in ["group", "supergroup"]:
        try:
            bot.send_message(m.from_user.id, f"🔥 MYTH MAFIYA GA XUSH KELIBSIZ!\n\n👤 {u['name']}\n🪙 Tanga: {u['tanga']}\n💎 Almaz: {u['olmoz']}\n🏆 Yutgan: {u['win']} ta", reply_markup=main_kb())
            bot.reply_to(m, f"@{m.from_user.username or m.from_user.first_name} - Lichkaga qara! Senga yozdim! 👉")
        except: bot.reply_to(m, f"@{m.from_user.username or m.from_user.first_name} - Avval menga lichkada /start bos! 👉 @{BOT_USERNAME}")
        return
    if not check_sub(m.from_user.id):
        bot.send_message(m.chat.id, "⚠️ O'ynash uchun avval hamma kanalga obuna bo'l!", reply_markup=sub_kb()); return
    bot.send_message(m.chat.id, f"🔥 MYTH MAFIYA GA XUSH KELIBSIZ!\n\n👤 {u['name']}\n🪙 Tanga: {u['tanga']}\n💎 Almaz: {u['olmoz']}\n🏆 Yutgan: {u['win']} ta\n\n💎 /give @user 10 = Almaz berish\n🎮 Guruhda 'game' deb yoz - Lobby chiqadi!", reply_markup=main_kb())

@bot.message_handler(commands=['admin'])
def admin(m):
    if m.from_user.id not in ADMINS: bot.reply_to(m, "Sen Admin emassan! ⛔"); return
    bot.send_message(m.chat.id, "👑 ADMIN PANEL - MYTH MAFIYA", reply_markup=admin_kb())

@bot.message_handler(commands=['create_role'])
def create_role_cmd(m):
    if m.from_user.id not in ADMINS: return
    bot.reply_to(m, "🃏 Yangi rol nomini yoz!\nMasalan: Vampir"); wait[m.from_user.id] = "role_name"

@bot.message_handler(func=lambda m: m.text and m.text.lower().strip() in ["game", "/game", "o'yin", "oyin"])
def game_lobby_start(m):
    if m.chat.type in ["group","supergroup"] and not is_group_admin(m.chat.id, m.from_user.id) and m.from_user.id not in ADMINS:
        bot.reply_to(m, "⛔ O'yinni faqat guruh admini boshlay oladi!"); return
    get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    lobby["players"] = {}; lobby["chat_id"] = m.chat.id; game["chat"] = m.chat.id
    msg = bot.send_message(m.chat.id, lobby_text(), reply_markup=lobby_kb()); lobby["msg_id"] = msg.message_id

@bot.message_handler(func=lambda m: m.text and m.text.lower().strip() in ["game2", "/game2"])
def game2_lobby_start(m):
    if m.chat.type in ["group","supergroup"] and not is_group_admin(m.chat.id, m.from_user.id) and m.from_user.id not in ADMINS:
        bot.reply_to(m, "⛔ O'yinni faqat guruh admini boshlay oladi!"); return
    get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    lobby["players"] = {}; lobby["chat_id"] = m.chat.id; game["chat"] = m.chat.id; sett["min_players"] = 4
    msg = bot.send_message(m.chat.id, "⚡ TEZ O'YIN!\n\n" + lobby_text(), reply_markup=lobby_kb()); lobby["msg_id"] = msg.message_id

@bot.message_handler(commands=['give'])
def give_cmd(m):
    sender = get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    args = m.text.split(); nums = [int(a) for a in args[1:] if a.isdigit()]; target_str = None
    for a in args[1:]:
        if a.startswith("@"): target_str = a[1:].lower()
    target_id = None; amount = None
    if target_str:
        for uid, ud in users.items():
            if ud.get("username","").lower() == target_str: target_id = int(uid); break
        if not target_id: bot.reply_to(m, f"❌ @{target_str} topilmadi! U /start bosmagan!"); return
        if nums: amount = nums[0]
    elif m.reply_to_message:
        target_id = m.reply_to_message.from_user.id
        if nums: amount = nums[0]
    elif len(nums) >= 2: target_id = nums[0]; amount = nums[1]
    else: bot.reply_to(m, "❓ /give @user 10"); return
    if not target_id or not amount or amount <= 0: bot.reply_to(m, "❓ Misol: /give @user 10"); return
    if target_id == m.from_user.id: bot.reply_to(m, "❌ O'zingga bera olmaysan!"); return
    target = get_user(target_id)
    if sender["olmoz"] < amount: bot.reply_to(m, f"❌ Almozing yetmaydi! Senda: {sender['olmoz']} 💎"); return
    sender["olmoz"] -= amount; target["olmoz"] += amount; save()
    bot.reply_to(m, f"✅ {sender['name']} → {target['name']}\n💎 {amount} ta ALMAZ berildi!")
    try: bot.send_message(target_id, f"🎉 {sender['name']} senga {amount} 💎 berdi!")
    except: pass

@bot.message_handler(commands=['money'])
def money_cmd(m):
    if m.from_user.id not in ADMINS: bot.reply_to(m, "Sen Admin emassan! ⛔"); return
    args = m.text.split(); nums = [int(a) for a in args[1:] if a.isdigit()]; target_str = None
    for a in args[1:]:
        if a.startswith("@"): target_str = a[1:].lower()
    target_id = None; amount = None
    if target_str:
        for uid, ud in users.items():
            if ud.get("username","").lower() == target_str: target_id = int(uid); break
        if not target_id: bot.reply_to(m, f"❌ @{target_str} topilmadi!"); return
        if nums: amount = nums[0]
    elif m.reply_to_message:
        target_id = m.reply_to_message.from_user.id
        if nums: amount = nums[0]
    elif len(nums) >= 2: target_id = nums[0]; amount = nums[1]
    elif len(nums) == 1: target_id = m.from_user.id; amount = nums[0]
    else: bot.reply_to(m, "❓ /money @user 100"); return
    if not target_id or not amount: bot.reply_to(m, "❓ Misol: /money @user 100"); return
    target = get_user(target_id); target["tanga"] += amount; save()
    bot.reply_to(m, f"✅ {target['name']} ga +{amount} 🪙 berildi!")
    try: bot.send_message(target_id, f"🎉 Admin senga +{amount} 🪙 berdi!")
    except: pass

@bot.message_handler(func=lambda m: m.from_user.id in wait)
def wait_handler(m):
    w = wait.get(m.from_user.id, "")
    # So'nggi so'z
    if w.startswith("lastword_"):
        vid = int(w[9:]); wait.pop(m.from_user.id, None)
        send_all(f"💀 {game['players'][vid]['name']} ning so'nggi so'zi:\n\"{m.text}\"")
        start_day(); return
    # Rol yaratish
    if w == "role_name":
        wait[m.from_user.id] = f"role_group_{m.text}"
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("😇 Tinch", callback_data="rg_tinch"), InlineKeyboardButton("🔪 Mafiya", callback_data="rg_mafiya"), InlineKeyboardButton("👤 Yakka", callback_data="rg_yakka"))
        bot.reply_to(m, f"Rol: {m.text}\n\nQaysi guruhga kiradi?", reply_markup=kb); return
    if w.startswith("role_text_"):
        name, group = w[10:].split("|"); CUSTOM_ROLES[name] = {"group": group, "night_text": m.text}; save()
        em = {"tinch": "😇 Tinch", "mafiya": "🔪 Mafiya", "yakka": "👤 Yakka"}[group]
        bot.reply_to(m, f"✅ Rol yaratildi!\n\n🃏 {name} - {em}\n📝 Odam tanlasa: {m.text}"); wait.pop(m.from_user.id, None); return
    if w.startswith("price_"):
        k = w[6:]; SHOP_ITEMS[k]["price"] = int(m.text); save(); bot.reply_to(m, f"✅ {SHOP_ITEMS[k]['name']} narxi: {m.text} bo'ldi!"); wait.pop(m.from_user.id, None); return
    wait.pop(m.from_user.id, None)
    try:
        if w == "min": sett["min_players"] = int(m.text); save(); bot.reply_to(m, f"✅ Minimalka: {sett['min_players']} ta!")
        elif w == "xabar":
            cnt = 0
            for uid in list(users.keys()):
                try: bot.send_message(uid, f"📢 MYTH MAFIYA XABARI!\n\n{m.text}"); cnt += 1
                except: pass
            bot.reply_to(m, f"✅ {cnt} ta odamga yuborildi!")
        elif w == "promo":
            code, val = m.text.split(); promos[code.upper()] = int(val); save(); bot.reply_to(m, f"✅ Promo: {code.upper()} = +{val} 🪙")
        elif w == "bonus1": sett["bonus1"] = int(m.text); save(); bot.reply_to(m, f"✅ 1-kun bonusi: {sett['bonus1']} 🪙")
        elif w == "bonus7": sett["bonus7"] = int(m.text); save(); bot.reply_to(m, f"✅ 7-kun bonusi: {sett['bonus7']} 🪙")
        elif w == "win_tanga": sett["win_tanga"] = int(m.text); save(); bot.reply_to(m, f"✅ Yutgan tanga: {sett['win_tanga']} 🪙")
        elif w == "win_olmoz": sett["win_olmoz"] = int(m.text); save(); bot.reply_to(m, f"✅ Yutgan almaz: {sett['win_olmoz']} 💎")
        elif w == "ref_tanga": sett["ref_tanga"] = int(m.text); save(); bot.reply_to(m, f"✅ Referal tanga: {sett['ref_tanga']} 🪙")
        elif w == "ref_olmoz": sett["ref_olmoz"] = int(m.text); save(); bot.reply_to(m, f"✅ Referal almaz: {sett['ref_olmoz']} 💎")
        elif w == "role_add":
            parts = m.text.split(); key = parts[0].lower(); name = parts[0]; t = int(parts[1]) if len(parts)>1 else 0; o = int(parts[2]) if len(parts)>2 else 0
            ROLES[key] = (f"🎭 {name}", t, o); save_roles(); bot.reply_to(m, f"✅ Rol qo'shildi: {name}")
        elif w == "role_del":
            key = m.text.lower().strip()
            if key in ROLES: del ROLES[key]; save_roles(); bot.reply_to(m, f"✅ {key} o'chirildi!")
            else: bot.reply_to(m, "Bunday rol yo'q!")
        elif w == "kurs_t2o": sett["tanga_to_olmoz"] = int(m.text); save(); bot.reply_to(m, f"✅ Endi {sett['tanga_to_olmoz']} 🪙 = 1 💎")
        elif w == "kurs_o2t": sett["olmoz_to_tanga"] = int(m.text); save(); bot.reply_to(m, f"✅ Endi 1 💎 = {sett['olmoz_to_tanga']} 🪙")
        elif w == "buy_tanga_stars": sett["buy_tanga_stars"] = int(m.text); save(); bot.reply_to(m, f"✅ Tanga narxi: {sett['buy_tanga_stars']} ⭐")
        elif w == "buy_olmoz_stars": sett["buy_olmoz_stars"] = int(m.text); save(); bot.reply_to(m, f"✅ Almaz narxi: {sett['buy_olmoz_stars']} ⭐")
        elif w == "ex_t2o_amount":
            amt = int(m.text); need = amt * sett["tanga_to_olmoz"]; u = get_user(m.from_user.id)
            if u["tanga"] < need: bot.reply_to(m, f"❌ Yetmaydi! Kerak: {need} 🪙"); return
            u["tanga"] -= need; u["olmoz"] += amt; save(); bot.reply_to(m, f"✅ -{need} 🪙 +{amt} 💎")
        elif w == "ex_o2t_amount":
            amt = int(m.text); u = get_user(m.from_user.id)
            if u["olmoz"] < amt: bot.reply_to(m, f"❌ Yetmaydi! Kerak: {amt} 💎"); return
            u["olmoz"] -= amt; u["tanga"] += amt * sett["olmoz_to_tanga"]; save(); bot.reply_to(m, f"✅ -{amt} 💎 +{amt*sett['olmoz_to_tanga']} 🪙")
    except: bot.reply_to(m, "Xato! Faqat raqam yoz! Masalan: 100")

@bot.message_handler(commands=['start_game'])
def start_game(m):
    if m.chat.type in ["group","supergroup"] and not is_group_admin(m.chat.id, m.from_user.id) and m.from_user.id not in ADMINS:
        bot.reply_to(m, "⛔ O'yinni faqat guruh admini boshlay oladi!"); return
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
        try: bot.send_message(pid, f"🎭 SENING ROLING: {ROLES.get(r,(r,0,0))[0]}\n\nHech kimga aytma! 🤫")
        except: pass
    game["on"] = True; game["day_num"] = 1
    send_all(f"🎮 O'YIN BOSHLANDI! {n} ta odam!\n\n🌙 1-KECHA BOSHLANDI! Shahar uxlayapti... 🌙"); start_night()

def start_night():
    game["phase"] = "night"; game["night"] = {}; game["votes"] = {}
    kb = InlineKeyboardMarkup()
    for pid, p in alive().items(): kb.add(InlineKeyboardButton(f"🎯 {p['name']}", callback_data=f"night_{pid}"))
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
    send_all("🌙 KECHA BOSHLANDI! Shahar uxlayapti... 🌙\nMafiya va Doktor lichkada tanlasin!")

def finish_night():
    if game["phase"] != "night": return
    night = game["night"]; killed = night.get("mafiya"); healed = night.get("doktor")
    if killed and killed != healed:
        # ROL YOZILMAYDI! Faqat o'ldi deyiladi, so'nggi so'zga o'tadi
        killer_name = ROLES.get(game["players"][list(alive().keys())[0]]["role"], ("Mafiya",0,0))[0] if False else "Mafiya"
        send_all(f"🌅 Xayrli tong🌝\n\n☀️ {game['day_num']}-KUNDUZ BO'LDI!\n\n💀 Kecha {game['players'][killed]['name']} o'ldi!")
        kill_player(killed, killer_name); return
    else:
        send_all(f"🌅 Xayrli tong🌝\n\n☀️ {game['day_num']}-KUNDUZ BO'LDI!\n\n😇 Kecha hech kim o'lmadi!")
    if check_win(): return
    start_day()

def start_day():
    game["phase"] = "day"; game["votes"] = {}
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🗳️ OVOZ BERISHGA O'TISH", url=f"https://t.me/{BOT_USERNAME}"))
    send_all(f"☀️ {game['day_num']}-KUNDUZ - OVOZ BERISH BOSHLANDI!\n\nHamma lichkaga o'tib ovoz bering!\nOvoz berish uchun 30 sekund!", reply_markup=kb)
    for pid in alive():
        kb2 = InlineKeyboardMarkup()
        for target, p in alive().items():
            if target == pid: continue
            kb2.add(InlineKeyboardButton(f"🗳️ {p['name']} - OSISH", callback_data=f"vote_{target}"))
        try: bot.send_message(pid, f"🗳️ {game['day_num']}-KUNDUZ\nKimni osmoqchisiz?", reply_markup=kb2)
        except: pass
    threading.Timer(30, lambda: finish_day()).start()

def finish_day():
    if game["phase"] != "day": return
    if not game["votes"]:
        send_all("Hech kim ovoz bermadi! Kecha bo'ladi!"); game["day_num"] += 1; start_night(); return
    target = max(game["votes"], key=game["votes"].get)
    # Osishda ham rol yozilmaydi, himoya tekshirish
    if get_user(target).get("osish_himoya",0) > 0:
        u = get_user(target); u["osish_himoya"] -= 1; save()
        send_all(f"🛡 {game['players'][target]['name']} osishdan himoya bilan qutildi!"); game["day_num"] += 1; start_night(); return
    game["players"][target]["alive"] = False
    send_all(f"🗳️ Ovoz bilan {game['players'][target]['name']} chiqarildi!")
    if check_win(): return
    game["day_num"] += 1; send_all(f"🌙 {game['day_num']}-KECHA BOSHLANDI! Shahar uxlayapti... 🌙"); start_night()

@bot.callback_query_handler(func=lambda c: True)
def call(c):
    uid = str(c.from_user.id); u = get_user(c.from_user.id, c.from_user.first_name); d = c.data
    if d == "check_sub":
        if check_sub(c.from_user.id): bot.edit_message_text("✅ Obuna bo'lding!", c.message.chat.id, c.message.message_id, reply_markup=main_kb())
        else: bot.answer_callback_query(c.id, "Hali hamma kanalga obuna bo'lmading! ⚠️")
        return
    if d.startswith("rg_"):
        group = d[3:]; name = wait[c.from_user.id].replace("role_group_", "")
        wait[c.from_user.id] = f"role_text_{name}|{group}"
        bot.send_message(c.message.chat.id, f"Rol: {name} - {group}\n\nEndi odam tanlaganda guruhga nima deb yozilsin?"); return
    if d == "lobby_join":
        bot.answer_callback_query(c.id, "Botga o'tib qo'shil!"); return
    if d.startswith("night_"):
        target = int(d[6:]); role = game["players"].get(c.from_user.id, {}).get("role")
        # Guruhga - kim tanlagani yozilmaydi, faqat rol harakati!
        if role in CUSTOM_ROLES: send_all(CUSTOM_ROLES[role]["night_text"])
        elif role in NIGHT_TEXT: send_all(NIGHT_TEXT[role])
        elif role and role in ROLES: send_all(f"{ROLES[role][0]} tanladi!")
        if role in ["mafiya","don"]:
            game["night"]["mafiya"] = target; bot.answer_callback_query(c.id, "Tanlading! ✅")
            has_doktor = any(p["role"]=="doktor" and p["alive"] for p in game["players"].values())
            if not has_doktor or "doktor" in game["night"]: finish_night()
            return
        elif role == "doktor":
            game["night"]["doktor"] = target; bot.answer_callback_query(c.id, "Davolading! ✅")
            if "mafiya" in game["night"]: finish_night()
            return
        elif role == "sherif":
            # Sherifga lichkada aytadi, guruhga yozilmaydi!
            r = game["players"][target]["role"]; bot.answer_callback_query(c.id, f"Bu odam: {ROLES.get(r,(r,0,0))[0]}"); return
        return
    if d.startswith("vote_"):
        target = int(d[5:])
        if game["phase"] != "day": return
        if c.from_user.id not in alive(): bot.answer_callback_query(c.id, "Sen o'lgansan!"); return
        game["votes"][c.from_user.id] = target; bot.answer_callback_query(c.id, "Ovoz berding! ✅")
        bot.edit_message_text(c.message.chat.id, c.message.message_id, f"✅ Ovozing qabul qilindi!\nTanlading: {game['players'][target]['name']}")
        return
    if d == "shop":
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("🎭  ROLLAR  ", callback_data="shop_roles"))
        kb.add(InlineKeyboardButton("🛡  HIMoya BUYUMLARI  ", callback_data="shop_items"))
        kb.add(InlineKeyboardButton(f"💰  TANGA - {sett['buy_tanga_amount']} 🪙 = {sett['buy_tanga_stars']} ⭐  ", callback_data="shop_buy_tanga"))
        kb.add(InlineKeyboardButton(f"💎  ALMAZ - {sett['buy_olmoz_amount']} 💎 = {sett['buy_olmoz_stars']} ⭐  ", callback_data="shop_buy_olmoz"))
        kb.add(InlineKeyboardButton("🔄  ALMASHTIRISH  ", callback_data="shop_exchange"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="back"))
        try:
            bot.edit_message_text(
                f"🛒 DO'KON\n\n🪙 Senda: {u['tanga']} 🪙\n💎 Senda: {u['olmoz']} 💎",
                c.message.chat.id,
                c.message.message_id,
                reply_markup=kb
            )
        except:
            bot.send_message(
                c.message.chat.id,
                f"🛒 DO'KON\n\n🪙 Senda: {u['tanga']} 🪙\n💎 Senda: {u['olmoz']} 💎",
                reply_markup=kb
            )
        return
    
    if d == "shop_items":
        kb = InlineKeyboardMarkup()
        for k, v in SHOP_ITEMS.items():
            if not v["on"]: continue
            price = f"{v['price']} 🪙" if v["type"]=="tanga" else f"{v['price']} 💎"
            kb.add(InlineKeyboardButton(f"{v['name']} - {price}", callback_data=f"buyitem_{k}"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="shop"))
        bot.edit_message_text("🛒 DO'KON - HIMoya BUYUMLARI:", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d.startswith("buyitem_"):
        k = d[8:]; v = SHOP_ITEMS[k]
        if v["type"]=="tanga":
            if u["tanga"] < v["price"]: bot.answer_callback_query(c.id, "Dollar yetmaydi!"); return
            u["tanga"] -= v["price"]
        else:
            if u["olmoz"] < v["price"]: bot.answer_callback_query(c.id, "Olmos yetmaydi!"); return
            u["olmoz"] -= v["price"]
        u[k] = u.get(k, 0) + 1; save(); bot.answer_callback_query(c.id, f"{v['name']} sotib olding! ✅"); return
    if d == "a_shop_items":
        kb = InlineKeyboardMarkup()
        for k, v in SHOP_ITEMS.items():
            status = "✅ ON" if v["on"] else "❌ OFF"
            kb.add(InlineKeyboardButton(f"{v['name']} - {v['price']} {'🪙' if v['type']=='tanga' else '💎'} - {status}", callback_data=f"a_item_{k}"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="a_back"))
        bot.edit_message_text("🛒 BUYUMLARNI BOSHQARISH:", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d.startswith("a_item_"):
        k = d[7:]; v = SHOP_ITEMS[k]
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("✅ YOQISH / ❌ O'CHIRISH", callback_data=f"a_toggle_{k}"))
        kb.add(InlineKeyboardButton("💰 NARXNI O'ZGARTIRISH", callback_data=f"a_price_{k}"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="a_shop_items"))
        bot.edit_message_text(f"{v['name']}\nHozir: {v['price']} {'🪙' if v['type']=='tanga' else '💎'} - {'ON' if v['on'] else 'OFF'}", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d.startswith("a_toggle_"):
        k = d[9:]; SHOP_ITEMS[k]["on"] = not SHOP_ITEMS[k]["on"]; save(); bot.answer_callback_query(c.id, "O'zgartirildi! ✅"); return
    if d.startswith("a_price_"):
        k = d[8:]; bot.send_message(c.message.chat.id, f"{SHOP_ITEMS[k]['name']} uchun yangi narx yoz!"); wait[c.from_user.id] = f"price_{k}"; return
    if d == "a_create_role": bot.send_message(c.message.chat.id, "🃏 Yangi rol nomini yoz!"); wait[c.from_user.id] = "role_name"; return
    # ... qolgan shop / profile / admin kodlaring o'zgarishsiz qoldi - pastdagilarni eski koddan ol ...
    if d == "shop_roles":
        kb = InlineKeyboardMarkup()
        for k, (name, t, o) in ROLES.items():
            price = f"{t} 🪙" if t else f"{o} 💎" if o else "TEKIN"
            kb.add(InlineKeyboardButton(f"{name} - {price}", callback_data=f"buy_{k}"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="shop"))
        bot.edit_message_text("🛒 DO'KON - ROLLAR:", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d.startswith("buy_"):
        k = d[4:]; name, t, o = ROLES[k]
        if u["tanga"] < t or u["olmoz"] < o: bot.answer_callback_query(c.id, "Puling yetmaydi! ⚠️"); return
        u["tanga"] -= t; u["olmoz"] -= o; u["role_buy"] = k; save()
        bot.answer_callback_query(c.id, f"{name} ni sotib olding! 🎉"); bot.edit_message_text(f"✅ {name} ni sotib olding!", c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
    if d == "profile":
        roles_txt = "\n".join([f"{i+1}. {r}" for i, r in enumerate(u.get("active_roles", []))]) if u.get("active_roles") else "Yo'q"
        bot.edit_message_text(f"👤 {u['name']}\n\n💵 Dollar: {u.get('tanga',0)}\n💎 Olmos: {u.get('olmoz',0)}\n💰 Oltin: {u.get('oltin',0)}\n\n🛡 Himoya: {u.get('himoya',0)}\n📁 Hujjat: {u.get('hujjat',0)}\n⚖️ Osishdan himoya qilish: {u.get('osish_himoya',0)}\n⛑️ Qotildan himoya: {u.get('qotil_himoya',0)}\n🔫 Miltiq: {u.get('miltiq',0)}\n💊 Doridan himoya: {u.get('dori_himoya',0)}\n🎭 Maska: {u.get('maska',0)}\n🪤 Sirpanishdan himoya: {u.get('sirpanish_himoya',0)}\n🔰 Geroydan himoya: {u.get('geroy_himoya',0)}\n\n🎯 G‘alaba: {u.get('win',0)}\n🎲 Barcha o‘yinlar: {u.get('all_games',0)}\n\n🃏 Faol rollar:\n{roles_txt}", c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
    if d == "back": bot.edit_message_text(f"🔥 MYTH MAFIYA\n\n🪙 {u['tanga']} | 💎 {u['olmoz']}", c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
    if d == "a_back": bot.edit_message_text("👑 ADMIN PANEL - MYTH MAFIYA", c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
    # Eski koddan qolgan admin / top / bonus / referal handlerlarni shu yerga qayta qo'y!
    if d == "shop_buy_tanga":
        kb = InlineKeyboardMarkup(); kb.add(InlineKeyboardButton(f"✅ SOTIB OLISH - {sett['buy_tanga_stars']} ⭐", callback_data="confirm_buy_tanga")); kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="shop"))
        bot.edit_message_text(f"💰 TANGA\n{sett['buy_tanga_amount']} 🪙 = {sett['buy_tanga_stars']} ⭐\nSenda: {u['tanga']} 🪙", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d == "shop_buy_olmoz":
        kb = InlineKeyboardMarkup(); kb.add(InlineKeyboardButton(f"✅ SOTIB OLISH - {sett['buy_olmoz_stars']} ⭐", callback_data="confirm_buy_olmoz")); kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="shop"))
        bot.edit_message_text(f"💎 ALMAZ\n{sett['buy_olmoz_amount']} 💎 = {sett['buy_olmoz_stars']} ⭐\nSenda: {u['olmoz']} 💎", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d == "confirm_buy_tanga":
        bot.send_invoice(c.message.chat.id, title="Tanga sotib olish", description=f"{sett['buy_tanga_amount']} tanga", payload=f"buy_tanga_{uid}", provider_token="", currency="XTR", prices=[telebot.types.LabeledPrice("Tanga", sett['buy_tanga_stars'])]); return
    if d == "confirm_buy_olmoz":
        bot.send_invoice(c.message.chat.id, title="Almaz sotib olish", description=f"{sett['buy_olmoz_amount']} almaz", payload=f"buy_olmoz_{uid}", provider_token="", currency="XTR", prices=[telebot.types.LabeledPrice("Almaz", sett['buy_olmoz_stars'])]); return
    if d == "shop_exchange":
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton(f"🪙 → 💎  {sett['tanga_to_olmoz']} 🪙 = 1 💎", callback_data="ex_t2o"))
        kb.add(InlineKeyboardButton(f"💎 → 🪙  1 💎 = {sett['olmoz_to_tanga']} 🪙", callback_data="ex_o2t"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="shop"))
        bot.edit_message_text(f"🔄 ALMASHTIRISH\n\n🪙 Senda: {u['tanga']}\n💎 Senda: {u['olmoz']}", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d == "ex_t2o":
        bot.send_message(c.message.chat.id, f"Necha 💎 olmoqchisan? Raqam yoz!\nKurs: {sett['tanga_to_olmoz']} 🪙 = 1 💎"); wait[c.from_user.id] = "ex_t2o_amount"; return
    if d == "ex_o2t":
        bot.send_message(c.message.chat.id, f"Necha 💎 almashtirmoqchisan? Raqam yoz!\nKurs: 1 💎 = {sett['olmoz_to_tanga']} 🪙"); wait[c.from_user.id] = "ex_o2t_amount"; return
    if d == "top":
        top = sorted(users.items(), key=lambda x: x[1]["win"], reverse=True)[:10]
        txt = "🏆 TOP 10:\n\n"
        for i, (k, v) in enumerate(top, 1): txt += f"{i}. {v['name']} - {v['win']} ta\n"
        bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
    if d == "bonus":
        today = str(datetime.date.today())
        if u["last"] == today: bot.answer_callback_query(c.id, "Bugungi bonusni olding!"); return
        u["day"] = u["day"] + 1 if u["day"] < 7 else 1
        bonus = sett["bonus7"] if u["day"] == 7 else sett["bonus1"] + (u["day"]-1)*5
        u["tanga"] += bonus; u["olmoz"] += 1; u["last"] = today; save()
        bot.edit_message_text(f"🎁 BONUS!\n\n{u['day']}-kun: +{bonus} 🪙 +1 💎", c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
    if d == "promo": bot.send_message(c.message.chat.id, "Promo-kodni yoz:\n/promo MYTH777"); return
    if d == "referal":
        link = f"https://t.me/{bot.get_me().username}?start={uid}"
        txt = f"👥 DO'ST CHAQIRISH - PUL OLISH!\n\n🔗 Sening linking:\n{link}\n\n"
        ref_list = u.get("ref_list", [])
        txt += f"👥 Chaqirganlaring ({len(ref_list)} ta):\n"
        if ref_list:
            for i, rid in enumerate(ref_list, 1):
                ruser = users.get(str(rid), {}); rname = f"@{ruser.get('username')}" if ruser.get('username') else ruser.get('name', 'Noma\'lum'); txt += f"{i}. {rname}\n"
        else: txt += "Hali hech kimni chaqirmading!\n"
        txt += f"\n💰 Har bir do'st uchun: +{sett['ref_tanga']} 🪙 +{sett['ref_olmoz']} 💎\nLinkni do'stlaringga yubor!"
        bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
    if d == "a_bonus":
        if c.from_user.id not in ADMINS: return
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton(f"📅 1-kun bonus: {sett['bonus1']} 🪙", callback_data="a_bonus1_edit"))
        kb.add(InlineKeyboardButton(f"📅 7-kun bonus: {sett['bonus7']} 🪙", callback_data="a_bonus7_edit"))
        kb.add(InlineKeyboardButton(f"🏆 Yutgan tanga: {sett['win_tanga']} 🪙", callback_data="a_win_tanga_edit"))
        kb.add(InlineKeyboardButton(f"🏆 Yutgan almaz: {sett['win_olmoz']} 💎", callback_data="a_win_olmoz_edit"))
        kb.add(InlineKeyboardButton(f"👥 Referal tanga: {sett['ref_tanga']} 🪙", callback_data="a_ref_tanga_edit"))
        kb.add(InlineKeyboardButton(f"👥 Referal almaz: {sett['ref_olmoz']} 💎", callback_data="a_ref_olmoz_edit"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="a_back"))
        bot.edit_message_text("🎁 HAMMA BONUSNI BOSHQARISH", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d == "a_bonus1_edit": bot.send_message(c.message.chat.id, "1-kun bonusini yoz! Masalan: 10"); wait[c.from_user.id] = "bonus1"; return
    if d == "a_bonus7_edit": bot.send_message(c.message.chat.id, "7-kun bonusini yoz! Masalan: 100"); wait[c.from_user.id] = "bonus7"; return
    if d == "a_win_tanga_edit": bot.send_message(c.message.chat.id, "Yutgan tangani yoz! Masalan: 50"); wait[c.from_user.id] = "win_tanga"; return
    if d == "a_win_olmoz_edit": bot.send_message(c.message.chat.id, "Yutgan almazni yoz! Masalan: 5"); wait[c.from_user.id] = "win_olmoz"; return
    if d == "a_ref_tanga_edit": bot.send_message(c.message.chat.id, "Referal tangani yoz! Masalan: 30"); wait[c.from_user.id] = "ref_tanga"; return
    if d == "a_ref_olmoz_edit": bot.send_message(c.message.chat.id, "Referal almazni yoz! Masalan: 2"); wait[c.from_user.id] = "ref_olmoz"; return
    if d == "a_role":
        if c.from_user.id not in ADMINS: return
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("➕  YANGI ROL QO'SHISH  ", callback_data="a_role_add"))
        kb.add(InlineKeyboardButton("➖  ROL O'CHIRISH  ", callback_data="a_role_del"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="a_back"))
        txt = "🎭 ROLLAR:\n\n"
        for k,(name,t,o) in ROLES.items(): txt += f"{name} - {t} 🪙 {o} 💎 | key: {k}\n"
        bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d == "a_role_add": bot.send_message(c.message.chat.id, "Yangi rolni yoz!\nFormat: Nom Tanga Almaz\nMisol: Ninja 200 0"); wait[c.from_user.id] = "role_add"; return
    if d == "a_role_del": bot.send_message(c.message.chat.id, "O'chiriladigan rolning key'ini yoz!\nMasalan: ninja"); wait[c.from_user.id] = "role_del"; return
    if d == "a_shop_set":
        if c.from_user.id not in ADMINS: return
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton(f"🔄 Kurs: {sett['tanga_to_olmoz']} 🪙 = 1 💎", callback_data="a_kurs_t2o"))
        kb.add(InlineKeyboardButton(f"🔄 Kurs: 1 💎 = {sett['olmoz_to_tanga']} 🪙", callback_data="a_kurs_o2t"))
        kb.add(InlineKeyboardButton(f"💰 Tanga: {sett['buy_tanga_amount']} 🪙 = {sett['buy_tanga_stars']} ⭐", callback_data="a_buy_tanga"))
        kb.add(InlineKeyboardButton(f"💎 Almaz: {sett['buy_olmoz_amount']} 💎 = {sett['buy_olmoz_stars']} ⭐", callback_data="a_buy_olmoz"))
        kb.add(InlineKeyboardButton("🔙  ORQAGA  ", callback_data="a_back"))
        bot.edit_message_text("🛒 DO'KON NARX / KURS", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    if d == "a_kurs_t2o": bot.send_message(c.message.chat.id, "Necha 🪙 = 1 💎 ? Masalan: 100"); wait[c.from_user.id] = "kurs_t2o"; return
    if d == "a_kurs_o2t": bot.send_message(c.message.chat.id, "1 💎 = Necha 🪙 ? Masalan: 80"); wait[c.from_user.id] = "kurs_o2t"; return
    if d == "a_buy_tanga": bot.send_message(c.message.chat.id, f"Hozir: {sett['buy_tanga_amount']} 🪙 = {sett['buy_tanga_stars']} ⭐\nYangi Stars narxini yoz!"); wait[c.from_user.id] = "buy_tanga_stars"; return
    if d == "a_buy_olmoz": bot.send_message(c.message.chat.id, f"Hozir: {sett['buy_olmoz_amount']} 💎 = {sett['buy_olmoz_stars']} ⭐\nYangi Stars narxini yoz!"); wait[c.from_user.id] = "buy_olmoz_stars"; return
    if d == "a_settings":
        if c.from_user.id not in ADMINS: return
        bot.send_message(c.message.chat.id, f"⚙️ SOZLAMALAR\nHozirgi minimalka: {sett['min_players']} ta\nYangi minimalkani yoz! Masalan: 6"); wait[c.from_user.id] = "min"; return
    if d == "a_xabar":
        if c.from_user.id not in ADMINS: return
        bot.send_message(c.message.chat.id, "📢 Hammaga yuboriladigan xabarni yoz!"); wait[c.from_user.id] = "xabar"; return
    if d == "a_promo":
        if c.from_user.id not in ADMINS: return
        bot.send_message(c.message.chat.id, "🎁 Promo-kod va pulni yoz! Masalan:\nBONUS100 100"); wait[c.from_user.id] = "promo"; return
    if d == "a_money":
        if c.from_user.id not in ADMINS: return
        bot.send_message(c.message.chat.id, "💰 Kimga? /money @user 100 deb yoz!"); return
    if d == "a_sub":
        txt = "📢 MAJBURIY OBUNA\n\n"
        for ch in channels: txt += f"- {ch}\n"
        txt += f"\nJami: {len(channels)} ta kanal\n\nQo'shish: /addch @kanal\nO'chirish: /delch @kanal"
        bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
    if d == "a_stat":
        if c.from_user.id not in ADMINS: return
        total_tanga = sum(v.get("tanga",0) for v in users.values()); total_olmoz = sum(v.get("olmoz",0) for v in users.values()); total_win = sum(v.get("win",0) for v in users.values())
        bot.edit_message_text(f"📊 STATISTIKA:\n\n👥 Jami: {len(users)} ta\n🎮 Jami o'yin: {sett.get('total_games',0)} ta\n🎮 Hozir o'yinda: {len(game['players'])} ta\n🏆 Jami yutgan: {total_win} ta\n💰 Jami tanga: {total_tanga} 🪙\n💎 Jami almaz: {total_olmoz} 💎\n📢 Kanallar: {len(channels)} ta", c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
@bot.pre_checkout_query_handler(func=lambda q: True)
def checkout(q): bot.answer_pre_checkout_query(q.id, ok=True)
@bot.message_handler(content_types=['successful_payment'])
def pay_success(m):
    payload = m.successful_payment.invoice_payload; u = get_user(m.from_user.id)
    if payload.startswith("buy_tanga"): u["tanga"] += sett["buy_tanga_amount"]; save(); bot.reply_to(m, f"✅ +{sett['buy_tanga_amount']} 🪙 olding!")
    elif payload.startswith("buy_olmoz"): u["olmoz"] += sett["buy_olmoz_amount"]; save(); bot.reply_to(m, f"✅ +{sett['buy_olmoz_amount']} 💎 olding!")
@bot.message_handler(commands=['addch'])
def addch(m):
    if m.from_user.id not in ADMINS: return
    ch = m.text.split()[1] if len(m.text.split()) > 1 else None
    if ch: channels.append(ch); save(); bot.reply_to(m, f"✅ {ch} qo'shildi!")
@bot.message_handler(commands=['delch'])
def delch(m):
    if m.from_user.id not in ADMINS: return
    ch = m.text.split()[1] if len(m.text.split()) > 1 else None
    if ch in channels: channels.remove(ch); save(); bot.reply_to(m, f"❌ {ch} o'chirildi!")
@bot.message_handler(commands=['promo'])
def promo_cmd(m):
    code = m.text.split()[1] if len(m.text.split()) > 1 else ""
    if code in promos:
        u = get_user(m.from_user.id, m.from_user.first_name); u["tanga"] += promos[code]; save(); bot.reply_to(m, f"🎉 +{promos[code]} 🪙 olding!")
    else: bot.reply_to(m, "Promo-kod noto'g'ri! ❌")
print("MYTH MAFIYA BOT ISHLAYAPTI...")
bot.infinity_polling()
