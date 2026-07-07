import discord
import os
from dotenv import load_dotenv
from discord import app_commands

from database.mongo import init_mongo
from handlers.command_loader import load_commands

nuke_protection = True

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.messages = True
intents.presences = True
intents.members = True

client = discord.Client(intents=intents)

tree = app_commands.CommandTree(client)

@client.event
async def on_ready():

    print("=" * 50)
    print("🚀 Starting bot...")

    print("🗄 Initializing MongoDB...")
    init_mongo()
    print("✅ MongoDB connected.")

    print("📂 Loading slash commands...")
    load_commands(tree)
    print("✅ Commands loaded.")

    print("🔄 Syncing application commands...")
    synced = await tree.sync()
    print(f"✅ Synced {len(synced)} slash commands.")

    print("=" * 50)
    print(f"🤖 Logged in as: {client.user}")
    print(f"🆔 Bot ID: {client.user.id}")
    print(f"🌐 Connected to {len(client.guilds)} server(s)")
    print(f"👥 Watching {sum(g.member_count or 0 for g in client.guilds)} users")
    print("🟢 Bot is fully online!")
    print("=" * 50)

    print("\n🌐 Connected Servers")
    print("-" * 60)

    for guild in client.guilds:
        owner = guild.owner or guild.get_member(guild.owner_id)

        print(
            f"📌 {guild.name}\n"
            f"   🆔 ID: {guild.id}\n"
            f"   👑 Owner: {owner}\n"
            f"   👥 Members: {guild.member_count}\n"
        )

    print("-" * 60)

@client.event
async def on_message(message: discord.Message):

    # ignore bots
    if message.author.bot:
        return

    # your existing ping command
    if message.content.lower() == "!ping":
        await message.channel.send("pong")

    # ---------------- LOGGER ---------------- #

    log_data = (
        f"[MESSAGE LOG]\n"
        f"User: {message.author} ({message.author.id})\n"
        f"Server: {message.guild.name if message.guild else 'DM'} ({message.guild.id if message.guild else 'DM'})\n"
        f"Channel: #{message.channel} ({message.channel.id})\n"
        f"Content: {message.content}\n"
        f"----------------------------------------"
    )

    print(log_data)

client.run(os.getenv("DISCORD_TOKEN"))