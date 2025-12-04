from telethon import TelegramClient, events, errors
import re
import asyncio
import random
import os
from dotenv import load_dotenv

load_dotenv()

api_id = os.getenv("API_ID")
api_hash = os.getenv("API_HASH")
phone = os.getenv("PHONE")

if not all([api_id, api_hash, phone]):
    print("❌ CRITICAL ERROR: Credentials (API_ID, API_HASH, PHONE) were not found.")
    print("   Make sure you have created a .env file and filled it with your information.")
    exit()

source_channel = os.getenv("SOURCE_CHANNEL")
destination_group_id = os.getenv("DESTINATION_GROUP_ID")

amazon_pattern = re.compile(r'https?://(?:www\.)?(?:amazon\.(?:[a-z]{2,3})(?:\.[a-z]{2})?|amzn\.to|a\.co)/[^\s]+')

client = TelegramClient('session_promocoes', api_id, api_hash)

@client.on(events.NewMessage(chats=source_channel))
async def filter_and_forward(event):
    """
    This function is called for each new message in the source channel.
    It filters messages containing Amazon links and forwards them
    to the destination group, taking precautions to avoid being banned.
    """
    message_text = event.message.text or event.message.caption or ""

    if not amazon_pattern.search(message_text):
        return

    print("✅ Amazon link found. Preparing to forward...")

    try:
        # --- ANTI-BAN MEASURE: Random Delay ---
        # Adds a random delay to simulate more human-like behavior.
        # This is CRUCIAL to avoid being limited or banned by Telegram for bot activity.
        delay = random.uniform(8, 22)  # Delay between 8 and 22 seconds.
        print(f"⏳ Waiting for {delay:.1f} seconds to simulate human behavior...")
        await asyncio.sleep(delay)

        await client.forward_messages(destination_group_id, event.message)
        print("✅ Message forwarded successfully!")

    except errors.FloodWaitError as e:
        # Telethon handles "flood waits" automatically, but it's good to log and wait a bit more.
        print(f"⌛️ Flood Wait: Telegram asked to wait for {e.seconds}s. The script will pause and continue.")
        await asyncio.sleep(e.seconds + 5)

    except errors.ChatWriteForbiddenError:
        print(f"❌ PERMISSION ERROR: Check if you have permission to send messages in the destination group ({destination_group_id}).")
        print("   The script will be stopped. Check permissions and restart.")
        await client.disconnect()
        
    except Exception as e:
        print(f"❌ An unexpected error occurred while forwarding: {e}")

async def main():
    """Main function to start the client and ensure it stops safely."""
    try:
        print("Connecting to Telegram...")
        await client.start(phone)
        print("✅ Bot connected and monitoring. Press Ctrl+C to stop.")
        await client.run_until_disconnected()
    finally:
        if client.is_connected():
            await client.disconnect()
        print("🔌 Bot disconnected.")

if __name__ == '__main__':
    try:
        print("Starting the bot...")
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("\nBot interrupted by the user.")
    except Exception as e:
        print(f"\n❌ A critical error occurred: {e}")
    finally:
        print("Program finished.")