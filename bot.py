import os, sqlite3, random, asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, LabeledPrice
from aiogram.filters import Command

bot = Bot(os.environ["TOKEN"]); dp = Dispatcher()
MAIN_ADMIN = int(os.environ["ADMIN_ID"]); BOT_USERNAME = None
db = sqlite3.connect("bot.db"); cur = db.cursor()
waiting = {}; games = {}; auctions = {}

cur.executescript("""
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT, coin INT DEFAULT 0,
 almaz INT DEFAULT 0, wins INT DEFAULT 0, referals INT DEFAULT 0, banned INT DEFAULT 0);
CREATE TABLE IF NOT EXISTS admins(id INTEGER PRIMARY KEY);
CREATE TABLE IF NOT EXISTS bonus(code TEXT PRIMARY KEY, almaz INT, coin INT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS items(user_id INT, item TEXT, count INT DEFAULT 0, PRIMARY KEY(user_id,item));
CREATE TABLE IF NOT EXISTS groups(id INTEGER PRIMARY KEY, title TEXT);
"""); db.commit()

def setting(k,d=None):
    r = cur.execute("SELECT value FROM settings WHERE key=?",(k,)).fetchone()
    return r[0] if r else d
def set_setting(k,v):
    cur.execute("INSERT OR REPLACE INTO settings VALUES(?,?)",(k,str(v))); db.commit()
def is_admin(u): return u==MAIN_ADMIN or cur.execute("SELECT 1 FROM admins WHERE id=?",(u,)).fetchone()
def uname(u): return u.username or f"id{u.id}"
def add_user(u):
    cur.execute("INSERT OR IGNORE INTO users(id,username) VALUES(?,?)",(u.id,uname(u)))
    cur.execute("UPDATE users SET username=? WHERE id=?",(uname(u),u.id)); db.commit()
def banned(u):
    r = cur.execute("SELECT banned FROM users WHERE id=?",(u,)).fetchone(); return bool(r and r[0])
async def check_sub(uid):
    ch = setting("channel")
    if not ch or uid==MAIN_ADMIN: return True
    try: return (await bot.get_chat_member(ch,uid)).status not in ("left","kicked")
    except: return False
def kb(rows): return InlineKeyboardMarkup(inline_keyboard=rows)
def btn(t,d): return InlineKeyboardButton(text=t,callback_data=d)
def menu():
    return kb([[btn("👤 Profil","profile"),btn("🛒 Do'kon","shop")],
               [btn("🏆 Top","top"),btn("👥 Referal","ref")],
               [btn("🎁 Bonus kod","bonus"),btn("💎 Almaz olish","almaz")]])

ITEMS = {"shield":"🛡 Himoya","doc":"📄 Hujjat","vote":"⚖️ Osishdan himoya",
 "killer":"⛑️ Qotildan himoya","gun":"🔫 Miltiq","drug":"💊 Doridan himoya",
 "verbana":"🧪 Verbana","mask":"🎭 Maska","hero":"🔰 Geroydan himoya"}
ROLE_SHOP = {"don":"🤵🏻 Don","komissar":"🕵🏼 Komissar katani","qotil":"🔪 Qotil","vampir":"🧛🏻 Vampir"}
def has_item(uid,k):
    r = cur.execute("SELECT count FROM items WHERE user_id=? AND item=?",(uid,k)).fetchone()
    return bool(r and r[0]>0)
def use_item(uid,k):
    if has_item(uid,k):
        cur.execute("UPDATE items SET count=count-1 WHERE user_id=? AND item=?",(uid,k)); db.commit(); return True
    return False

@dp.message(Command("start"))
async def start(m: Message):
    is_new = not cur.execute("SELECT 1 FROM users WHERE id=?",(m.from_user.id,)).fetchone()
    add_user(m.from_user)
    if m.chat.type != "private":
        cur.execute("INSERT OR IGNORE INTO groups VALUES(?,?)",(m.chat.id,m.chat.title)); db.commit()
        await start_game(m); return
    if banned(m.from_user.id): return await m.answer("🚫 Banlangansan")
    parts = m.text.split(); arg = parts[1] if len(parts)>1 else ""
    if is_new and arg.isdigit() and int(arg)!=m.from_user.id:
        if cur.execute("SELECT 1 FROM users WHERE id=?",(int(arg),)).fetchone():
            cur.execute("UPDATE users SET almaz=almaz+?,coin=coin+?,referals=referals+1 WHERE id=?",
                (int(setting("ref_almaz",5)),int(setting("ref_coin",100)),int(arg))); db.commit()
    if not await check_sub(m.from_user.id):
        return await m.answer("📢 Avval kanalga obuna bo'l",reply_markup=kb([
            [InlineKeyboardButton(text="📢 Kanalga o'tish",url=f"https://t.me/{setting('channel').lstrip('@')}")],
            [btn("✅ Obuna bo'ldim","check")]]))
    if arg.startswith("join_"):
        try: chat_id = int(arg[5:])
        except: return await m.answer("❌ Havola noto'g'ri")
        g = games.get(chat_id)
        if not g or g["phase"]!="join": return await m.answer("❌ Ro'yxat yopilgan")
        if m.from_user.id in g["players"]: return await m.answer("✅ Sen allaqachon ro'yxatdasan")
        g["players"].append(m.from_user.id); g["names"][m.from_user.id]=uname(m.from_user)
        await m.answer("✅ O'yinga qo'shilding!")
        lst = "\n".join(f"{i}. @{g['names'][u]}" for i,u in enumerate(g["players"],1))
        await bot.send_message(chat_id,f"🎮 Ro'yxat ({len(g['players'])} ta):\n{lst}",
            reply_markup=kb([[InlineKeyboardButton(text="➕ Qo'shilish",
                url=f"https://t.me/{BOT_USERNAME}?start=join_{chat_id}")]])); return
    await m.answer("👋 Salom! Mafiya botga xush kelibsan!",reply_markup=menu())

@dp.callback_query(F.data=="check")
async def check(c: CallbackQuery):
    add_user(c.from_user)
    if await check_sub(c.from_user.id): await c.message.answer("✅ Bo'ldi!",reply_markup=menu())
    else: await c.answer("❌ Hali obuna bo'lmading",show_alert=True)

@dp.callback_query(F.data=="profile")
async def profile(c: CallbackQuery):
    add_user(c.from_user)
    u = cur.execute("SELECT coin,almaz,wins,referals FROM users WHERE id=?",(c.from_user.id,)).fetchone()
    its = cur.execute("SELECT item,count FROM items WHERE user_id=? AND count>0",(c.from_user.id,)).fetchall()
    text = f"👤 Profil: @{uname(c.from_user)}\n🪙 Coin: {u[0]}\n💎 Almaz: {u[1]}\n🏆 Yutuq: {u[2]}\n👥 Referal: {u[3]}"
    if its: text += "\n🎒 Buyumlar: "+", ".join(f"{ITEMS[i]} x{n}" for i,n in its)
    if setting("profile_text"): text += "\n"+setting("profile_text")
    await c.message.answer(text)

@dp.callback_query(F.data=="top")
async def top(c: CallbackQuery):
    await c.message.answer("🏆 Top 10",reply_markup=kb([
        [btn("🪙 Coin","top_coin"),btn("💎 Almaz","top_almaz")],
        [btn("🏆 Yutuq","top_wins"),btn("👥 Referal","top_referals")]]))

@dp.callback_query(F.data.startswith("top_"))
async def top_list(c: CallbackQuery):
    add_user(c.from_user); f=c.data[4:]
    if f not in ("coin","almaz","wins","referals"): return
    rows = cur.execute(f"SELECT username,{f} FROM users ORDER BY {f} DESC LIMIT 10").fetchall()
    my = cur.execute(f"SELECT COUNT(*) FROM users WHERE {f}>(SELECT {f} FROM users WHERE id=?)",
                     (c.from_user.id,)).fetchone()[0]+1
    await c.message.answer("🏆 Top 10\n"+"\n".join(f"{i}. @{r[0]} — {r[1]}" for i,r in enumerate(rows,1))
                           +f"\n\nSening o'rning: {my}")

@dp.callback_query(F.data=="ref")
async def ref(c: CallbackQuery):
    await c.message.answer(f"👥 Referal havolang:\nhttps://t.me/{BOT_USERNAME}?start={c.from_user.id}\n"
        f"1 do'st = 💎 {setting('ref_almaz',5)} almaz + 🪙 {setting('ref_coin',100)} coin")

@dp.callback_query(F.data=="bonus")
async def bonus_btn(c: CallbackQuery):
    waiting[c.from_user.id]="bonus"; await c.message.answer("🎁 Bonus kodni yoz:")

@dp.callback_query(F.data=="shop")
async def shop(c: CallbackQuery):
    rows = [[btn(f"{v} — 💎 {int(setting('price_'+k,50))}",f"buy_{k}")] for k,v in ITEMS.items()]
    rows += [[btn(f"🎭 {v} roli — 💎 {int(setting('roleprice_'+k,100))}",f"buyrole_{k}")] for k,v in ROLE_SHOP.items()]
    await c.message.answer("🛒 Do'kon",reply_markup=kb(rows))

@dp.callback_query(F.data.startswith("buy_"))
async def buy(c: CallbackQuery):
    add_user(c.from_user); k=c.data[4:]
    if k not in ITEMS: return
    price = int(setting("price_"+k,50))
    if cur.execute("SELECT almaz FROM users WHERE id=?",(c.from_user.id,)).fetchone()[0]<price:
        return await c.answer("❌ Almaz yetarli emas",show_alert=True)
    cur.execute("UPDATE users SET almaz=almaz-? WHERE id=?",(price,c.from_user.id))
    cur.execute("INSERT INTO items VALUES(?,?,1) ON CONFLICT(user_id,item) DO UPDATE SET count=count+1",
                (c.from_user.id,k)); db.commit()
    await c.answer(f"✅ {ITEMS[k]} olindi",show_alert=True)

@dp.callback_query(F.data.startswith("buyrole_"))
async def buyrole(c: CallbackQuery):
    add_user(c.from_user); k=c.data[8:]
    if k not in ROLE_SHOP: return
    price = int(setting("roleprice_"+k,100))
    if cur.execute("SELECT almaz FROM users WHERE id=?",(c.from_user.id,)).fetchone()[0]<price:
        return await c.answer("❌ Almaz yetarli emas",show_alert=True)
    cur.execute("UPDATE users SET almaz=almaz-? WHERE id=?",(price,c.from_user.id)); db.commit()
    set_setting(f"pending_role_{c.from_user.id}",ROLE_SHOP[k])
    await c.answer(f"✅ Keyingi o'yinda roling: {ROLE_SHOP[k]}",show_alert=True)

PACKS=[(10,10),(50,45),(100,80)]
@dp.callback_query(F.data=="almaz")
async def almaz_menu(c: CallbackQuery):
    rows=[[btn(f"💎 {a} — ⭐ {s}",f"stars_{a}_{s}")] for a,s in PACKS]
    rows.append([btn("🪙 Kripto bilan","crypto")])
    await c.message.answer("💎 Almaz olish",reply_markup=kb(rows))

@dp.callback_query(F.data.startswith("stars_"))
async def stars_pay(c: CallbackQuery):
    _,a,s=c.data.split("_")
    await bot.send_invoice(c.from_user.id,f"💎 {a} almaz","Almaz paketi",
        f"almaz_{a}","","XTR",[LabeledPrice(label="Almaz",amount=int(s))])

@dp.pre_checkout_query()
async def pre_checkout(q): await bot.answer_pre_checkout_query(q.id,ok=True)

@dp.message(F.successful_payment)
async def paid(m: Message):
    add_user(m.from_user); a=int(m.successful_payment.invoice_payload.split("_")[1])
    cur.execute("UPDATE users SET almaz=almaz+? WHERE id=?",(a,m.from_user.id)); db.commit()
    await m.answer(f"✅ 💎 {a} almaz qo'shildi")

@dp.callback_query(F.data=="crypto")
async def crypto(c: CallbackQuery):
    w=setting("wallet")
    await c.message.answer(f"🪙 Kripto hamyon:\n{w}\nTo'lab chekni adminga yubor: @{setting('support','')}"
                           if w else "🪙 Kripto hali qo'yilmagan")

async def transfer(m,field,emoji):
    add_user(m.from_user); parts=m.text.split()
    try:
        amount=int(parts[-1]); assert amount>0
        if m.reply_to_message:
            add_user(m.reply_to_message.from_user); target=m.reply_to_message.from_user.id
        else:
            r=cur.execute("SELECT id FROM users WHERE username=?",(parts[1].lstrip("@"),)).fetchone()
            if not r: return await m.answer("❌ User topilmadi")
            target=r[0]
        assert target!=m.from_user.id
    except: return await m.answer(f"Yoz: /{field} @user 10")
    if cur.execute(f"SELECT {field} FROM users WHERE id=?",(m.from_user.id,)).fetchone()[0]<amount:
        return await m.answer("❌ Yetarli emas")
    cur.execute(f"UPDATE users SET {field}={field}-? WHERE id=?",(amount,m.from_user.id))
    cur.execute(f"UPDATE users SET {field}={field}+? WHERE id=?",(amount,target)); db.commit()
    await m.answer(f"✅ {emoji} {amount} yuborildi")

@dp.message(Command("give"))
async def give(m: Message): await transfer(m,"almaz","💎")
@dp.message(Command("coin"))
async def coin_cmd(m: Message): await transfer(m,"coin","🪙")

@dp.message(Command("admin"))
async def admin(m: Message):
    if not is_admin(m.from_user.id): return
    rows=[[btn("📢 Kanal","a_channel"),btn("🎁 Bonus kod","a_bonus")],
          [btn("👤 Userlar","a_users"),btn("📊 Statistika","a_stats")],
          [btn("📣 Hammaga xabar","a_broadcast"),btn("⚙️ Sonlar","a_numbers")],
          [btn("🛒 Do'kon narxi","a_shop"),btn("🎭 Rollar","a_roles")],
          [btn("🪙 Kripto hamyon","a_wallet"),btn("✉️ Adminga yozish","a_support")],
          [btn("👤 Profil matni","a_profile")]]
    if m.from_user.id==MAIN_ADMIN: rows.append([btn("➕ Admin qo'shish","a_addadmin")])
    await m.answer("👑 Admin panel",reply_markup=kb(rows))

@dp.callback_query(F.data.startswith("a_"))
async def admin_btn(c: CallbackQuery):
    if not is_admin(c.from_user.id): return
    if c.data=="a_stats":
        u=cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        co=cur.execute("SELECT COALESCE(SUM(coin),0),COALESCE(SUM(almaz),0) FROM users").fetchone()
        text=f"📊 Userlar: {u}\n🪙 Coin: {co[0]}\n💎 Almaz: {co[1]}\n\n👥 Guruhlar:"
        for gid,title in cur.execute("SELECT id,title FROM groups").fetchall():
            g=games.get(gid); n=len(g["players"]) if g else 0
            text+=f"\n• {title}: 🎮 {n} kishi o'yinda"
        return await c.message.answer(text)
    waiting[c.from_user.id]=c.data
    texts={"a_channel":"📢 Kanal userini yoz: @kanal (o'chirish: -). Bot kanalda admin bo'lishi shart!",
           "a_bonus":"🎁 Yoz: KOD 10 100 (almaz coin)",
           "a_users":"👤 Yoz: @user / @user ban / @user unban / @user +10 almaz / @user +100 coin",
           "a_broadcast":"📣 Hammaga yuboriladigan xabarni yoz:",
           "a_numbers":"⚙️ Yoz: tun ovoz refalmaz refcoin  Masalan: 45 30 5 100",
           "a_shop":"🛒 Yoz: shield 50  (shield doc vote killer gun drug verbana mask hero, rol: don 100)",
           "a_roles":"🎭 O'chirish/yoqish uchun rol nomini yoz: Koldun",
           "a_wallet":"🪙 Kripto hamyon manzilini yoz:",
           "a_support":"✉️ Adminga yozish userini yoz: @user",
           "a_profile":"👤 Profil pastidagi matnni yoz (o'chirish: -):",
           "a_addadmin":"➕ Admin qiladigan userni yoz: @user"}
    await c.message.answer(texts.get(c.data,"Yoz:"))

MAFIA=("🤵🏻 Don","🤵🏼 Mafia","👨🏼‍💼 Advokat")
SPECIAL=["🕵🏼 Komissar katani","👨🏼‍⚕️ Doktor","💊 Anistizolog","🧙‍♂️ Daydi",
         "🎅🏻 Alikhanov","💣 Afsungar","⚡️ Koldun","🔪 Qotil",
         "🤦🏼 Suidsid","🧛🏻 Vampir","🦎 Buqalamun"]
def make_roles(n):
    disabled=(setting("disabled_roles","") or "").split(",")
    mafia_n=max(1,n//4)
    roles=["🤵🏻 Don"]+["🤵🏼 Mafia"]*(mafia_n-1)
    if n>=10: roles.append("👨🏼‍💼 Advokat")
    tinch=max(2,n//4)
    for r in SPECIAL:
        if any(d and d in r for d in disabled): continue
        if len(roles)<n-tinch: roles.append(r)
    while len(roles)<n: roles.append("👨🏼 Tinch aholi")
    random.shuffle(roles); return roles

@dp.message(Command("game"))
async def game(m: Message):
    if m.chat.type=="private": return
    add_user(m.from_user)
    cur.execute("INSERT OR IGNORE INTO groups VALUES(?,?)",(m.chat.id,m.chat.title)); db.commit()
    if banned(m.from_user.id) or not await check_sub(m.from_user.id):
        return await m.answer("📢 Avval kanalga obuna bo'l")
    games[m.chat.id]={"players":[m.from_user.id],"names":{m.from_user.id:uname(m.from_user)},
        "roles":{},"alive":set(),"phase":"join","actions":{},"cursed":set(),
        "protected":set(),"cmode":{},"night_no":0,"masked":set()}
    await m.answer(f"🎮 Ro'yxat boshlandi!\n1. @{uname(m.from_user)}",
        reply_markup=kb([[InlineKeyboardButton(text="➕ Qo'shilish",
            url=f"https://t.me/{BOT_USERNAME}?start=join_{m.chat.id}")]]))

@dp.message(Command("auction"))
async def auction(m: Message):
    g=games.get(m.chat.id)
    if not g or g["phase"]!="join": return await m.answer("🎭 Auksion faqat ro'yxat paytida")
    auctions[m.chat.id]={"bid":0,"winner":None}
    await m.answer("🎭 Auksion: 🤵🏻 Don roli! 30 sekund, 🪙 coin bilan",
        reply_markup=kb([[btn("🪙 +10 taklif",f"bid_{m.chat.id}")]]))
    await asyncio.sleep(30)
    a=auctions.pop(m.chat.id,None)
    if a and a["winner"]:
        cur.execute("UPDATE users SET coin=coin-? WHERE id=?",(a["bid"],a["winner"])); db.commit()
        set_setting(f"pending_role_{a['winner']}","🤵🏻 Don")
        await m.answer(f"🎭 Auksion tugadi! Don roli 🪙 {a['bid']} ga ketdi")
    else: await m.answer("🎭 Auksionda hech kim olmadi")

@dp.callback_query(F.data.startswith("bid_"))
async def bid(c: CallbackQuery):
    add_user(c.from_user); chat_id=int(c.data[4:]); a=auctions.get(chat_id)
    g=games.get(chat_id)
    if not a or not g or c.from_user.id not in g["players"]:
        return await c.answer("❌ Avval o'yinga qo'shil",show_alert=True)
    bal=cur.execute("SELECT coin FROM users WHERE id=?",(c.from_user.id,)).fetchone()[0]
    if bal<a["bid"]+10: return await c.answer("❌ Coin yetarli emas",show_alert=True)
    a["bid"]+=10; a["winner"]=c.from_user.id
    await c.answer(f"🪙 Taklifing: {a['bid']}",show_alert=True)
    await bot.send_message(chat_id,f"🎭 Yangi taklif: 🪙 {a['bid']} (@{uname(c.from_user)})")

@dp.message(Command("stop"))
async def stop(m: Message):
    games.pop(m.chat.id,None); auctions.pop(m.chat.id,None)
    await m.answer("🛑 O'yin to'xtatildi")

async def start_game(m):
    g=games.get(m.chat.id)
    if not g or g["phase"]!="join": return await m.answer("Avval /game yoz")
    if len(g["players"])<4: return await m.answer(f"❌ Kamida 4 ta kerak, hozir {len(g['players'])} ta")
    g["roles"]=dict(zip(g["players"],make_roles(len(g["players"]))))
    # sotib olingan / auksion roli
    for uid in g["players"]:
        want=setting(f"pending_role_{uid}")
        if want and g["roles"][uid]!=want:
            for other,role in g["roles"].items():
                if role==want:
                    g["roles"][other],g["roles"][uid]=g["roles"][uid],want; break
            else: g["roles"][uid]=want
            cur.execute("DELETE FROM settings WHERE key=?",(f"pending_role_{uid}",)); db.commit()
    g["alive"]=set(g["players"])
    for uid,role in g["roles"].items():
        try: await bot.send_message(uid,f"🎭 Sening roling: {role}")
        except: pass
    await m.answer("🎮 O'yin boshlandi!",reply_markup=kb(
        [[InlineKeyboardButton(text="🤖 Botga o'tish",url=f"https://t.me/{BOT_USERNAME}")]]))
    asyncio.create_task(night(m.chat.id))

async def night(chat_id):
    g=games.get(chat_id)
    if not g: return
    g["phase"]="night"; g["actions"]={}; g["protected"]=set(); g["cmode"]={}
    g["night_no"]+=1
    secs=int(setting("night_secs",45))
    await bot.send_message(chat_id,f"🌙 Tun tushdi... {secs} sekund")
    for uid in list(g["alive"]):
        role=g["roles"][uid]
        if role in ("👨🏼 Tinch aholi","🎅🏻 Alikhanov","🤦🏼 Suidsid","💣 Afsungar"): continue
        if role=="🦎 Buqalamun" and g["night_no"]>1: continue
        if role=="🕵🏼 Komissar katani":
            rows=[[btn("🔍 Tekshirish",f"cmode_{chat_id}_check"),btn("🔫 O'ldirish",f"cmode_{chat_id}_kill")]]
            try: await bot.send_message(uid,"🕵🏼 Nima qilasan?",reply_markup=kb(rows))
            except: pass
            continue
        rows=[[btn(f"@{g['names'][t]}",f"act_{chat_id}_{t}")] for t in g["alive"] if t!=uid]
        try: await bot.send_message(uid,f"{role}, kimni tanlaysan?",reply_markup=kb(rows))
        except: pass
    await asyncio.sleep(secs)
    if games.get(chat_id) is g: await morning(chat_id)

@dp.callback_query(F.data.startswith("cmode_"))
async def cmode(c: CallbackQuery):
    _,chat_id,mode=c.data.split("_"); chat_id=int(chat_id); g=games.get(chat_id)
    if not g or g["phase"]!="night": return
    g["cmode"][c.from_user.id]=mode
    rows=[[btn(f"@{g['names'][t]}",f"act_{chat_id}_{t}")] for t in g["alive"] if t!=c.from_user.id]
    await c.message.answer("Kimni?",reply_markup=kb(rows))

@dp.callback_query(F.data.startswith("act_"))
async def act(c: CallbackQuery):
    _,chat_id,target=c.data.split("_"); chat_id,target=int(chat_id),int(target)
    g=games.get(chat_id)
    if not g or g["phase"]!="night" or c.from_user.id not in g["alive"]: return
    g["actions"][c.from_user.id]=target
    role=g["roles"][c.from_user.id]
    if role=="👨🏼‍💼 Advokat": g["protected"].add(target)
    if role=="🕵🏼 Komissar katani" and g["cmode"].get(c.from_user.id)!="kill":
        trole=g["roles"][target]
        shown="👨🏼 Tinch aholi" if trole=="👨🏼‍💼 Advokat" or target in g["protected"] or has_item(target,"doc") else trole
        await c.message.answer(f"🕵🏼 @{g['names'][target]} — {shown}")
    texts={**{r:"🤵🏼 Mafiya o'ljasini tanladi!" for r in MAFIA[:2]},
           "🕵🏼 Komissar katani":"🕵🏼 Komissar tekshirishga ketdi!",
           "👨🏼‍⚕️ Doktor":"👨🏼‍⚕️ Doktor davolashga ketdi!",
           "💊 Anistizolog":"💊 Anistizolog uxlatishga ketdi!"}
    if role in texts: await bot.send_message(chat_id,texts[role])
    await c.answer("✅ Tanlandi")

def masked(g,u):
    if u in g["masked"]: return True
    if use_item(u,"mask"): g["masked"].add(u); return True
    return False

async def morning(chat_id):
    g=games.get(chat_id)
    if not g: return
    a=g["actions"]
    slept={t for u,t in a.items() if g["roles"][u]=="💊 Anistizolog" and not has_item(t,"drug")}
    g["cursed"]={t for u,t in a.items() if g["roles"][u]=="⚡️ Koldun" and u not in slept}
    g["protected"]={t for u,t in a.items() if g["roles"][u]=="👨🏼‍💼 Advokat" and u not in slept}
    killed={}; mafia_target=None
    for want in ("🤵🏻 Don","🤵🏼 Mafia"):
        for u,t in a.items():
            if g["roles"][u]==want and u not in slept: mafia_target=(t,u)
        if mafia_target: break
    if mafia_target: killed[mafia_target[0]]=mafia_target[1]
    for u,t in a.items():
        if u in slept: continue
        r=g["roles"][u]
        if r in ("🔪 Qotil","🧛🏻 Vampir"): killed[t]=u
        if r=="🕵🏼 Komissar katani" and g["cmode"].get(u)=="kill" and not has_item(t,"hero"): killed[t]=u
        if r=="🦎 Buqalamun" and g["night_no"]==1: g["roles"][u]=g["roles"][t]
        if r=="🧙‍♂️ Daydi":
            visitors=[f"@{g['names'][x]}" for x,y in a.items() if y==t and x!=u]
            try: await bot.send_message(u,f"🧙‍♂️ @{g['names'][t]} ga kelganlar: {', '.join(visitors) or 'hech kim'}")
            except: pass
    for u,t in a.items():
        if g["roles"][u]=="👨🏼‍⚕️ Doktor" and u not in slept: killed.pop(t,None)
    dead=set()
    for t,u in killed.items():
        if use_item(t,"shield"): continue
        if g["roles"][u]=="🔪 Qotil" and use_item(t,"killer"): continue
        if g["roles"][u]=="🧛🏻 Vampir" and use_item(t,"verbana"): continue
        if g["roles"][t]=="💣 Afsungar" or use_item(t,"gun"): dead.add(u)
        dead.add(t)
    g["alive"]-=dead
    for uid in list(g["alive"]):
        if g["roles"][uid]=="🎅🏻 Alikhanov":
            n=random.randint(1,10)
            cur.execute("UPDATE users SET coin=coin+? WHERE id=?",(n,uid)); db.commit()
            try: await bot.send_message(uid,f"🎅🏻 +🪙 {n} coin")
            except: pass
    if not any(g["roles"][u]=="🤵🏻 Don" for u in g["alive"]):
        for u in g["alive"]:
            if g["roles"][u]=="🤵🏼 Mafia":
                g["roles"][u]="🤵🏻 Don"
                try: await bot.send_message(u,"🤵🏻 Sen yangi Donsan!")
                except: pass
                break
    text="☀️ Tong otdi!\n"
    text+=("💀 O'ldirilganlar: "+", ".join(
        f"@{g['names'][u]}" if masked(g,u) else f"@{g['names'][u]} ({g['roles'][u]})" for u in dead)+"\n") if dead else "Hech kim o'lmadi\n"
    text+="🟢 Tiriklar: "+", ".join(f"@{g['names'][u]}" for u in g["alive"])
    await bot.send_message(chat_id,text)
    if not await check_win(chat_id): await vote(chat_id)

async def vote(chat_id):
    g=games[chat_id]; g["phase"]="vote"; g["actions"]={}
    secs=int(setting("vote_secs",30))
    await bot.send_message(chat_id,f"🗳 Ovoz berish! {secs} sekund, botda ovoz ber")
    for uid in list(g["alive"]):
        if uid in g["cursed"]:
            try: await bot.send_message(uid,"⚡️ Koldun seni la'natladi, ovoz berolmaysan")
            except: pass
            continue
        rows=[[btn(f"@{g['names'][t]}",f"vote_{chat_id}_{t}")] for t in g["alive"] if t!=uid]
        try: await bot.send_message(uid,"🗳 Kimni osamiz?",reply_markup=kb(rows))
        except: pass
    await asyncio.sleep(secs)
    if games.get(chat_id) is not g: return
    votes={}
    for t in g["actions"].values(): votes[t]=votes.get(t,0)+1
    if votes:
        top_n=max(votes.values()); tops=[u for u,n in votes.items() if n==top_n]
        if len(tops)==1:
            h=tops[0]
            if h in g["protected"] or use_item(h,"vote"):
                await bot.send_message(chat_id,f"⚖️ @{g['names'][h]} himoya bilan qutuldi")
            else:
                g["alive"].discard(h)
                role_txt="" if masked(g,h) else f" ({g['roles'][h]})"
                await bot.send_message(chat_id,f"⚖️ Osildi: @{g['names'][h]}{role_txt}")
                if g["roles"][h]=="🤦🏼 Suidsid":
                    cur.execute("UPDATE users SET coin=coin+200,wins=wins+1 WHERE id=?",(h,)); db.commit()
                    await bot.send_message(chat_id,"🤦🏼 Suidsid yutdi! +🪙 200")
        else: await bot.send_message(chat_id,"🗳 Ovoz teng, hech kim osilmadi")
    if not await check_win(chat_id): await night(chat_id)

@dp.callback_query(F.data.startswith("vote_"))
async def vote_btn(c: CallbackQuery):
    _,chat_id,target=c.data.split("_"); g=games.get(int(chat_id))
    if not g or g["phase"]!="vote" or c.from_user.id not in g["alive"] or c.from_user.id in g["cursed"]: return
    g["actions"][c.from_user.id]=int(target)
    await c.answer("🗳 Ovozing qabul qilindi")

async def check_win(chat_id):
    g=games.get(chat_id)
    if not g: return True
    mafia=[u for u in g["alive"] if g["roles"][u] in MAFIA]
    others=[u for u in g["alive"] if u not in mafia]
    if mafia and len(mafia)>=len(others): winners,text=mafia,"🤵🏼 Mafiyalar yutdi!"
    elif not mafia: winners,text=others,"👨🏼 Tinchlar yutdi!"
    else: return False
    for uid in winners:
        bonus=2 if await check_sub(uid) else 1
        cur.execute("UPDATE users SET coin=coin+?,wins=wins+1 WHERE id=?",(100*bonus,uid))
    db.commit()
    await bot.send_message(chat_id,f"🏆 {text}\nYutganlarga 🪙 100 coin (obuna bo'lsa 2x)")
    games.pop(chat_id,None); return True

@dp.message(F.text)
async def waiting_msg(m: Message):
    act_name=waiting.pop(m.from_user.id,None)
    if not act_name: return
    add_user(m.from_user)
    if act_name=="bonus":
        r=cur.execute("SELECT almaz,coin FROM bonus WHERE code=?",(m.text.strip(),)).fetchone()
        if not r: return await m.answer("❌ Kod noto'g'ri")
        cur.execute("UPDATE users SET almaz=almaz+?,coin=coin+? WHERE id=?",(r[0],r[1],m.from_user.id))
        cur.execute("DELETE FROM bonus WHERE code=?",(m.text.strip(),)); db.commit()
        return await m.answer(f"🎁 Olding: 💎 {r[0]} 🪙 {r[1]}")
    if not is_admin(m.from_user.id): return
    try:
        if act_name=="a_channel":
            if m.text.strip()=="-":
                cur.execute("DELETE FROM settings WHERE key='channel'"); db.commit()
                await m.answer("✅ Kanal o'chirildi")
            else:
                try:
                    me=await bot.get_me()
                    member=await bot.get_chat_member(m.text.strip(),me.id)
                    assert member.status in ("administrator","creator")
                except:
                    return await m.answer("❌ Bot bu kanalda admin emas, avval admin qil")
                set_setting("channel",m.text.strip())
                await m.answer(f"✅ Kanal qo'yildi: {m.text.strip()}")
        elif act_name=="a_bonus":
            code,a,co=m.text.split()
            cur.execute("INSERT OR REPLACE INTO bonus VALUES(?,?,?)",(code,int(a),int(co))); db.commit()
            await m.answer(f"✅ Bonus kod: {code}")
        elif act_name=="a_addadmin" and m.from_user.id==MAIN_ADMIN:
            r=cur.execute("SELECT id FROM users WHERE username=?",(m.text.strip().lstrip("@"),)).fetchone()
            if not r: return await m.answer("❌ User avval /start bossin")
            cur.execute("INSERT OR IGNORE INTO admins VALUES(?)",(r[0],)); db.commit()
            await m.answer("✅ Admin bo'ldi")
        elif act_name=="a_broadcast":
            n=0
            for (uid,) in cur.execute("SELECT id FROM users").fetchall():
                try: await bot.send_message(uid,m.text); n+=1
                except: pass
            await m.answer(f"📣 {n} kishiga yuborildi")
        elif act_name=="a_numbers":
            night_s,vote_s,ra,rc=m.text.split()
            set_setting("night_secs",int(night_s)); set_setting("vote_secs",int(vote_s))
            set_setting("ref_almaz",int(ra)); set_setting("ref_coin",int(rc))
            await m.answer("✅ Sonlar saqlandi")
        elif act_name=="a_shop":
            name,price=m.text.split()
            if name in ITEMS: set_setting("price_"+name,int(price))
            elif name in ROLE_SHOP: set_setting("roleprice_"+name,int(price))
            else: return await m.answer("❌ Bunday mahsulot yo'q")
            await m.answer("✅ Narx saqlandi")
        elif act_name=="a_roles":
            name=m.text.strip()
            disabled=[d for d in (setting("disabled_roles","") or "").split(",") if d]
            if name in disabled: disabled.remove(name); msg=f"✅ {name} yoqildi"
            else: disabled.append(name); msg=f"🚫 {name} o'chirildi"
            set_setting("disabled_roles",",".join(disabled)); await m.answer(msg)
        elif act_name=="a_profile":
            if m.text.strip()=="-": cur.execute("DELETE FROM settings WHERE key='profile_text'"); db.commit()
            else: set_setting("profile_text",m.text.strip())
            await m.answer("✅ Profil matni saqlandi")
        elif act_name=="a_wallet":
            set_setting("wallet",m.text.strip()); await m.answer("✅ Hamyon saqlandi")
        elif act_name=="a_support":
            set_setting("support",m.text.strip().lstrip("@")); await m.answer("✅ Saqlandi")
        elif act_name=="a_users":
            p=m.text.split()
            r=cur.execute("SELECT id,coin,almaz,wins FROM users WHERE username=?",(p[0].lstrip("@"),)).fetchone()
            if not r: return await m.answer("❌ Topilmadi")
            if len(p)==1: await m.answer(f"👤 {p[0]}\n🪙 {r[1]} 💎 {r[2]} 🏆 {r[3]}")
            elif p[1]=="ban": cur.execute("UPDATE users SET banned=1 WHERE id=?",(r[0],)); db.commit(); await m.answer("🚫 Banlandi")
            elif p[1]=="unban": cur.execute("UPDATE users SET banned=0 WHERE id=?",(r[0],)); db.commit(); await m.answer("✅ Bandan olindi")
            elif len(p)==3 and p[2] in ("almaz","coin"):
                cur.execute(f"UPDATE users SET {p[2]}={p[2]}+? WHERE id=?",(int(p[1]),r[0])); db.commit()
                await m.answer("✅ O'zgartirildi")
            else: await m.answer("❌ Format: @user +10 almaz")
    except Exception:
        await m.answer("❌ Format noto'g'ri, qaytadan urinib ko'r")

async def main():
    global BOT_USERNAME
    BOT_USERNAME=(await bot.get_me()).username
    await dp.start_polling(bot)

if __name__=="__main__":
    asyncio.run(main())
