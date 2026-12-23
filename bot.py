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
promos = load("promo.json", {"MYTH777": {"type":"tanga","value":100,"role":None}})
sett = load("settings.json", {"bonus1":10,"bonus7":100,"win_tanga":50,"win_olmoz":5,"ref_tanga":30,"ref_olmoz":2,"ref_new_tanga":20,"ref_new_olmoz":1,"min_players":6,"tanga_to_olmoz":100,"olmoz_to_tanga":80,"buy_tanga_amount":1000,"buy_tanga_stars":50,"buy_olmoz_amount":20,"buy_olmoz_stars":100,"total_games":0})
CUSTOM_ROLES = load("custom_roles.json", {})
SHOP_ITEMS = load("shop_items.json", {
    "himoya": {"name":"🛡 Himoya","price":100,"type":"tanga","on":True},
    "hujjat": {"name":"📁 Hujjat","price":50,"type":"tanga","on":True},
    "osish_himoya": {"name":"⚖️ Osishdan himoya","price":150,"type":"tanga","on":True},
    "qotil_himoya": {"name":"⛑️ Qotildan himoya","price":200,"type":"tanga","on":True},
    "miltiq": {"name":"🔫 Miltiq","price":5,"type":"olmoz","on":True},
    "dori_himoya": {"name":"💊 Doridan himoya","price":120,"type":"tanga","on":True},
    "maska": {"name":"🎭 Maska","price":3,"type":"olmoz","on":True},
    "sirpanish_himoya": {"name":"🪤 Sirpanishdan himoya","price":100,"type":"tanga","on":True},
    "geroy_himoya": {"name":"🔰 Geroydan himoya","price":180,"type":"tanga","on":True},
})
def save():
    json.dump(users, open(path("users.json"),"w")); json.dump(channels, open(path("channels.json"),"w"))
    json.dump(promos, open(path("promo.json"),"w")); json.dump(sett, open(path("settings.json"),"w"))
    json.dump(CUSTOM_ROLES, open(path("custom_roles.json"),"w")); json.dump(SHOP_ITEMS, open(path("shop_items.json"),"w"))

def get_user(uid, name="", username=""):
    uid=str(uid)
    if uid not in users:
        users[uid]={"name":name,"username":username,"tanga":100,"olmoz":5,"oltin":0,"himoya":0,"hujjat":0,"osish_himoya":0,"qotil_himoya":0,"miltiq":0,"dori_himoya":0,"maska":0,"sirpanish_himoya":0,"geroy_himoya":0,"win":0,"all_games":0,"day":0,"last":"","ref":0,"ref_list":[],"role_buy":None,"active_roles":[],"group_wins":0}
        save()
    else:
        if name: users[uid]["name"]=name
        if username: users[uid]["username"]=username
        for k,v in {"oltin":0,"himoya":0,"hujjat":0,"osish_himoya":0,"qotil_himoya":0,"miltiq":0,"dori_himoya":0,"maska":0,"sirpanish_himoya":0,"geroy_himoya":0,"all_games":0,"active_roles":[],"group_wins":0}.items():
            if k not in users[uid]: users[uid][k]=v
    return users[uid]

ROLES = load("roles.json", {
    "oddiy":("👤 Oddiy Odam",0,0),"mafiya":("🔪 Mafiya",0,0),"don":("👑 DON",0,10),
    "doktor":("👨‍⚕️ Doktor",100,0),"sherif":("🕵️ Sherif",150,0),
    "advokat":("👨‍⚖️ Advokat",120,0),"bomba":("💣 Bomba",200,0),
    "manyak":("🤡 Manyak",0,12),"vampir":("🧛 Vampir",0,15),
    "farishta":("😇 Farishta",0,20),"qoriqchi":("🦸 Qo'riqchi",180,0),
    "qiz":("💃 Qiz",150,0),"folbin":("🔮 Folbin",200,0),
    "jurnalist":("📰 Jurnalist",170,0),"qabr":("🪦 Qabr Qazuvchi",130,0),
    "qorbobo":("🎅 Qorbobo",0,15),"konchi":("⛏️ Konchi",100,0),
    "joker":("🤡 Joker",0,10),"minior":("💣 Minior",0,12),
    "kimyogar":("🧪 Kimyogar",180,0),"bori":("🐺 Bo'ri",0,14),
    "komissar":("🕵️ Komissar",150,0),"oshpaz":("👨‍🍳 Oshpaz",120,0),
    "robin":("🏹 Robin Gud",0,15),"fotoparatchi":("📸 Fotoparatchi",150,0),
    "janob":("🎖 Janob",200,0),
})
def save_roles(): json.dump(ROLES, open(path("roles.json"),"w"))

ROLE_GROUP = {"oddiy":"tinch","doktor":"tinch","sherif":"tinch","advokat":"tinch","farishta":"tinch","qoriqchi":"tinch","qiz":"tinch","folbin":"tinch","jurnalist":"tinch","qabr":"tinch","qorbobo":"tinch","konchi":"tinch","oshpaz":"tinch","komissar":"tinch","fotoparatchi":"tinch","janob":"tinch","mafiya":"mafiya","don":"mafiya","vampir":"mafiya","bori":"mafiya","robin":"mafiya","manyak":"yakka","bomba":"yakka","joker":"yakka","minior":"yakka","kimyogar":"yakka"}
NIGHT_TEXT = {"Don":"🤵🏻 Don o'ljasini tanladi.","Mafiya":"🔪 Mafiya o'ljasini tanladi.","Doktor":"👨‍⚕️ Doktor kimnidir davolashga ketdi.","Sherif":"🕵️ Sherif tekshirishga ketdi.","Qorbobo":"🎅🏻 Qorbobo kimgadir sovg'a berishga ketdi!","Komissar":"🕵🏼 Komissar yovuzlarni qidirishga ketdi!","Joker":"🤡 Joker hursandchilik qilishga ketdi!","Robin Gud":"🏹 Robin Gud nishonini tanladi!","Oshpaz":"👨🏼‍🍳 Oshpaz maxsus ovqatini olib ko'chaga chiqdi!","Konchi":"⛏️ Konchi kon qazishga ketdi!","Minior":"💣 Minior mina qo'yishga ketdi!","Kimyogar":"🧪 Kimyogar iksir tayyorlashga ketdi!","Bo'ri":"🐺 Bo'ri ovga chiqdi!","Vampir":"🧛 Vampir qon izlab ketdi!","Manyak":"🤡 Manyak ovga chiqdi!","Farishta":"😇 Farishta kimnidir himoya qilishga ketdi!","Folbin":"🔮 Folbin bashorat qilishga ketdi!","Fotoparatchi":"📸 Fotoparatchi suratga olishga ketdi!","Janob":"🎖 Janob o'z ishini boshladi!"}

game = {"on":False,"chat":None,"players":{},"phase":"","votes":{},"night":{},"day_num":0}
lobby = {"msg_id":None,"chat_id":None,"players":{}}
wait = {}

def is_group_admin(chat_id, user_id):
    try: return bot.get_chat_member(chat_id, user_id).status in ["creator","administrator"]
    except: return False

def main_kb():
    kb=InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🛒  DO'KON", callback_data="shop"))
    kb.add(InlineKeyboardButton("👤  MENING PROFILIM", callback_data="profile"))
    kb.add(InlineKeyboardButton("🏆  TOP O'YINCHILAR", callback_data="top"))
    kb.add(InlineKeyboardButton("🎁  SOVG'A YUBORISH", callback_data="give_menu"))
    kb.add(InlineKeyboardButton("👥  DO'ST CHAQIRISH - PUL OLISH", callback_data="referal"))
    kb.add(InlineKeyboardButton("🎁  KUNLIK BONUSNI OLISH", callback_data="bonus"))
    kb.add(InlineKeyboardButton("🎁  PROMO-KOD KIRITISH", callback_data="promo"))
    return kb

def admin_kb():
    kb=InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("💰  PUL BERISH", callback_data="a_money"))
    kb.add(InlineKeyboardButton("🎭  ROLLAR", callback_data="a_roles"))
    kb.add(InlineKeyboardButton("🛒  HIMoya BUYUMLARI", callback_data="a_shop_items"))
    kb.add(InlineKeyboardButton("🎁  HAMMA BONUSNI BOSHQARISH", callback_data="a_bonus"))
    kb.add(InlineKeyboardButton("🛒  DO'KON NARX / KURS", callback_data="a_shop_set"))
    kb.add(InlineKeyboardButton("📢  MAJBURIY OBUNA", callback_data="a_sub"))
    kb.add(InlineKeyboardButton("🎁  PROMO-KOD YARATISH", callback_data="a_promo"))
    kb.add(InlineKeyboardButton("📋  PROMO RO'YXATI", callback_data="promo_list"))
    kb.add(InlineKeyboardButton("📢  HAMMAGA XABAR", callback_data="a_xabar"))
    kb.add(InlineKeyboardButton("⚙️  O'YIN SOZLAMALARI", callback_data="a_settings"))
    kb.add(InlineKeyboardButton("📊  STATISTIKA", callback_data="a_stat"))
    kb.add(InlineKeyboardButton("🔙  ORQAGA", callback_data="back"))
    return kb

def sub_kb():
    kb=InlineKeyboardMarkup()
    for ch in channels: kb.add(InlineKeyboardButton(f"📢  {ch} - OBUNA BO'LISH", url=f"https://t.me/{ch.replace('@','')}"))
    kb.add(InlineKeyboardButton("✅  TEKSHIRISH", callback_data="check_sub"))
    return kb

def check_sub(uid):
    if not channels: return True
    for ch in channels:
        try:
            if bot.get_chat_member(ch, uid).status in ["left","kicked"]: return False
        except: continue
    return True

def alive(): return {k:v for k,v in game["players"].items() if v["alive"]}

# TUZATILGAN send_all - ikkala usul ham ishlaydi
def send_all(text, kb=None, reply_markup=None):
    markup = reply_markup or kb
    if game["chat"]:
        try: bot.send_message(game["chat"], text, reply_markup=markup)
        except: pass

def game_status_text():
    al = alive()
    tinch = sum(1 for p in al.values() if ROLE_GROUP.get(p["role"],"tinch")=="tinch" or CUSTOM_ROLES.get(p["role"],{}).get("group")=="tinch")
    maf = sum(1 for p in al.values() if ROLE_GROUP.get(p["role"],"")=="mafiya" or CUSTOM_ROLES.get(p["role"],{}).get("group")=="mafiya")
    yakka = len(al)-tinch-maf
    txt = f"🎮 O'YIN - {game['day_num']}-KUN\n\n👥 Tirik o'yinchilar ({len(al)} ta):\n"
    for pid, p in al.items(): txt += f"• {p['name']}\n"
    txt += f"\n😇 Tinchlar - {tinch}\n🔪 Mafiyalar - {maf}\n👤 Yakkalar - {yakka}\n📊 Jami: {len(al)}"
    return txt

def check_win():
    al=alive()
    maf=[p for p in al.values() if ROLE_GROUP.get(p["role"],"")=="mafiya" or CUSTOM_ROLES.get(p["role"],{}).get("group")=="mafiya"]
    odd=[p for p in al.values() if ROLE_GROUP.get(p["role"],"")!="mafiya" and CUSTOM_ROLES.get(p["role"],{}).get("group")!="mafiya"]
    if not maf:
        for pid in al:
            u=get_user(pid); u["win"]+=1; u["tanga"]+=sett["win_tanga"]; u["olmoz"]+=sett["win_olmoz"]; u["all_games"]+=1
        sett["total_games"]=sett.get("total_games",0)+1; save()
        send_all(f"🎉 ODDIY ODAMLAR YUTDI!\n\nHar biriga +{sett['win_tanga']} 🪙 +{sett['win_olmoz']} 💎"); game["on"]=False; game["players"]={}; lobby["players"]={}; return True
    if len(maf) >= len(odd):
        for pid in al:
            if ROLE_GROUP.get(game["players"][pid]["role"],"")=="mafiya":
                u=get_user(pid); u["win"]+=1; u["tanga"]+=sett["win_tanga"]; u["olmoz"]+=sett["win_olmoz"]; u["all_games"]+=1
        sett["total_games"]=sett.get("total_games",0)+1; save()
        send_all(f"🔪 MAFIYA YUTDI!\n\nMafiya jamoasiga +{sett['win_tanga']} 🪙 +{sett['win_olmoz']} 💎"); game["on"]=False; game["players"]={}; lobby["players"]={}; return True
    return False

def lobby_text():
    txt="🎮 MAFIYA O'YINI BOSHLANMOQDA!\n\n"
    if lobby["players"]:
        txt+=f"👥 Ishtirokchilar ({len(lobby['players'])} ta):\n"
        for uid, uname in lobby["players"].items(): txt+=f"{uname}\n"
    else: txt+="👥 Ishtirokchilar: Hali hech kim yo'q!\n"
    txt+=f"\nMinimalka: {sett['min_players']} ta\nBoshlash: /start_game"
    return txt

def lobby_kb():
    kb=InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("➕  QO'SHILISH", callback_data="lobby_join_btn"))
    kb.add(InlineKeyboardButton("🎮  BOTGA O'TISH", url=f"https://t.me/{BOT_USERNAME}?start=join_{lobby.get('chat_id',0)}"))
    return kb
# === BITTA CALLBACK - HAMMA KNOPKA SHU YERDA ===
@bot.callback_query_handler(func=lambda c: True)
def all_callbacks(c):
    uid=str(c.from_user.id); u=get_user(c.from_user.id, c.from_user.first_name); d=c.data
    try:
        if d=="check_sub":
            if check_sub(c.from_user.id): bot.edit_message_text("✅ Obuna bo'lding!", c.message.chat.id, c.message.message_id, reply_markup=main_kb())
            else: bot.answer_callback_query(c.id, "Hali hamma kanalga obuna bo'lmading! ⚠️")
            return
        if d=="back":
            bot.edit_message_text(f"🔥 MYTH MAFIYA\n\n🪙 {u['tanga']} | 💎 {u['olmoz']}", c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
        if d=="profile":
            roles_txt=""
            if u.get("active_roles"):
                for i,r in enumerate(u.get("active_roles",[]),1): roles_txt+=f"{i}. {r}\n"
            else: roles_txt="Yo'q"
            txt=(f"👤 {u['name']}\n\n💵 Dollar: {u.get('tanga',0)}\n💎 Olmos: {u.get('olmoz',0)}\n💰 Oltin: {u.get('oltin',0)}\n\n🛡 Himoya: {u.get('himoya',0)}\n📁 Hujjat: {u.get('hujjat',0)}\n⚖️ Osishdan himoya qilish: {u.get('osish_himoya',0)}\n⛑️ Qotildan himoya: {u.get('qotil_himoya',0)}\n🔫 Miltiq: {u.get('miltiq',0)}\n💊 Doridan himoya: {u.get('dori_himoya',0)}\n🎭 Maska: {u.get('maska',0)}\n🪤 Sirpanishdan himoya: {u.get('sirpanish_himoya',0)}\n🔰 Geroydan himoya: {u.get('geroy_himoya',0)}\n\n🎯 G‘alaba: {u.get('win',0)}\n🎲 Barcha o‘yinlar: {u.get('all_games',0)}\n\n🃏 Faol rollar:\n{roles_txt}")
            bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
        if d=="shop":
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("🎭 ROLLAR", callback_data="shop_roles"))
            kb.add(InlineKeyboardButton("🛡 HIMoya BUYUMLARI", callback_data="shop_items"))
            kb.add(InlineKeyboardButton(f"💰 TANGA - {sett['buy_tanga_amount']} 🪙 = {sett['buy_tanga_stars']} ⭐", callback_data="shop_buy_tanga"))
            kb.add(InlineKeyboardButton(f"💎 ALMAZ - {sett['buy_olmoz_amount']} 💎 = {sett['buy_olmoz_stars']} ⭐", callback_data="shop_buy_olmoz"))
            kb.add(InlineKeyboardButton("🔄 ALMASHTIRISH", callback_data="shop_exchange"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="back"))
            bot.edit_message_text(f"🛒 DO'KON\n\n🪙 {u['tanga']} | 💎 {u['olmoz']}", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="shop_roles":
            kb=InlineKeyboardMarkup()
            for k,(name,t,o) in ROLES.items():
                price=f"{t} 🪙" if t else f"{o} 💎" if o else "TEKIN"
                kb.add(InlineKeyboardButton(f"{name} - {price}", callback_data=f"buy_{k}"))
            for k,v in CUSTOM_ROLES.items():
                if v.get("in_shop"): kb.add(InlineKeyboardButton(f"{v['name']} - {v['price']} {v['price_type']}", callback_data=f"buy_custom_{k}"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="shop"))
            bot.edit_message_text("🛒 DO'KON - ROLLAR:", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("buy_"):
            k=d[4:]
            if k.startswith("custom_"):
                ck=k[7:]; v=CUSTOM_ROLES[ck]
                if v["price_type"]=="tanga" and u["tanga"]>=v["price"]: u["tanga"]-=v["price"]; u["role_buy"]=ck
                elif v["price_type"]=="olmoz" and u["olmoz"]>=v["price"]: u["olmoz"]-=v["price"]; u["role_buy"]=ck
                elif v["price_type"]=="free": u["role_buy"]=ck
                else: bot.answer_callback_query(c.id, "Puling yetmaydi! ⚠️"); return
                if v["name"] not in u.get("active_roles",[]): u.setdefault("active_roles",[]).append(v["name"])
                save(); bot.answer_callback_query(c.id, "Sotib olding! ✅"); return
            if k in ROLES:
                name,t,o=ROLES[k]
                if u["tanga"]<t or u["olmoz"]<o: bot.answer_callback_query(c.id, "Puling yetmaydi! ⚠️"); return
                u["tanga"]-=t; u["olmoz"]-=o; u["role_buy"]=k
                if name not in u.get("active_roles",[]): u.setdefault("active_roles",[]).append(name)
                save(); bot.answer_callback_query(c.id, f"{name} ni sotib olding! 🎉")
            return
        if d=="shop_items":
            kb=InlineKeyboardMarkup()
            for k,v in SHOP_ITEMS.items():
                if not v["on"]: continue
                price=f"{v['price']} 🪙" if v["type"]=="tanga" else f"{v['price']} 💎"
                kb.add(InlineKeyboardButton(f"{v['name']} - {price}", callback_data=f"buyitem_{k}"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="shop"))
            bot.edit_message_text("🛒 HIMoya BUYUMLARI:", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("buyitem_"):
            k=d[8:]; v=SHOP_ITEMS[k]
            if v["type"]=="tanga":
                if u["tanga"]<v["price"]: bot.answer_callback_query(c.id, "Tanga yetmaydi!"); return
                u["tanga"]-=v["price"]
            else:
                if u["olmoz"]<v["price"]: bot.answer_callback_query(c.id, "Olmos yetmaydi!"); return
                u["olmoz"]-=v["price"]
            u[k]=u.get(k,0)+1; save(); bot.answer_callback_query(c.id, f"{v['name']} sotib olding! ✅"); return
        if d=="shop_buy_tanga":
            kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton(f"✅ SOTIB OLISH - {sett['buy_tanga_stars']} ⭐", callback_data="confirm_buy_tanga")); kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="shop"))
            bot.edit_message_text(f"💰 TANGA\n{sett['buy_tanga_amount']} 🪙 = {sett['buy_tanga_stars']} ⭐", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="shop_buy_olmoz":
            kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton(f"✅ SOTIB OLISH - {sett['buy_olmoz_stars']} ⭐", callback_data="confirm_buy_olmoz")); kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="shop"))
            bot.edit_message_text(f"💎 ALMAZ\n{sett['buy_olmoz_amount']} 💎 = {sett['buy_olmoz_stars']} ⭐", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="confirm_buy_tanga":
            bot.send_invoice(c.message.chat.id, title="Tanga sotib olish", description=f"{sett['buy_tanga_amount']} tanga", invoice_payload=f"buy_tanga_{uid}", provider_token="", currency="XTR", prices=[telebot.types.LabeledPrice("Tanga", sett['buy_tanga_stars'])]); return
        if d=="confirm_buy_olmoz":
            bot.send_invoice(c.message.chat.id, title="Almaz sotib olish", description=f"{sett['buy_olmoz_amount']} almaz", invoice_payload=f"buy_olmoz_{uid}", provider_token="", currency="XTR", prices=[telebot.types.LabeledPrice("Almaz", sett['buy_olmoz_stars'])]); return
        if d=="shop_exchange":
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton(f"🪙 → 💎 {sett['tanga_to_olmoz']} 🪙 = 1 💎", callback_data="ex_t2o"))
            kb.add(InlineKeyboardButton(f"💎 → 🪙 1 💎 = {sett['olmoz_to_tanga']} 🪙", callback_data="ex_o2t"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="shop"))
            bot.edit_message_text(f"🔄 ALMASHTIRISH\n\n🪙 {u['tanga']} | 💎 {u['olmoz']}", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="ex_t2o": bot.send_message(c.message.chat.id, "Necha 💎 olmoqchisan? Raqam yoz!"); wait[c.from_user.id]="ex_t2o_amount"; return
        if d=="ex_o2t": bot.send_message(c.message.chat.id, "Necha 💎 almashtirasan? Raqam yoz!"); wait[c.from_user.id]="ex_o2t_amount"; return
        if d=="top":
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("🏆 Top Yutganlar", callback_data="top_wins"))
            kb.add(InlineKeyboardButton("👥 Top Guruhlar", callback_data="top_groups"))
            kb.add(InlineKeyboardButton("🪙 Top Pul", callback_data="top_coins"))
            kb.add(InlineKeyboardButton("💎 Top Olmos", callback_data="top_diam"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="back"))
            bot.edit_message_text("🏆 TOP10 - Tanla:", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("top_"):
            if d=="top_wins": top=sorted(users.items(), key=lambda x: x[1].get("win",0), reverse=True)[:10]; txt="🏆 TOP YUTGANLAR:\n\n"; key="win"; unit="ta"
            elif d=="top_coins": top=sorted(users.items(), key=lambda x: x[1].get("tanga",0), reverse=True)[:10]; txt="🪙 TOP PUL:\n\n"; key="tanga"; unit="🪙"
            elif d=="top_diam": top=sorted(users.items(), key=lambda x: x[1].get("olmoz",0), reverse=True)[:10]; txt="💎 TOP OLMOS:\n\n"; key="olmoz"; unit="💎"
            elif d=="top_groups": top=sorted(users.items(), key=lambda x: x[1].get("group_wins",0), reverse=True)[:10]; txt="👥 TOP GURUHLAR:\n\n"; key="group_wins"; unit="ta"
            else: return
            for i,(k,v) in enumerate(top,1): txt+=f"{i}. {v['name']} - {v.get(key,0)} {unit}\n"
            kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="top"))
            bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="bonus":
            today=str(datetime.date.today())
            if u["last"]==today: bot.answer_callback_query(c.id, "Bugungi bonusni olding!"); return
            u["day"]=u["day"]+1 if u["day"]<7 else 1
            bonus=sett["bonus7"] if u["day"]==7 else sett["bonus1"]+(u["day"]-1)*5
            u["tanga"]+=bonus; u["olmoz"]+=1; u["last"]=today; save()
            bot.edit_message_text(f"🎁 BONUS!\n\n{u['day']}-kun: +{bonus} 🪙 +1 💎", c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
        if d=="promo": bot.send_message(c.message.chat.id, "Promo-kodni yoz:\n/promo MYTH777"); bot.answer_callback_query(c.id); return
        if d=="referal":
            link=f"https://t.me/{BOT_USERNAME}?start={uid}"
            txt=f"👥 DO'ST CHAQIRISH!\n\n🔗 Link:\n{link}\n\n💰 Har bir do'st: +{sett['ref_tanga']} 🪙 +{sett['ref_olmoz']} 💎\nYangi kelganga: +{sett.get('ref_new_tanga',20)} 🪙 +{sett.get('ref_new_olmoz',1)} 💎"
            bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=main_kb()); return
        if d=="give_menu": bot.send_message(c.message.chat.id, "🎁 Sovg'a:\n🪙 /send @user 100\n💎 /give @user 10"); bot.answer_callback_query(c.id); return
        if d=="lobby_join_btn":
            uname=f"@{c.from_user.username}" if c.from_user.username else c.from_user.first_name
            if c.from_user.id not in lobby["players"]:
                lobby["players"][c.from_user.id]=uname; game["players"][c.from_user.id]={"name":c.from_user.first_name,"role":None,"alive":True}
                bot.edit_message_text(lobby_text(), c.message.chat.id, c.message.message_id, reply_markup=lobby_kb())
                bot.answer_callback_query(c.id, "Qo'shilding! ✅")
            else: bot.answer_callback_query(c.id, "Allaqachon qo'shilgansan!")
            return
        if d.startswith("night_"):
            target=int(d[6:]); role=game["players"].get(c.from_user.id,{}).get("role")
            if role in CUSTOM_ROLES: send_all(CUSTOM_ROLES[role]["night_text"])
            elif role in ROLES:
                rname=ROLES[role][0]
                if rname in NIGHT_TEXT: send_all(NIGHT_TEXT[rname])
            if role in ["mafiya","don","vampir","bori","manyak","kimyogar"] or CUSTOM_ROLES.get(role,{}).get("ability")=="killer":
                game["night"]["mafiya"]=target; bot.answer_callback_query(c.id, "Tanlading! ✅")
                if "doktor" in game["night"] or not any(p["role"]=="doktor" for p in game["players"].values()): finish_night()
                return
            elif role=="doktor" or CUSTOM_ROLES.get(role,{}).get("ability")=="healer":
                game["night"]["doktor"]=target; bot.answer_callback_query(c.id, "Davolading! ✅")
                if "mafiya" in game["night"]: finish_night()
                return
            # YANGISI - TO'G'RI, faqat tanlaydi, bilmaydi!
            elif role in ["sherif","komissar","folbin"] or CUSTOM_ROLES.get(role,{}).get("ability")=="checker":
                game["night"]["checker"] = target  # Faqat tanlagani yoziladi, rol yozilmaydi!
                bot.answer_callback_query(c.id, "Tanlading! ✅")
                try:
                    bot.edit_message_text(
                       f"✅ Tanlading: {game['players'][target]['name']}\n\nKut, tun tugashini kuta tur...",
                       c.message.chat.id, c.message.message_id
                    )
                except: pass
                return
            
        if d.startswith("vote_"):
            target=int(d[5:])
            if game["phase"]!="day": return
            if c.from_user.id not in alive(): bot.answer_callback_query(c.id, "Sen o'lgansan!"); return
            game["votes"][c.from_user.id]=target; bot.answer_callback_query(c.id, "Ovoz berding! ✅")
            bot.edit_message_text(f"✅ Ovozing qabul qilindi!\nTanlading: {game['players'][target]['name']}", c.message.chat.id, c.message.message_id); return
        # ADMIN
        if d=="a_back": bot.edit_message_text("👑 ADMIN PANEL", c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
        if d=="a_roles":
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("➕ YARATISH", callback_data="role_create"))
            kb.add(InlineKeyboardButton("➖ O'CHIRISH", callback_data="role_delete_list"))
            kb.add(InlineKeyboardButton("📋 RO'YXAT", callback_data="role_list"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_back"))
            bot.edit_message_text(f"🎭 ROLLAR\nJami: {len(ROLES)+len(CUSTOM_ROLES)} ta", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="role_create": bot.send_message(c.message.chat.id, "🃏 1/7 - Rol nomini yoz!"); wait[c.from_user.id]="new_role_name"; bot.answer_callback_query(c.id); return
        if d.startswith("role_group_"):
            tmp=wait.get(c.from_user.id,{})
            if isinstance(tmp,dict): tmp["group"]=d.replace("role_group_","")
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("🪙 Tanga", callback_data="role_price_tanga"))
            kb.add(InlineKeyboardButton("💎 Olmos", callback_data="role_price_olmoz"))
            kb.add(InlineKeyboardButton("🆓 Tekin", callback_data="role_price_free"))
            bot.edit_message_text(f"Rol: {tmp.get('name')}\n3/7 - Narxi nimada?", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("role_price_"):
            tmp=wait.get(c.from_user.id,{}); tmp["price_type"]=d.replace("role_price_","")
            if tmp["price_type"]=="free": tmp["price"]=0; tmp["step"]="night_text"; bot.send_message(c.message.chat.id, "4/7 - Tun matnini yoz!"); return
            tmp["step"]="price"; bot.send_message(c.message.chat.id, "Narxini yoz! Masalan: 200"); return
        if d.startswith("role_ability_"):
            tmp=wait.get(c.from_user.id,{}); tmp["ability"]=d.replace("role_ability_",""); tmp["step"]="desc"; bot.send_message(c.message.chat.id, "6/7 - Tavsifini yoz!"); return
        if d.startswith("role_shop_"):
            tmp=wait.get(c.from_user.id,{}); in_shop=d.replace("role_shop_","")=="yes"
            key=tmp["name"].lower().replace(" ","_")
            CUSTOM_ROLES[key]={"name":tmp["name"],"group":tmp["group"],"price_type":tmp["price_type"],"price":tmp.get("price",0),"night_text":tmp["night_text"],"ability":tmp["ability"],"desc":tmp["desc"],"in_shop":in_shop}
            save(); wait.pop(c.from_user.id,None)
            bot.edit_message_text(f"✅ ROL YARATILDI!\n🎭 {tmp['name']}\n👥 {tmp['group']} | 💰 {tmp.get('price',0)} {tmp['price_type']} | ⚡ {tmp['ability']}", c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
        if d=="role_delete_list":
            kb=InlineKeyboardMarkup()
            for k,(name,t,o) in ROLES.items(): kb.add(InlineKeyboardButton(f"❌ {name}", callback_data=f"role_del_confirm_{k}"))
            for k,v in CUSTOM_ROLES.items(): kb.add(InlineKeyboardButton(f"❌ {v['name']}", callback_data=f"role_del_confirm_{k}"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_roles"))
            bot.edit_message_text("➖ Qaysini o'chirasiz?", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("role_del_confirm_"):
            key=d.replace("role_del_confirm_","")
            name=ROLES.get(key,("",0,0))[0] if key in ROLES else CUSTOM_ROLES.get(key,{}).get("name",key)
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("✅ HA, O'CHIR", callback_data=f"role_del_yes_{key}"))
            kb.add(InlineKeyboardButton("❌ YO'Q", callback_data="role_delete_list"))
            bot.edit_message_text(f"Rostdan {name} ni o'chirasizmi?", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("role_del_yes_"):
            key=d.replace("role_del_yes_","")
            if key in CUSTOM_ROLES: del CUSTOM_ROLES[key]
            elif key in ROLES: del ROLES[key]; save_roles()
            save(); bot.answer_callback_query(c.id, "O'chirildi! ✅")
            bot.edit_message_text(f"✅ {key} o'chirildi!", c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
        if d=="role_list":
            txt="📋 HAMMA ROLLAR:\n\n"
            for k,(name,t,o) in ROLES.items(): txt+=f"{name} - {t}🪙 {o}💎\n"
            for k,v in CUSTOM_ROLES.items(): txt+=f"{v['name']} - {v['price']} {v['price_type']} | {v['group']}\n"
            kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_roles"))
            bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="a_money": bot.send_message(c.message.chat.id, "💰 /money @user 100 deb yoz!"); return
        if d=="a_promo": bot.send_message(c.message.chat.id, "🎁 Yangi promo kodni yoz! Masalan: MYTH777"); wait[c.from_user.id]="promo_code"; return
        if d=="promo_list":
            kb=InlineKeyboardMarkup(); txt="📋 PROMO RO'YXATI:\n\n"
            for code,v in promos.items():
                if isinstance(v,dict): txt+=f"{code} - {v['type']} {v.get('value',0)} {v.get('role','')}\n"
                else: txt+=f"{code} - {v} 🪙\n"
                kb.add(InlineKeyboardButton(f"❌ {code}", callback_data=f"promo_del_{code}"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_back"))
            bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("promo_del_"):
            code=d.replace("promo_del_","")
            if code in promos: del promos[code]; save()
            bot.answer_callback_query(c.id, "O'chirildi! ✅"); return
        if d.startswith("promo_type_"):
            tmp=wait.get(c.from_user.id,{})
            if isinstance(tmp,dict): tmp["type"]=d.replace("promo_type_",""); tmp["promo_step"]="value"
            if tmp["type"]=="rol":
                kb=InlineKeyboardMarkup()
                for k,(name,t,o) in ROLES.items(): kb.add(InlineKeyboardButton(name, callback_data=f"promo_role_{k}"))
                bot.edit_message_text("Qaysi rol berilsin?", c.message.chat.id, c.message.message_id, reply_markup=kb); return
            bot.send_message(c.message.chat.id, "Nechta berilsin? Raqam yoz!"); return
        if d.startswith("promo_role_"):
            rk=d.replace("promo_role_",""); tmp=wait.get(c.from_user.id,{}); code=tmp.get("code","").upper()
            promos[code]={"type":"rol","value":0,"role":rk}; save(); wait.pop(c.from_user.id,None)
            bot.edit_message_text(f"✅ Promo: {code} = 🎭 {rk}", c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
        if d=="a_sub":
            txt="📢 MAJBURIY OBUNA\n\n"
            for ch in channels: txt+=f"- {ch}\n"
            txt+=f"\nQo'shish: /addch @kanal\nO'chirish: /delch @kanal"
            bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
        if d=="a_stat":
            total_tanga=sum(v.get("tanga",0) for v in users.values()); total_olmoz=sum(v.get("olmoz",0) for v in users.values())
            bot.edit_message_text(f"📊 STATISTIKA:\n\n👥 Jami: {len(users)} ta\n🎮 Jami o'yin: {sett.get('total_games',0)}\n💰 Jami tanga: {total_tanga} 🪙\n💎 Jami almaz: {total_olmoz} 💎", c.message.chat.id, c.message.message_id, reply_markup=admin_kb()); return
        if d=="a_bonus":
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton(f"📅 1-kun: {sett['bonus1']} 🪙", callback_data="a_bonus1_edit"))
            kb.add(InlineKeyboardButton(f"📅 7-kun: {sett['bonus7']} 🪙", callback_data="a_bonus7_edit"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_back"))
            bot.edit_message_text("🎁 BONUS BOSHQARISH", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="a_bonus1_edit": bot.send_message(c.message.chat.id, "1-kun bonusini yoz!"); wait[c.from_user.id]="bonus1"; return
        if d=="a_bonus7_edit": bot.send_message(c.message.chat.id, "7-kun bonusini yoz!"); wait[c.from_user.id]="bonus7"; return
        if d=="a_shop_items":
            kb=InlineKeyboardMarkup()
            for k,v in SHOP_ITEMS.items():
                st="✅ ON" if v["on"] else "❌ OFF"
                kb.add(InlineKeyboardButton(f"{v['name']} - {v['price']} - {st}", callback_data=f"a_item_{k}"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_back"))
            bot.edit_message_text("🛒 BUYUMLAR:", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("a_item_"):
            k=d[7:]; v=SHOP_ITEMS[k]
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("✅ YOQISH / ❌ O'CHIRISH", callback_data=f"a_toggle_{k}"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_shop_items"))
            bot.edit_message_text(f"{v['name']}\nNarx: {v['price']}", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d.startswith("a_toggle_"):
            k=d[9:]; SHOP_ITEMS[k]["on"]=not SHOP_ITEMS[k]["on"]; save(); bot.answer_callback_query(c.id, "O'zgartirildi! ✅"); return
        if d=="a_shop_set":
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton(f"🔄 {sett['tanga_to_olmoz']} 🪙 = 1 💎", callback_data="a_kurs_t2o"))
            kb.add(InlineKeyboardButton(f"🔄 1 💎 = {sett['olmoz_to_tanga']} 🪙", callback_data="a_kurs_o2t"))
            kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_back"))
            bot.edit_message_text("🛒 NARX / KURS", c.message.chat.id, c.message.message_id, reply_markup=kb); return
        if d=="a_kurs_t2o": bot.send_message(c.message.chat.id, "Necha 🪙 = 1 💎 ?"); wait[c.from_user.id]="kurs_t2o"; return
        if d=="a_kurs_o2t": bot.send_message(c.message.chat.id, "1 💎 = Necha 🪙 ?"); wait[c.from_user.id]="kurs_o2t"; return
        if d=="a_settings": bot.send_message(c.message.chat.id, f"Hozir minimalka: {sett['min_players']}\nYangi minimalkani yoz!"); wait[c.from_user.id]="min"; return
        if d=="a_xabar": bot.send_message(c.message.chat.id, "📢 Hammaga yuboriladigan xabarni yoz!"); wait[c.from_user.id]="xabar"; return
        bot.answer_callback_query(c.id, "Bu knopka hali ulanmagan!")
    except Exception as e:
        print("CALLBACK XATO:", e)
        try: bot.answer_callback_query(c.id, "Xato bo'ldi, qayta bosing!")
        except: pass

# === BUYRUQLAR ===
@bot.message_handler(commands=['start'])
def start(m):
    u=get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    a=m.text.split()
    if len(a)>1 and a[1].startswith("join_"):
        chat_id=int(a[1].replace("join_","")); uname=f"@{m.from_user.username}" if m.from_user.username else m.from_user.first_name
        if m.from_user.id not in lobby["players"]:
            lobby["players"][m.from_user.id]=uname; game["players"][m.from_user.id]={"name":m.from_user.first_name,"role":None,"alive":True}; game["chat"]=chat_id
            try: bot.edit_message_text(lobby_text(), chat_id, lobby["msg_id"], reply_markup=lobby_kb())
            except: pass
        bot.send_message(m.chat.id, "Siz o'yinga muvaffaqiyatli qo'shildingiz! ✅"); return
    if len(a)>1 and a[1] in users and a[1]!=str(m.from_user.id):
        if str(m.from_user.id) not in users[a[1]].get("ref_list", []):
            users[a[1]]["tanga"]+=sett["ref_tanga"]; users[a[1]]["olmoz"]+=sett["ref_olmoz"]; users[a[1]]["ref"]+=1
            users[a[1]].setdefault("ref_list",[]).append(str(m.from_user.id))
            u["tanga"]+=sett.get("ref_new_tanga",20); u["olmoz"]+=sett.get("ref_new_olmoz",1); save()
            try: bot.send_message(int(a[1]), f"🎉 Yangi do'sting keldi: {m.from_user.first_name}!\n+{sett['ref_tanga']} 🪙 +{sett['ref_olmoz']} 💎 olding!")
            except: pass
    if m.chat.type in ["group","supergroup"]:
        try:
            bot.send_message(m.from_user.id, f"🔥 MYTH MAFIYA GA XUSH KELIBSIZ!\n\n👤 {u['name']}\n🪙 Tanga: {u['tanga']}\n💎 Almaz: {u['olmoz']}", reply_markup=main_kb())
            bot.reply_to(m, f"@{m.from_user.username or m.from_user.first_name} - Lichkaga qara! 👉")
        except: bot.reply_to(m, "Avval lichkada /start bos! 👉 @"+BOT_USERNAME)
        return
    if not check_sub(m.from_user.id):
        bot.send_message(m.chat.id, "⚠️ O'ynash uchun avval hamma kanalga obuna bo'l!", reply_markup=sub_kb()); return
    bot.send_message(m.chat.id, f"🔥 MYTH MAFIYA GA XUSH KELIBSIZ!\n\n👤 {u['name']}\n🪙 Tanga: {u['tanga']}\n💎 Almaz: {u['olmoz']}\n🏆 Yutgan: {u['win']} ta\n\n💎 /give @user 10 = Almaz berish\n🪙 /send @user 100 = Tanga berish", reply_markup=main_kb())

@bot.message_handler(commands=['admin'])
def admin(m):
    if m.from_user.id not in ADMINS: bot.reply_to(m, "Sen Admin emassan! ⛔"); return
    bot.send_message(m.chat.id, "👑 ADMIN PANEL - MYTH MAFIYA", reply_markup=admin_kb())

@bot.message_handler(commands=['money'])
def money_cmd(m):
    if m.from_user.id not in ADMINS: bot.reply_to(m, "Sen Admin emassan! ⛔"); return
    args=m.text.split(); nums=[int(a) for a in args[1:] if a.isdigit()]; target_str=None
    for a in args[1:]:
        if a.startswith("@"): target_str=a[1:].lower()
    target_id=None; amount=None
    if target_str:
        for uid,ud in users.items():
            if ud.get("username","").lower()==target_str: target_id=int(uid); break
        if not target_id: bot.reply_to(m, f"❌ @{target_str} topilmadi!"); return
        if nums: amount=nums[0]
    elif m.reply_to_message:
        target_id=m.reply_to_message.from_user.id
        if nums: amount=nums[0]
    elif len(nums)==1: target_id=m.from_user.id; amount=nums[0]
    else: bot.reply_to(m, "❓ /money @user 100"); return
    target=get_user(target_id); target["tanga"]+=amount; save()
    bot.reply_to(m, f"✅ {target['name']} ga +{amount} 🪙 berildi!")

@bot.message_handler(commands=['addch'])
def addch(m):
    if m.from_user.id not in ADMINS: return
    ch=m.text.split()[1] if len(m.text.split())>1 else None
    if ch: channels.append(ch); save(); bot.reply_to(m, f"✅ {ch} qo'shildi!")
@bot.message_handler(commands=['delch'])
def delch(m):
    if m.from_user.id not in ADMINS: return
    ch=m.text.split()[1] if len(m.text.split())>1 else None
    if ch in channels: channels.remove(ch); save(); bot.reply_to(m, f"❌ {ch} o'chirildi!")

@bot.message_handler(commands=['promo'])
def promo_cmd(m):
    if len(m.text.split())<2: bot.reply_to(m, "❓ /promo KOD"); return
    code=m.text.split()[1].upper()
    if code not in promos: bot.reply_to(m, "Promo-kod noto'g'ri! ❌"); return
    u=get_user(m.from_user.id); v=promos[code]
    if isinstance(v,dict):
        if v["type"]=="tanga": u["tanga"]+=v["value"]; bot.reply_to(m, f"🎉 +{v['value']} 🪙 olding!")
        elif v["type"]=="olmoz": u["olmoz"]+=v["value"]; bot.reply_to(m, f"🎉 +{v['value']} 💎 olding!")
        elif v["type"]=="rol":
            u["role_buy"]=v["role"]
            rn=ROLES.get(v["role"],("",0,0))[0] if v["role"] in ROLES else CUSTOM_ROLES.get(v["role"],{}).get("name",v["role"])
            if rn not in u.get("active_roles",[]): u.setdefault("active_roles",[]).append(rn)
            bot.reply_to(m, f"🎉 🎭 {rn} rolini olding!")
    else: u["tanga"]+=v; bot.reply_to(m, f"🎉 +{v} 🪙 olding!")
    save()

@bot.message_handler(commands=['give','send'])
def give_cmd(m):
    is_coin=m.text.startswith("/send")
    sender=get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    args=m.text.split(); nums=[int(a) for a in args[1:] if a.isdigit()]; target_str=None
    for a in args[1:]:
        if a.startswith("@"): target_str=a[1:].lower()
    target_id=None; amount=None
    if target_str:
        for uid,ud in users.items():
            if ud.get("username","").lower()==target_str: target_id=int(uid); break
        if not target_id: bot.reply_to(m, f"❌ @{target_str} topilmadi!"); return
        if nums: amount=nums[0]
    elif m.reply_to_message:
        target_id=m.reply_to_message.from_user.id
        if nums: amount=nums[0]
    elif len(nums)>=2: target_id=nums[0]; amount=nums[1]
    else: bot.reply_to(m, "❓ /send @user 100 yoki /give @user 10"); return
    if not target_id or not amount or amount<=0: bot.reply_to(m, "❓ Misol: /send @user 100"); return
    if target_id==m.from_user.id: bot.reply_to(m, "❌ O'zingga bera olmaysan!"); return
    target=get_user(target_id)
    if is_coin:
        if sender["tanga"]<amount: bot.reply_to(m, f"❌ Tangang yetmaydi! Senda: {sender['tanga']} 🪙"); return
        sender["tanga"]-=amount; target["tanga"]+=amount; save()
        bot.reply_to(m, f"✅ {sender['name']} → {target['name']}\n🪙 {amount} ta TANGA berildi!")
    else:
        if sender["olmoz"]<amount: bot.reply_to(m, f"❌ Olmosing yetmaydi! Senda: {sender['olmoz']} 💎"); return
        sender["olmoz"]-=amount; target["olmoz"]+=amount; save()
        bot.reply_to(m, f"✅ {sender['name']} → {target['name']}\n💎 {amount} ta ALMAZ berildi!")
    try: bot.send_message(target_id, f"🎉 {sender['name']} senga {amount} {'🪙' if is_coin else '💎'} berdi!")
    except: pass

@bot.message_handler(func=lambda m: m.text and m.text.lower().strip() in ["game","/game","o'yin","oyin"])
def game_lobby_start(m):
    if m.chat.type in ["group","supergroup"] and not is_group_admin(m.chat.id, m.from_user.id) and m.from_user.id not in ADMINS:
        bot.reply_to(m, "⛔ O'yinni faqat guruh admini boshlay oladi!"); return
    get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    lobby["players"]={}; lobby["chat_id"]=m.chat.id; game["chat"]=m.chat.id
    msg=bot.send_message(m.chat.id, lobby_text(), reply_markup=lobby_kb()); lobby["msg_id"]=msg.message_id

@bot.message_handler(commands=['start_game'])
def start_game(m):
    if m.chat.type in ["group","supergroup"] and not is_group_admin(m.chat.id, m.from_user.id) and m.from_user.id not in ADMINS:
        bot.reply_to(m, "⛔ O'yinni faqat guruh admini boshlay oladi!"); return
    if len(game["players"])<sett["min_players"]: bot.reply_to(m, f"Kamida {sett['min_players']} kishi kerak! Hozir {len(game['players'])} ta."); return
    n=len(game["players"])
    roles_list=["mafiya","mafiya","don","doktor","sherif"]+["oddiy"]*(n-5)
    if n>=8: roles_list+=["manyak"]
    if n>=10: roles_list+=["vampir","advokat"]
    if n>=12: roles_list+=["bomba","folbin"]
    random.shuffle(roles_list)
    for (pid,p),r in zip(game["players"].items(), roles_list):
        buy=users.get(str(pid),{}).get("role_buy")
        if buy: r=buy
        p["role"]=r
        rn=ROLES.get(r,(r,0,0))[0] if r in ROLES else CUSTOM_ROLES.get(r,{}).get("name",r)
        try: bot.send_message(pid, f"🎭 SENING ROLING: {rn}\n\nHech kimga aytma! 🤫")
        except: pass
    game["on"]=True; game["day_num"]=1
    send_all(f"🎮 O'YIN BOSHLANDI! {n} ta odam!\n\n🌙 1-KECHA BOSHLANDI! Shahar uxlayapti... 🌙"); start_night()

def start_night():
    game["phase"]="night"; game["night"]={}; game["votes"]={}
    kb=InlineKeyboardMarkup()
    for pid,p in alive().items(): kb.add(InlineKeyboardButton(f"🎯 {p['name']}", callback_data=f"night_{pid}"))
    for pid,p in alive().items():
        if p["role"] in ["mafiya","don","vampir","bori","manyak","kimyogar"] or CUSTOM_ROLES.get(p["role"],{}).get("ability")=="killer":
            try: bot.send_message(pid, "🌙 KECHA - Kimni o'ldirasan? Tanla!", reply_markup=kb)
            except: pass
        if p["role"]=="doktor" or CUSTOM_ROLES.get(p["role"],{}).get("ability")=="healer":
            try: bot.send_message(pid, "👨‍⚕️ KECHA - Kimni davolaysan? Tanla!", reply_markup=kb)
            except: pass
        if p["role"] in ["sherif","komissar","folbin"] or CUSTOM_ROLES.get(p["role"],{}).get("ability")=="checker":
            try: bot.send_message(pid, "🕵️ KECHA - Kimni tekshirasan? Tanla!", reply_markup=kb)
            except: pass
    kb2=InlineKeyboardMarkup(); kb2.add(InlineKeyboardButton("🤖 Botga O'tish", url=f"https://t.me/{BOT_USERNAME}"))
    send_all("🌙 KECHA BOSHLANDI! Shahar uxlayapti... 🌙\nMafiya va Doktor lichkada tanlasin!", reply_markup=kb2)

def finish_night():
    if game["phase"]!="night": return
    night=game["night"]; killed=night.get("mafiya"); healed=night.get("doktor")
    if killed and killed!=healed:
        send_all(f"🌅 Xayrli tong🌝\n\n☀️ {game['day_num']}-KUNDUZ BO'LDI!\n\n💀 Kecha {game['players'][killed]['name']} o'ldi!\n\n{game_status_text()}")
        kill_player(killed, "Mafiya"); return
    else: send_all(f"🌅 Xayrli tong🌝\n\n☀️ {game['day_num']}-KUNDUZ BO'LDI!\n\n😇 Kecha hech kim o'lmadi!\n\n{game_status_text()}")
    if check_win(): return
    start_day()

def kill_player(victim_id, killer_role="Mafiya"):
    game["players"][victim_id]["alive"]=False
    bot.send_message(victim_id, f"💀 Sizni {killer_role} o'ldirdi!\nSo'nggi so'zingiz uchun 45 soniya!")
    wait[victim_id]=f"lastword_{victim_id}"
    def after_45():
        if wait.get(victim_id,"").startswith("lastword_"):
            wait.pop(victim_id,None); send_all(f"💀 {game['players'][victim_id]['name']} hech narsa demay o'ldi..."); start_day()
    threading.Timer(45, after_45).start()

def start_day():
    game["phase"]="day"; game["votes"]={}
    kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton("🗳️ OVOZ BERISHGA O'TISH", url=f"https://t.me/{BOT_USERNAME}"))
    send_all(f"☀️ {game['day_num']}-KUNDUZ - OVOZ BERISH BOSHLANDI!\n\nHamma lichkaga o'tib ovoz bering!\n30 sekund!\n\n{game_status_text()}", reply_markup=kb)
    for pid in alive():
        kb2=InlineKeyboardMarkup()
        for target,p in alive().items():
            if target==pid: continue
            kb2.add(InlineKeyboardButton(f"🗳️ {p['name']} - OSISH", callback_data=f"vote_{target}"))
        try: bot.send_message(pid, f"🗳️ {game['day_num']}-KUNDUZ\nKimni osmoqchisiz?", reply_markup=kb2)
        except: pass
    threading.Timer(30, lambda: finish_day()).start()

def finish_day():
    if game["phase"]!="day": return
    if not game["votes"]:
        send_all("🗳️ Aholi kelisha olmadi (0 👍 | 0 👎)\nKecha bo'ladi!"); game["day_num"]+=1; start_night(); return
    target=max(game["votes"], key=game["votes"].get)
    yes=len(game["votes"]); no=len(alive())-yes
    send_all(f"🗳️ Ovoz: {yes} 👍 | {no} 👎\nRostdan ham {game['players'][target]['name']} ni osmoqchimisiz?")
    if get_user(target).get("osish_himoya",0)>0:
        u=get_user(target); u["osish_himoya"]-=1; save()
        send_all(f"🛡 {game['players'][target]['name']} osishdan himoya bilan qutildi!"); game["day_num"]+=1; start_night(); return
    game["players"][target]["alive"]=False
    send_all(f"🗳️ Ovoz bilan {game['players'][target]['name']} chiqarildi!\n\n{game_status_text()}")
    if check_win(): return
    game["day_num"]+=1; start_night()

@bot.pre_checkout_query_handler(func=lambda q: True)
def checkout(q): bot.answer_pre_checkout_query(q.id, ok=True)
@bot.message_handler(content_types=['successful_payment'])
def pay_success(m):
    payload=m.successful_payment.invoice_payload; u=get_user(m.from_user.id)
    if payload.startswith("buy_tanga"): u["tanga"]+=sett["buy_tanga_amount"]; save(); bot.reply_to(m, f"✅ +{sett['buy_tanga_amount']} 🪙 olding!")
    elif payload.startswith("buy_olmoz"): u["olmoz"]+=sett["buy_olmoz_amount"]; save(); bot.reply_to(m, f"✅ +{sett['buy_olmoz_amount']} 💎 olding!")

@bot.message_handler(func=lambda m: m.from_user.id in wait and not (m.text and m.text.startswith("/")))
def wait_handler(m):
    w=wait.get(m.from_user.id, "")
    if isinstance(w,str) and w.startswith("lastword_"):
        vid=int(w[9:]); wait.pop(m.from_user.id,None); send_all(f"💀 {game['players'][vid]['name']} ning so'nggi so'zi:\n\"{m.text}\""); start_day(); return
    if w=="new_role_name":
        wait[m.from_user.id]={"name":m.text,"step":"group"}
        kb=InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("😇 Tinch", callback_data="role_group_tinch"))
        kb.add(InlineKeyboardButton("🔪 Mafiya", callback_data="role_group_mafiya"))
        kb.add(InlineKeyboardButton("👤 Yakka", callback_data="role_group_yakka"))
        bot.reply_to(m, f"Rol: {m.text}\n2/7 - Qaysi guruh?", reply_markup=kb); return
    if isinstance(w,dict):
        step=w.get("step")
        if step=="price":
            try: w["price"]=int(m.text)
            except: bot.reply_to(m, "Faqat raqam yoz!"); return
            w["step"]="night_text"; bot.reply_to(m, "4/7 - Tun matnini yoz!"); return
        if step=="night_text":
            w["night_text"]=m.text; w["step"]="ability"
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("🔪 O'ldiradi", callback_data="role_ability_killer"))
            kb.add(InlineKeyboardButton("👨‍⚕️ Davolaydi", callback_data="role_ability_healer"))
            kb.add(InlineKeyboardButton("🕵️ Tekshiradi", callback_data="role_ability_checker"))
            kb.add(InlineKeyboardButton("💣 Bomba", callback_data="role_ability_bomber"))
            kb.add(InlineKeyboardButton("😴 Passiv", callback_data="role_ability_passive"))
            bot.reply_to(m, "5/7 - Bu rol nima qiladi?", reply_markup=kb); return
        if step=="desc":
            w["desc"]=m.text; w["step"]="shop"
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("✅ Ha, do'konda chiqsin", callback_data="role_shop_yes"))
            kb.add(InlineKeyboardButton("❌ Yo'q", callback_data="role_shop_no"))
            bot.reply_to(m, "7/7 - Do'konda sotilsinmi?", reply_markup=kb); return
        if w.get("promo_step")=="value":
            code=w.get("code","").upper(); typ=w.get("type")
            try: promos[code]={"type":typ,"value":int(m.text),"role":None}; save(); wait.pop(m.from_user.id,None); bot.reply_to(m, f"✅ Promo yaratildi!\nKod: {code} = +{m.text} {typ}")
            except: bot.reply_to(m, "Faqat raqam yoz!")
            return
    if w=="promo_code":
        wait[m.from_user.id]={"code":m.text.upper(),"promo_step":"type"}
        kb=InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("🪙 Pul", callback_data="promo_type_tanga"))
        kb.add(InlineKeyboardButton("💎 Olmos", callback_data="promo_type_olmoz"))
        kb.add(InlineKeyboardButton("🎭 Rol", callback_data="promo_type_rol"))
        bot.reply_to(m, f"Kod: {m.text.upper()}\nNima berilsin?", reply_markup=kb); return
    # Oddiy sozlamalar
    try:
        if w=="min": sett["min_players"]=int(m.text); save(); bot.reply_to(m, f"✅ Minimalka: {sett['min_players']} ta!")
        elif w=="xabar":
            cnt=0
            for uid in list(users.keys()):
                try: bot.send_message(uid, f"📢 MYTH MAFIYA XABARI!\n\n{m.text}"); cnt+=1
                except: pass
            bot.reply_to(m, f"✅ {cnt} ta odamga yuborildi!")
        elif w=="bonus1": sett["bonus1"]=int(m.text); save(); bot.reply_to(m, f"✅ 1-kun bonusi: {sett['bonus1']} 🪙")
        elif w=="bonus7": sett["bonus7"]=int(m.text); save(); bot.reply_to(m, f"✅ 7-kun bonusi: {sett['bonus7']} 🪙")
        elif w=="kurs_t2o": sett["tanga_to_olmoz"]=int(m.text); save(); bot.reply_to(m, f"✅ Endi {sett['tanga_to_olmoz']} 🪙 = 1 💎")
        elif w=="kurs_o2t": sett["olmoz_to_tanga"]=int(m.text); save(); bot.reply_to(m, f"✅ Endi 1 💎 = {sett['olmoz_to_tanga']} 🪙")
        elif w=="ex_t2o_amount":
            amt=int(m.text); need=amt*sett["tanga_to_olmoz"]; u=get_user(m.from_user.id)
            if u["tanga"]<need: bot.reply_to(m, f"❌ Yetmaydi! Kerak: {need} 🪙"); return
            u["tanga"]-=need; u["olmoz"]+=amt; save(); bot.reply_to(m, f"✅ -{need} 🪙 +{amt} 💎")
        elif w=="ex_o2t_amount":
            amt=int(m.text); u=get_user(m.from_user.id)
            if u["olmoz"]<amt: bot.reply_to(m, f"❌ Yetmaydi!"); return
            u["olmoz"]-=amt; u["tanga"]+=amt*sett["olmoz_to_tanga"]; save(); bot.reply_to(m, f"✅ -{amt} 💎 +{amt*sett['olmoz_to_tanga']} 🪙")
    except: bot.reply_to(m, "Xato! Faqat raqam yoz!")
    wait.pop(m.from_user.id, None)

print("MYTH MAFIYA BOT ISHLAYAPTI...")
bot.infinity_polling()
