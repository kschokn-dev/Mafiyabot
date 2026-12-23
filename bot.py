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
# PROMO YANGI FORMAT: {KOD: {type: tanga/olmoz/rol, value: 100, role: key}}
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
        for k,v in {"oltin":0,"himoya":0,"hujjat":0,"osish_himoya":0,"qotil_himoya":0,"miltiq":0,"dori_himoya":0,"maska":0,"sirpanish_himoya":0,"geroy_himoya":0,"all_games":0,"active_roles":[],"group_wins":0,"ref_new_tanga":20}.items():
            if k not in users[uid]: users[uid][k]=v
    return users[uid]

# --- ROLLAR - TO'LIQ ---
ROLES = load("roles.json", {
    "oddiy":("👤 Oddiy Odam",0,0),
    "mafiya":("🔪 Mafiya",0,0),"don":("👑 DON",0,10),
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
    "robin":("🏹 Robin Gud",0,15),
})
def save_roles(): json.dump(ROLES, open(path("roles.json"),"w"))

# Rol guruhi: tinch / mafiya / yakka
ROLE_GROUP = {"oddiy":"tinch","doktor":"tinch","sherif":"tinch","advokat":"tinch","farishta":"tinch","qoriqchi":"tinch","qiz":"tinch","folbin":"tinch","jurnalist":"tinch","qabr":"tinch","qorbobo":"tinch","konchi":"tinch","oshpaz":"tinch","komissar":"tinch","mafiya":"mafiya","don":"mafiya","vampir":"mafiya","bori":"mafiya","robin":"mafiya","manyak":"yakka","bomba":"yakka","joker":"yakka","minior":"yakka","kimyogar":"yakka"}

NIGHT_TEXT = {
    "Don":"🤵🏻 Don o'ljasini tanladi.","Mafiya":"🔪 Mafiya o'ljasini tanladi.",
    "Doktor":"👨‍⚕️ Doktor kimnidir davolashga ketdi.","Sherif":"🕵️ Sherif tekshirishga ketdi.",
    "Qorbobo":"🎅🏻 Qorbobo kimgadir sovg'a berishga ketdi!","Komissar":"🕵🏼 Komissar yovuzlarni qidirishga ketdi!",
    "Joker":"🤡 Joker hursandchilik qilishga ketdi!","Robin Gud":"🏹 Robin Gud nishonini tanladi!",
    "Oshpaz":"👨🏼‍🍳 Oshpaz maxsus ovqatini olib ko'chaga chiqdi!","Yollanma qotil":"🥷 Yollanma qotil tungi ovga ketdi!",
    "Konchi":"⛏️ Konchi kon qazishga ketdi!","Minior":"💣 Minior mina qo'yishga ketdi!",
    "Kimyogar":"🧪 Kimyogar iksir tayyorlashga ketdi!","Bo'ri":"🐺 Bo'ri ovga chiqdi!",
    "Vampir":"🧛 Vampir qon izlab ketdi!","Manyak":"🤡 Manyak ovga chiqdi!",
    "Farishta":"😇 Farishta kimnidir himoya qilishga ketdi!","Folbin":"🔮 Folbin bashorat qilishga ketdi!",
}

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
def send_all(text, kb=None):
    if game["chat"]:
        try: bot.send_message(game["chat"], text, reply_markup=kb)
        except: pass

# --- MEGA FORMAT ---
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

# --- ROL YARATISH - MUKAMMAL 7 BOSQICH ---
@bot.callback_query_handler(func=lambda c: c.data=="a_roles")
def a_roles_menu(c):
    if c.from_user.id not in ADMINS: return
    kb=InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("➕  YARATISH", callback_data="role_create"))
    kb.add(InlineKeyboardButton("➖  O'CHIRISH", callback_data="role_delete_list"))
    kb.add(InlineKeyboardButton("📋  RO'YXAT", callback_data="role_list"))
    kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_back"))
    bot.edit_message_text(f"🎭 ROLLAR\n\nJami: {len(ROLES)+len(CUSTOM_ROLES)} ta", c.message.chat.id, c.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data=="role_create")
def role_create_start(c):
    if c.from_user.id not in ADMINS: return
    bot.send_message(c.message.chat.id, "🃏 1/7 - Rol nomini yoz!\nMasalan: Vampir")
    wait[c.from_user.id]="new_role_name"

@bot.callback_query_handler(func=lambda c: c.data.startswith("role_group_"))
def role_create_group(c):
    group=c.data.replace("role_group_","")
    tmp=wait.get(c.from_user.id, {})
    if isinstance(tmp, dict): tmp["group"]=group
    kb=InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🪙 Tanga", callback_data="role_price_tanga"))
    kb.add(InlineKeyboardButton("💎 Olmos", callback_data="role_price_olmoz"))
    kb.add(InlineKeyboardButton("🆓 Tekin", callback_data="role_price_free"))
    bot.edit_message_text(f"Rol: {tmp['name']}\nGuruh: {group}\n\n3/7 - Narxi nimada bo'lsin?", c.message.chat.id, c.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("role_price_"))
def role_create_price_type(c):
    typ=c.data.replace("role_price_",""); tmp=wait.get(c.from_user.id, {}); tmp["price_type"]=typ; wait[c.from_user.id]=tmp
    if typ=="free":
        tmp["price"]=0; tmp["step"]="night_text"
        bot.send_message(c.message.chat.id, "4/7 - Tun matnini yoz!\nMasalan: 🧛 Vampir ovga chiqdi!"); return
    tmp["step"]="price"; bot.send_message(c.message.chat.id, "Narxini yoz! Masalan: 200")

@bot.callback_query_handler(func=lambda c: c.data.startswith("role_ability_"))
def role_create_ability(c):
    ab=c.data.replace("role_ability_",""); tmp=wait.get(c.from_user.id, {}); tmp["ability"]=ab; tmp["step"]="desc"; wait[c.from_user.id]=tmp
    bot.send_message(c.message.chat.id, "6/7 - Rol tavsifini yoz!\nMasalan: Kechasi bitta odamni o'ldiradi")

@bot.callback_query_handler(func=lambda c: c.data.startswith("role_shop_"))
def role_create_shop(c):
    in_shop=c.data.replace("role_shop_","")=="yes"; tmp=wait.get(c.from_user.id, {})
    key=tmp["name"].lower().replace(" ","_")
    CUSTOM_ROLES[key]={"name":tmp["name"],"group":tmp["group"],"price_type":tmp["price_type"],"price":tmp.get("price",0),"night_text":tmp["night_text"],"ability":tmp["ability"],"desc":tmp["desc"],"in_shop":in_shop}
    save(); wait.pop(c.from_user.id, None)
    bot.edit_message_text(f"✅ ROL YARATILDI!\n\n🎭 {tmp['name']}\n👥 Guruh: {tmp['group']}\n💰 Narx: {tmp.get('price',0)} {tmp['price_type']}\n⚡ Qobiliyat: {tmp['ability']}\n🌙 Tun: {tmp['night_text']}\n📝 Tavsif: {tmp['desc']}\n🛒 Do'konda: {'Ha' if in_shop else 'Yo''q'}", c.message.chat.id, c.message.message_id, reply_markup=admin_kb())

@bot.callback_query_handler(func=lambda c: c.data=="role_delete_list")
def role_delete_list(c):
    if c.from_user.id not in ADMINS: return
    kb=InlineKeyboardMarkup()
    for k,(name,t,o) in ROLES.items(): kb.add(InlineKeyboardButton(f"❌ {name}", callback_data=f"role_del_confirm_{k}"))
    for k,v in CUSTOM_ROLES.items(): kb.add(InlineKeyboardButton(f"❌ {v['name']} (custom)", callback_data=f"role_del_confirm_{k}"))
    kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_roles"))
    bot.edit_message_text("➖ Qaysi rolni o'chirmoqchisan? Tanla:", c.message.chat.id, c.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("role_del_confirm_"))
def role_del_confirm(c):
    key=c.data.replace("role_del_confirm_","")
    name=ROLES.get(key,("",0,0))[0] if key in ROLES else CUSTOM_ROLES.get(key,{}).get("name",key)
    kb=InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("✅ HA, O'CHIR", callback_data=f"role_del_yes_{key}"))
    kb.add(InlineKeyboardButton("❌ YO'Q", callback_data="role_delete_list"))
    bot.edit_message_text(f"Rostdan ham\n{name}\nni o'chirmoqchimisan?", c.message.chat.id, c.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("role_del_yes_"))
def role_del_yes(c):
    key=c.data.replace("role_del_yes_","")
    if key in CUSTOM_ROLES: del CUSTOM_ROLES[key]
    elif key in ROLES: del ROLES[key]; save_roles()
    save(); bot.answer_callback_query(c.id, "O'chirildi! ✅")
    bot.edit_message_text(f"✅ {key} o'chirildi!", c.message.chat.id, c.message.message_id, reply_markup=admin_kb())

@bot.callback_query_handler(func=lambda c: c.data=="role_list")
def role_list_show(c):
    txt="📋 HAMMA ROLLAR:\n\n"
    for k,(name,t,o) in ROLES.items(): txt+=f"{name} - {t}🪙 {o}💎\n"
    for k,v in CUSTOM_ROLES.items(): txt+=f"{v['name']} - {v['price']} {v['price_type']} | {v['group']} | {v['ability']}\n"
    kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_roles"))
    bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb)

# --- TOP10 - TO'LIQ 4 TA ---
@bot.callback_query_handler(func=lambda c: c.data=="top")
def top_menu(c):
    kb=InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🏆 Top Yutganlar", callback_data="top_wins"))
    kb.add(InlineKeyboardButton("👥 Top Guruhlar", callback_data="top_groups"))
    kb.add(InlineKeyboardButton("🪙 Top Pul", callback_data="top_coins"))
    kb.add(InlineKeyboardButton("💎 Top Olmos", callback_data="top_diam"))
    kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="back"))
    bot.edit_message_text("🏆 TOP10 - Tanla:", c.message.chat.id, c.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("top_"))
def top_show(c):
    if c.data=="top_wins": top=sorted(users.items(), key=lambda x: x[1].get("win",0), reverse=True)[:10]; txt="🏆 TOP YUTGANLAR:\n\n"; unit="ta yutuq"
    elif c.data=="top_coins": top=sorted(users.items(), key=lambda x: x[1].get("tanga",0), reverse=True)[:10]; txt="🪙 TOP PUL:\n\n"; unit="🪙"
    elif c.data=="top_diam": top=sorted(users.items(), key=lambda x: x[1].get("olmoz",0), reverse=True)[:10]; txt="💎 TOP OLMOS:\n\n"; unit="💎"
    elif c.data=="top_groups": top=sorted(users.items(), key=lambda x: x[1].get("group_wins",0), reverse=True)[:10]; txt="👥 TOP GURUHLAR (Guruh yutug'i):\n\n"; unit="ta"
    else: return
    for i,(k,v) in enumerate(top,1):
        val=v.get("win",0) if c.data=="top_wins" else v.get("tanga",0) if c.data=="top_coins" else v.get("olmoz",0) if c.data=="top_diam" else v.get("group_wins",0)
        txt+=f"{i}. {v['name']} - {val} {unit}\n"
    kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="top"))
    bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb)

# --- PROMO - TO'LIQ: Pul / Olmos / Rol ---
@bot.callback_query_handler(func=lambda c: c.data=="a_promo")
def a_promo_start(c):
    if c.from_user.id not in ADMINS: return
    bot.send_message(c.message.chat.id, "🎁 Yangi promo kodni yoz!\nMasalan: MYTH777")
    wait[c.from_user.id]="promo_code"

@bot.callback_query_handler(func=lambda c: c.data.startswith("promo_type_"))
def promo_type(c):
    typ=c.data.replace("promo_type_",""); tmp=wait.get(c.from_user.id, {})
    if isinstance(tmp, dict): tmp["type"]=typ; wait[c.from_user.id]=tmp
    if typ=="rol":
        kb=InlineKeyboardMarkup()
        for k,(name,t,o) in ROLES.items(): kb.add(InlineKeyboardButton(name, callback_data=f"promo_role_{k}"))
        for k,v in CUSTOM_ROLES.items(): kb.add(InlineKeyboardButton(v["name"], callback_data=f"promo_role_{k}"))
        bot.edit_message_text("Qaysi rol berilsin?", c.message.chat.id, c.message.message_id, reply_markup=kb); return
    bot.send_message(c.message.chat.id, f"Nechta {typ} berilsin? Raqam yoz!\nMasalan: 100")

@bot.callback_query_handler(func=lambda c: c.data.startswith("promo_role_"))
def promo_role(c):
    rk=c.data.replace("promo_role_",""); tmp=wait.get(c.from_user.id, {})
    code=tmp.get("code","").upper(); promos[code]={"type":"rol","value":0,"role":rk}; save(); wait.pop(c.from_user.id,None)
    bot.edit_message_text(f"✅ Promo yaratildi!\nKod: {code}\n🎭 Rol: {rk}", c.message.chat.id, c.message.message_id, reply_markup=admin_kb())

@bot.callback_query_handler(func=lambda c: c.data=="promo_list")
def promo_list_show(c):
    kb=InlineKeyboardMarkup()
    txt="📋 PROMO RO'YXATI:\n\n"
    for code, v in promos.items():
        if isinstance(v, dict): txt+=f"{code} - {v['type']} {v.get('value',0)} {v.get('role','')}\n"
        else: txt+=f"{code} - {v} 🪙\n"
        kb.add(InlineKeyboardButton(f"❌ {code}", callback_data=f"promo_del_{code}"))
    kb.add(InlineKeyboardButton("🔙 ORQAGA", callback_data="a_back"))
    bot.edit_message_text(txt, c.message.chat.id, c.message.message_id, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("promo_del_"))
def promo_del(c):
    code=c.data.replace("promo_del_","")
    if code in promos: del promos[code]; save()
    bot.answer_callback_query(c.id, "O'chirildi! ✅"); bot.edit_message_text(f"✅ {code} o'chirildi!", c.message.chat.id, c.message.message_id, reply_markup=admin_kb())

@bot.message_handler(commands=['promo'])
def promo_cmd(m):
    code=m.text.split()[1].upper() if len(m.text.split())>1 else ""
    if code not in promos: bot.reply_to(m, "Promo-kod noto'g'ri! ❌"); return
    u=get_user(m.from_user.id); v=promos[code]
    if isinstance(v, dict):
        if v["type"]=="tanga": u["tanga"]+=v["value"]; bot.reply_to(m, f"🎉 +{v['value']} 🪙 olding!")
        elif v["type"]=="olmoz": u["olmoz"]+=v["value"]; bot.reply_to(m, f"🎉 +{v['value']} 💎 olding!")
        elif v["type"]=="rol": u["role_buy"]=v["role"]; bot.reply_to(m, f"🎉 🎭 {v['role']} rolini olding!")
    else: u["tanga"]+=v; bot.reply_to(m, f"🎉 +{v} 🪙 olding!")
    save()

# --- SOVG'A - PUL + OLMOS, O'Z BALANSIDAN ---
@bot.callback_query_handler(func=lambda c: c.data=="give_menu")
def give_menu(c):
    bot.send_message(c.message.chat.id, "🎁 Sovg'a yuborish:\n\n🪙 Pul - /send @user 100\n💎 Olmos - /give @user 10\n\nYoki odamni reply qilib:\n/send 100 - replyga\n/give 10 - replyga")
    bot.answer_callback_query(c.id)

@bot.message_handler(commands=['give','send'])
def give_cmd(m):
    is_coin = m.text.startswith("/send")
    sender=get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    args=m.text.split(); nums=[int(a) for a in args[1:] if a.isdigit()]; target_str=None
    for a in args[1:]:
        if a.startswith("@"): target_str=a[1:].lower()
    target_id=None; amount=None
    if target_str:
        for uid,ud in users.items():
            if ud.get("username","").lower()==target_str: target_id=int(uid); break
        if not target_id: bot.reply_to(m, f"❌ @{target_str} topilmadi! U /start bosmagan!"); return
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
        try: bot.send_message(target_id, f"🎉 {sender['name']} senga {amount} 🪙 berdi!")
        except: pass
    else:
        if sender["olmoz"]<amount: bot.reply_to(m, f"❌ Olmosing yetmaydi! Senda: {sender['olmoz']} 💎"); return
        sender["olmoz"]-=amount; target["olmoz"]+=amount; save()
        bot.reply_to(m, f"✅ {sender['name']} → {target['name']}\n💎 {amount} ta ALMAZ berildi!")
        try: bot.send_message(target_id, f"🎉 {sender['name']} senga {amount} 💎 berdi!")
        except: pass

# --- START + REFERAL - IKKI TOMONLAMA ---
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
            # YANGI KELGANGA HAM BONUS
            u["tanga"]+=sett.get("ref_new_tanga",20); u["olmoz"]+=sett.get("ref_new_olmoz",1)
            save()
            try: bot.send_message(int(a[1]), f"🎉 Yangi do'sting keldi: {m.from_user.first_name}!\n+{sett['ref_tanga']} 🪙 +{sett['ref_olmoz']} 💎 olding!")
            except: pass
            bot.send_message(m.chat.id, f"🎉 Referal orqali kelding!\n+{sett.get('ref_new_tanga',20)} 🪙 +{sett.get('ref_new_olmoz',1)} 💎 olding!")
    if m.chat.type in ["group","supergroup"]:
        try:
            bot.send_message(m.from_user.id, f"🔥 MYTH MAFIYA GA XUSH KELIBSIZ!\n\n👤 {u['name']}\n🪙 Tanga: {u['tanga']}\n💎 Almaz: {u['olmoz']}", reply_markup=main_kb())
            bot.reply_to(m, f"@{m.from_user.username or m.from_user.first_name} - Lichkaga qara! 👉")
        except: bot.reply_to(m, "Avval lichkada /start bos! 👉 @"+BOT_USERNAME)
        return
    if not check_sub(m.from_user.id):
        bot.send_message(m.chat.id, "⚠️ O'ynash uchun avval hamma kanalga obuna bo'l!", reply_markup=sub_kb()); return
    bot.send_message(m.chat.id, f"🔥 MYTH MAFIYA GA XUSH KELIBSIZ!\n\n👤 {u['name']}\n🪙 Tanga: {u['tanga']}\n💎 Almaz: {u['olmoz']}\n🏆 Yutgan: {u['win']} ta\n\n💎 /give @user 10 = Almaz berish\n🪙 /send @user 100 = Tanga berish", reply_markup=main_kb())

# --- LOBBI - GURUHDA KNOPKA BILAN ---
@bot.message_handler(func=lambda m: m.text and m.text.lower().strip() in ["game","/game","o'yin","oyin"])
def game_lobby_start(m):
    if m.chat.type in ["group","supergroup"] and not is_group_admin(m.chat.id, m.from_user.id) and m.from_user.id not in ADMINS:
        bot.reply_to(m, "⛔ O'yinni faqat guruh admini boshlay oladi!"); return
    get_user(m.from_user.id, m.from_user.first_name, m.from_user.username or "")
    lobby["players"]={}; lobby["chat_id"]=m.chat.id; game["chat"]=m.chat.id
    msg=bot.send_message(m.chat.id, lobby_text(), reply_markup=lobby_kb()); lobby["msg_id"]=msg.message_id

@bot.callback_query_handler(func=lambda c: c.data=="lobby_join_btn")
def lobby_join_btn(c):
    uname=f"@{c.from_user.username}" if c.from_user.username else c.from_user.first_name
    if c.from_user.id not in lobby["players"]:
        lobby["players"][c.from_user.id]=uname; game["players"][c.from_user.id]={"name":c.from_user.first_name,"role":None,"alive":True}
        try: bot.edit_message_text(lobby_text(), c.message.chat.id, c.message.message_id, reply_markup=lobby_kb())
        except: pass
        bot.answer_callback_query(c.id, "Qo'shilding! ✅")
    else: bot.answer_callback_query(c.id, "Allaqachon qo'shilgansan!")

# --- TUN / KUN - MEGA FORMAT + BOTGA O'TISH ---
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
    else:
        send_all(f"🌅 Xayrli tong🌝\n\n☀️ {game['day_num']}-KUNDUZ BO'LDI!\n\n😇 Kecha hech kim o'lmadi!\n\n{game_status_text()}")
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

# --- WAIT HANDLER - ROL + PROMO + BOSHQALAR ---
@bot.message_handler(func=lambda m: m.from_user.id in wait)
def wait_handler(m):
    w=wait.get(m.from_user.id, "")
    if isinstance(w, str) and w.startswith("lastword_"):
        vid=int(w[9:]); wait.pop(m.from_user.id,None); send_all(f"💀 {game['players'][vid]['name']} ning so'nggi so'zi:\n\"{m.text}\""); start_day(); return
    # ROL YARATISH
    if w=="new_role_name":
        wait[m.from_user.id]={"name":m.text,"step":"group"}
        kb=InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("😇 Tinch", callback_data="role_group_tinch"))
        kb.add(InlineKeyboardButton("🔪 Mafiya", callback_data="role_group_mafiya"))
        kb.add(InlineKeyboardButton("👤 Yakka", callback_data="role_group_yakka"))
        bot.reply_to(m, f"Rol: {m.text}\n2/7 - Qaysi guruh?", reply_markup=kb); return
    if isinstance(w, dict):
        step=w.get("step")
        if step=="price":
            w["price"]=int(m.text); w["step"]="night_text"; bot.reply_to(m, "4/7 - Tun matnini yoz!"); return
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
        # PROMO
        if w.get("promo_step")=="code":
            w["code"]=m.text.upper(); w["promo_step"]="type"
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("🪙 Pul", callback_data="promo_type_tanga"))
            kb.add(InlineKeyboardButton("💎 Olmos", callback_data="promo_type_olmoz"))
            kb.add(InlineKeyboardButton("🎭 Rol", callback_data="promo_type_rol"))
            bot.reply_to(m, f"Kod: {m.text.upper()}\nNima berilsin?", reply_markup=kb); return
        if w.get("promo_step")=="value":
            code=w.get("code","").upper(); typ=w.get("type")
            promos[code]={"type":typ,"value":int(m.text),"role":None}; save(); wait.pop(m.from_user.id,None)
            bot.reply_to(m, f"✅ Promo yaratildi!\nKod: {code} = +{m.text} {typ}"); return
    # PROMO eski string wait
    if w=="promo_code":
        wait[m.from_user.id]={"code":m.text.upper(),"promo_step":"type"}
        kb=InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("🪙 Pul", callback_data="promo_type_tanga"))
        kb.add(InlineKeyboardButton("💎 Olmos", callback_data="promo_type_olmoz"))
        kb.add(InlineKeyboardButton("🎭 Rol", callback_data="promo_type_rol"))
        bot.reply_to(m, f"Kod: {m.text.upper()}\nNima berilsin?", reply_markup=kb); return
    wait.pop(m.from_user.id, None)

print("MYTH MAFIYA BOT ISHLAYAPTI...")
bot.infinity_polling()
