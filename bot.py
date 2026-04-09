#!/usr/bin/env python3
# RAM PAPA - Garena Account Tool (Command Based)
# With Multiple Admins Support

import telebot
import requests
import json
import hashlib
import secrets
from datetime import datetime, timedelta
import time

# ========== CONFIGURATION ==========
BOT_TOKEN = "8643582994:AAEp41LzYic4JxpwIp-G3IgYCKp4k3MbBzQ"
OWNER_ID = 7108672650  # Main owner (tu)

# ========== MULTIPLE ADMINS ==========
# Yahan apne dost ka Telegram ID add kar - jitne chahe utne add kar sakta hai
ADMIN_IDS = [
    7108672650,  # Tera ID (khud)
    6610412196,  # Apne dost ka ID yahan add kar
    # 987654321,  # Ek aur dost ka ID (comment mein rakh de)
]

# ========== KEY DATABASE ==========
keys_db = {}
active_sessions = {}
user_keys = {}

# Garena Headers
HEADERS = {
    "User-Agent": "GarenaMSDK/4.0.19P9(Redmi Note 5 ;Android 9;en;US;)",
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept": "application/json"
}

# Stats
bot_stats = {
    "total_keys": 0,
    "active_users": 0,
    "total_checks": 0,
    "total_cancels": 0,
    "total_revokes": 0,
    "start_time": time.time()
}

# ========== HELPER FUNCTIONS ==========

def is_admin(user_id):
    """Check if user is admin (owner or in admin list)"""
    return user_id == OWNER_ID or user_id in ADMIN_IDS

def save_data():
    try:
        with open("keys_db.json", "w") as f:
            json.dump(keys_db, f, indent=2)
        with open("user_keys.json", "w") as f:
            json.dump(user_keys, f, indent=2)
    except:
        pass

def load_data():
    global keys_db, user_keys
    try:
        with open("keys_db.json", "r") as f:
            keys_db = json.load(f)
    except:
        keys_db = {}
    try:
        with open("user_keys.json", "r") as f:
            user_keys = json.load(f)
    except:
        user_keys = {}

def generate_key():
    return secrets.token_hex(8).upper()

def check_auth(user_id):
    if is_admin(user_id):
        return True
    if user_id in user_keys:
        expiry = datetime.fromisoformat(user_keys[user_id]["expiry"])
        if expiry > datetime.now():
            return True
        else:
            del user_keys[user_id]
            save_data()
            return False
    return False

def get_device_id(message):
    device_str = f"{message.from_user.id}_{message.chat.id}"
    return hashlib.md5(device_str.encode()).hexdigest()[:16]

# ========== GARENA FUNCTIONS ==========

def check_account(access_token):
    """Check Recovery Email - Detailed Output"""
    url = "https://100067.connect.garena.com/game/account_security/bind:get_bind_info"
    payload = {'app_id': "100067", 'access_token': access_token}
    headers = {
        "User-Agent": "GarenaMSDK/4.0.19P9(Redmi Note 5 ;Android 9;en;US;)",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip"
    }
    
    try:
        rsp = requests.get(url, params=payload, headers=headers, timeout=15)
        
        if rsp.status_code == 200:
            data = rsp.json()
            
            email = data.get("email", "")
            email_to_be = data.get("email_to_be", "")
            mobile = data.get("mobile", "")
            mobile_to_be = data.get("mobile_to_be", "")
            countdown = data.get("request_exec_countdown", 0)
            result = data.get("result", -1)
            
            output = "\n--------------------------------------------------\n"
            output += "   ACCOUNT RECOVERY STATUS\n"
            output += "--------------------------------------------------\n"
            
            if result == 0:
                output += "- sTaTus = success\n"
                output += "- sTaTus_codE = 200\n"
            else:
                output += "- sTaTus = failed\n"
                output += f"- sTaTus_codE = {result}\n"
            
            if email and not email_to_be:
                output += f"- summary = Email confirmed: {email}\n"
            elif email_to_be:
                output += f"- summary = Pending confirmation: {email_to_be}\n"
            else:
                output += "- summary = No email bound\n"
            
            if countdown > 0:
                d, h = divmod(countdown, 86400)
                h, m = divmod(h, 3600)
                m, s = divmod(m, 60)
                countdown_str = f"{d}d {h}h {m}m {s}s"
                output += f"- countDown_human = {countdown_str}\n"
            else:
                output += f"- countDown_human = 0d 0h 0m 0s\n"
            
            output += f"- countDown_sEconds = {countdown}\n"
            output += f"- currentEmail = {email}\n"
            output += f"- pendingEmail = {email_to_be}\n"
            output += f"- mobile = {mobile}\n"
            output += f"- mobileTo_be = {mobile_to_be}\n"
            output += f"- reqUsET_ExEc_countDown = {countdown}\n"
            output += f"- result = {result}\n"
            
            if email and not email_to_be:
                output += "\n- ConFirmEd = YES Good !\n"
            elif email_to_be:
                output += "\n- ConFirmEd = Pending confirmation\n"
            else:
                output += "\n- ConFirmEd = No email bound\n"
            
            output += "\n--------------------------------------------------\n"
            output += "- DevELopEr = RAM PAPA\n"
            output += "- Channel = YOUTUBE @H4XRAMBHAI\n"
            output += "--------------------------------------------------"
            
            return output
        else:
            return f"\n- Error: HTTP {rsp.status_code}\n- Response: {rsp.text[:200]}"
            
    except Exception as e:
        return f"\n- Connection Error: {str(e)}"

def cancel_recovery(access_token):
    """Cancel Recovery Email - Option 4"""
    url = "https://100067.connect.garena.com/game/account_security/bind:cancel_request"
    data = {'app_id': "100067", 'access_token': access_token}
    try:
        r = requests.post(url, headers=HEADERS, data=data, timeout=15)
        if r.status_code == 200:
            resp_json = r.json()
            if resp_json.get("result") == 0:
                return "✅ Recovery request cancelled successfully!"
            else:
                return "❌ Failed to cancel request"
        else:
            return f"❌ HTTP Error: {r.status_code}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

def revoke_token(access_token):
    """Revoke Access Token - Option 7"""
    url = f"https://100067.connect.garena.com/oauth/logout?access_token={access_token}"
    try:
        r = requests.get(url, timeout=15)
        if r.text.strip() == '{"result":0}':
            return "✅ TOKEN REVOKED SUCCESSFULLY 🎉"
        else:
            return f"❌ Revoke failed: {r.text[:100]}"
    except Exception as e:
        return f"❌ Error: {str(e)}"

# ========== BOT COMMANDS ==========
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    
    if is_admin(user_id):
        welcome = """
👑 *RAM PAPA - Admin Panel*

*Admin Commands:*
🔑 `/genkey` - Generate new user key (1 Month)
📋 `/keys` - List all active keys
❌ `/delkey <key>` - Delete a key
ℹ️ `/users` - Show active users
👋 `/broadcast <msg>` - Send message to all users

*Bot Commands for Users:*
🔹 `/check <token>` - Check account status
🔹 `/cancel <token>` - Cancel recovery request
🔹 `/revoke <token>` - Revoke access token
"""
        bot.reply_to(message, welcome, parse_mode='Markdown')
    else:
        if check_auth(user_id):
            welcome = """
🤖 *RAM PAPA - Garena Account Tool*

*Available Commands:*
🔹 `/check <token>` - Check account status
🔹 `/cancel <token>` - Cancel recovery request
🔹 `/revoke <token>` - Revoke access token

*Example:*
`/check 93975703f10dda4f64d0f53efb68320b54e0c728fd9df8be7cdcbe3e5995ff`

⚠️ *Use at your own risk*
👨‍💻 Developer: @H4XRAMBHAI
"""
            bot.reply_to(message, welcome, parse_mode='Markdown')
        else:
            bot.reply_to(message, "❌ *Access Denied!*\n\nYou need a valid key to use this bot.\nContact admin to get a key.\n\nUse: `/activate <key>` to activate your key.", parse_mode='Markdown')

@bot.message_handler(commands=['activate'])
def activate_command(message):
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "❌ Usage: `/activate <key>`", parse_mode='Markdown')
        return
    
    key = args[1].upper()
    user_id = message.from_user.id
    
    if key in keys_db:
        key_data = keys_db[key]
        if key_data.get("used", False):
            bot.reply_to(message, "❌ Key already used!")
            return
        
        keys_db[key]["used"] = True
        keys_db[key]["user_id"] = user_id
        keys_db[key]["activated_at"] = datetime.now().isoformat()
        
        user_keys[user_id] = {
            "key": key,
            "expiry": key_data["expiry"],
            "activated_at": datetime.now().isoformat()
        }
        
        save_data()
        
        expiry_date = datetime.fromisoformat(key_data["expiry"]).strftime("%Y-%m-%d")
        bot.reply_to(message, f"✅ *Key Activated! (1 Month)*\n\n📅 Expires on: {expiry_date}\n\nUse /start to access the bot.", parse_mode='Markdown')
    else:
        bot.reply_to(message, "❌ Invalid Key!")

@bot.message_handler(commands=['genkey'])
def genkey_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Access Denied! Only admins can generate keys.")
        return
    
    key = generate_key()
    expiry = (datetime.now() + timedelta(days=30)).isoformat()
    expiry_date = datetime.fromisoformat(expiry).strftime("%Y-%m-%d")
    
    keys_db[key] = {
        "expiry": expiry,
        "used": False,
        "user_id": None,
        "created": datetime.now().isoformat()
    }
    save_data()
    
    bot.reply_to(message, f"✅ *New Key Generated! (1 Month)*\n\n`{key}`\n\n📅 Expires on: {expiry_date}\n\nSend this key to the user. They will use `/activate {key}`", parse_mode='Markdown')

@bot.message_handler(commands=['keys'])
def keys_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Access Denied! Only admins can view keys.")
        return
    
    if not keys_db:
        bot.reply_to(message, "No keys generated yet. Use `/genkey` to create one.")
        return
    
    output = "🔑 *Keys List:*\n\n"
    active_count = 0
    
    for key, data in keys_db.items():
        status = "✅ Active" if data.get("used") else "⭕ Inactive"
        user = data.get("user_id", "Not assigned")
        created = data.get("created", "Unknown")[:10]
        expiry = datetime.fromisoformat(data["expiry"]).strftime("%Y-%m-%d")
        output += f"`{key}` - {status}\n   User: `{user}`\n   Created: {created}\n   Expires: {expiry}\n\n"
        if data.get("used"):
            active_count += 1
    
    output += f"\n*Total: {len(keys_db)} keys | Active: {active_count}*"
    bot.reply_to(message, output, parse_mode='Markdown')

@bot.message_handler(commands=['delkey'])
def delkey_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Access Denied! Only admins can delete keys.")
        return
    
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "❌ Usage: `/delkey <key>`", parse_mode='Markdown')
        return
    
    key = args[1].upper()
    
    if key in keys_db:
        user_id = keys_db[key].get("user_id")
        if user_id and user_id in user_keys:
            del user_keys[user_id]
        
        del keys_db[key]
        save_data()
        bot.reply_to(message, f"✅ Key `{key}` deleted!")
    else:
        bot.reply_to(message, "❌ Key not found!")

@bot.message_handler(commands=['users'])
def users_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Access Denied! Only admins can view users.")
        return
    
    if not user_keys:
        bot.reply_to(message, "No active users.")
        return
    
    output = "👥 *Active Users:*\n\n"
    for user_id, data in user_keys.items():
        expiry = datetime.fromisoformat(data["expiry"]).strftime("%Y-%m-%d")
        output += f"User ID: `{user_id}`\n   Key: `{data['key']}`\n   Expires: {expiry}\n\n"
    
    bot.reply_to(message, output, parse_mode='Markdown')

@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "❌ Access Denied! Only admins can broadcast.")
        return
    
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        bot.reply_to(message, "❌ Usage: `/broadcast <message>`", parse_mode='Markdown')
        return
    
    msg_text = args[1]
    sent = 0
    
    for user_id in user_keys:
        try:
            bot.send_message(user_id, f"📢 *Broadcast from Admin:*\n\n{msg_text}", parse_mode='Markdown')
            sent += 1
            time.sleep(0.1)
        except:
            pass
    
    bot.reply_to(message, f"✅ Message sent to {sent} users!")

# ========== USER COMMANDS ==========

@bot.message_handler(commands=['check'])
def check_command(message):
    if not check_auth(message.from_user.id):
        bot.reply_to(message, "❌ Access Denied! Use /activate <key> first.")
        return
    
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "❌ Usage: `/check <access_token>`", parse_mode='Markdown')
        return
    
    token = args[1]
    bot.reply_to(message, "⏳ Checking account info...")
    result = check_account(token)
    bot.reply_to(message, result, parse_mode='Markdown')

@bot.message_handler(commands=['cancel'])
def cancel_command(message):
    if not check_auth(message.from_user.id):
        bot.reply_to(message, "❌ Access Denied! Use /activate <key> first.")
        return
    
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "❌ Usage: `/cancel <access_token>`", parse_mode='Markdown')
        return
    
    token = args[1]
    bot.reply_to(message, "⏳ Cancelling recovery request...")
    result = cancel_recovery(token)
    bot.reply_to(message, result)

@bot.message_handler(commands=['revoke'])
def revoke_command(message):
    if not check_auth(message.from_user.id):
        bot.reply_to(message, "❌ Access Denied! Use /activate <key> first.")
        return
    
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "❌ Usage: `/revoke <access_token>`", parse_mode='Markdown')
        return
    
    token = args[1]
    bot.reply_to(message, "⏳ Revoking token...")
    result = revoke_token(token)
    bot.reply_to(message, result)

@bot.message_handler(commands=['help'])
def help_command(message):
    if is_admin(message.from_user.id):
        help_text = """
👑 *Admin Commands:*
🔑 `/genkey` - Generate new user key (1 Month)
📋 `/keys` - List all keys
❌ `/delkey <key>` - Delete a key
👥 `/users` - Show active users
📢 `/broadcast <msg>` - Message all users

*User Commands:*
🔹 `/check <token>` - Check account
🔹 `/cancel <token>` - Cancel recovery
🔹 `/revoke <token>` - Revoke access token
🔹 `/activate <key>` - Activate your key
"""
    elif check_auth(message.from_user.id):
        help_text = """
🤖 *RAM PAPA - Garena Account Tool*

*Commands:*
🔹 `/check <token>` - Check account status
🔹 `/cancel <token>` - Cancel recovery request
🔹 `/revoke <token>` - Revoke access token

*Example:*
`/check 93975703f10dda4f64d0f53efb68320b54e0c728fd9df8be7cdcbe3e5995ff`

⚠️ *Use at your own risk*
"""
    else:
        help_text = """
❌ *Access Denied!*

You need a valid key to use this bot.

Use: `/activate <your_key>`

Contact admin to get a key.
"""
    bot.reply_to(message, help_text, parse_mode='Markdown')

@bot.message_handler(func=lambda m: True)
def echo_all(message):
    bot.reply_to(message, "❌ Unknown command. Use /help")

# ========== RUN BOT ==========
load_data()

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════╗
║  RAM PAPA - Bot Started (Multi-Admin)   ║
║  Owner ID: {}                           
║  Admins: {}                             
║  Press Ctrl+C to stop                    ║
╚══════════════════════════════════════════╝
    """.format(OWNER_ID, len(ADMIN_IDS)))
    
    bot.infinity_polling()
