import asyncio

import discord
from discord import app_commands


def setup(tree):

    @tree.command(name="countdown", description="Start a countdown")
    @app_commands.describe(
        seconds="How many seconds to count down from",
        message="Optional message to display"
    )
    async def countdown(
        interaction: discord.Interaction,
        seconds: app_commands.Range[int, 1, 300],
        message: str = "Time remaining"
    ):

        embed = discord.Embed(
            title="⏳ Countdown",
            description=f"**{message}**\n\n⏱️ `{seconds}` seconds",
            color=discord.Color.orange()
        )

        embed.set_footer(text=f"Started by {interaction.user.name}")

        await interaction.response.send_message(embed=embed)

        msg = await interaction.original_response()

        for remaining in range(seconds - 1, -1, -1):
            await asyncio.sleep(1)

            if remaining > 0:
                embed.description = f"**{message}**\n\n⏱️ `{remaining}` seconds"
            else:
                embed.title = "🎉 Countdown Complete!"
                embed.description = f"**{message}**\n\n✅ **Time's up!**"
                embed.color = discord.Color.green()

            await msg.edit(embed=embed)