import discord
from discord import app_commands
import time
import random

from database.mongo import client


def setup(tree):

    @tree.command(name="ping", description="Bot system diagnostics")
    async def ping(interaction: discord.Interaction):

        start = time.time()

        await interaction.response.send_message("🔄 Running diagnostics...")

        # -----------------------
        # Discord latency
        # -----------------------
        api_latency = round(interaction.client.latency * 1000)

        if api_latency < 80:
            api_status = "🟢 Ultra Stable"
        elif api_latency < 150:
            api_status = "🟡 Stable"
        elif api_latency < 250:
            api_status = "🟠 Slight Delay"
        else:
            api_status = "🔴 High Latency"

        # -----------------------
        # MongoDB ping
        # -----------------------
        try:
            db_start = time.time()
            client.admin.command("ping")
            db_latency = round((time.time() - db_start) * 1000)

            if db_latency < 20:
                db_status = "🟢 Instant"
            elif db_latency < 80:
                db_status = "🟡 Fast"
            elif db_latency < 200:
                db_status = "🟠 Slow"
            else:
                db_status = "🔴 Laggy"

        except Exception:
            db_latency = None
            db_status = "❌ Offline"

        # -----------------------
        # Total response time
        # -----------------------
        total = round((time.time() - start) * 1000)

        if total < 200:
            bot_status = "🟢 Lightning Response"
        elif total < 500:
            bot_status = "🟡 Smooth"
        elif total < 1000:
            bot_status = "🟠 Noticeable Delay"
        else:
            bot_status = "🔴 Sluggish"

        vibes = [
            "⚡ Systems online and stable",
            "🚀 All cores operational",
            "🧠 Neural link active",
            "📡 Signal locked",
            "💾 Database humming quietly"
        ]

        embed = discord.Embed(
            title="🖥 System Diagnostics",
            description=random.choice(vibes),
            color=discord.Color.blurple()
        )

        embed.add_field(
            name="📡 Discord API",
            value=f"{api_status}\n`{api_latency}ms`",
            inline=True
        )

        embed.add_field(
            name="🗄 Database",
            value=f"{db_status}\n`{db_latency if db_latency else 'N/A'}ms`",
            inline=True
        )

        embed.add_field(
            name="⚙️ Bot Response",
            value=f"{bot_status}\n`{total}ms`",
            inline=True
        )

        embed.set_footer(text="System health check complete • no issues detected (probably)")

        await interaction.edit_original_response(embed=embed)