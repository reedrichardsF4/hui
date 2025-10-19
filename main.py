import os
from datetime import datetime
from telethon import TelegramClient, events
from telethon.errors import UserPrivacyRestrictedError, PeerFloodError
from dotenv import load_dotenv

# 🔐 Load environment variables from .env
load_dotenv()

api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")
target_group_id = int(os.getenv("TARGET_GROUP_ID"))  # Group to listen in
log_group_id = int(os.getenv("LOG_GROUP_ID"))        # Group to send logs

client = TelegramClient('user_session', api_id, api_hash)

# 📤 Function to log messages to log group
async def log_to_group(message: str):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    try:
        await client.send_message(log_group_id, f"[{timestamp}] {message}")
    except Exception as e:
        print(f"⚠️ Failed to send log to group: {e}")

# 🚨 Handle new user joins
@client.on(events.ChatAction)
async def handle_new_join(event):
    print(f"[DEBUG] ChatAction event received: chat_id={event.chat_id}")

    if event.chat_id != target_group_id:
        print("[DEBUG] Ignored event from unrelated group.")
        return

    if event.user_joined or event.user_added:
        try:
            new_user = await event.get_user()
            user_id = new_user.id
            first_name = new_user.first_name or "Unknown"

            print(f"[DEBUG] New user joined: {first_name} ({user_id})")
            await log_to_group(f"👤 New member: {first_name} ({user_id}) joined the group")

            # ✉️ Attempt to send private welcome message
            welcome_msg = (
                f"👋 Hi {first_name},\n\n"
                "Due to the increasing number of Telegram scammers and user safety concerns, "
                "the **OKX** Telegram group has been Re-enforced to **This Chat For Assistance and Feedback**.\n\n"
                "📨 For feedback:\n"
                "📌 Create a ticket on Discord: https://discord.gg/aVzPzfgx\n"
                "📧 Email: hello@mathwallet.org\n"
                "🐦 Twitter: https://twitter.com/MathWallet\n"
                "💬 In-App support: https://blog.mathwallet.org/?p=2475\n"
                "🔒 Join Private Telegram: https://t.me/+85uMVGGnlMtlMjBh"
            )

            print(f"[DEBUG] Sending DM to {user_id}")

            try:
                entity = await client.get_input_entity(user_id)
                await client.send_message(entity, welcome_msg)
                await log_to_group(f"✅ DM sent to {first_name}")
            except ValueError as e:
                await log_to_group(f"❌ Entity lookup failed for {user_id}: {e}")
            except UserPrivacyRestrictedError:
                await log_to_group(f"🔒 {first_name} has DM privacy settings enabled.")
            except PeerFloodError:
                await log_to_group("🚨 PeerFloodError: Too many messages — Telegram temporarily blocked this action.")
            except Exception as e:
                await log_to_group(f"⚠️ Unexpected error for {user_id}: {e}")

        except Exception as e:
            await log_to_group(f"⚠️ Failed to process user join: {e}")

# 🚀 Start the bot
async def main():
    print("🤖 Userbot starting...")
    await log_to_group("🟢 Bot started and running")

client.start()
client.loop.run_until_complete(main())
client.run_until_disconnected()





