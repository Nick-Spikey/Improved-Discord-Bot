import asyncio
import random

import discord
from discord import app_commands


def setup(tree):

    @tree.command(name="spinwheel", description="Spin a wheel to choose a random option")
    @app_commands.describe(options="Separate each option with a comma")
    async def spinwheel(interaction: discord.Interaction, options: str):

        choices = [choice.strip() for choice in options.split(",") if choice.strip()]

        if len(choices) < 2:
            await interaction.response.send_message(
                "❌ Please provide at least **2** options separated by commas.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="🎡 Spinning Wheel",
            description="Spinning...",
            color=discord.Color.blurple()
        )

        embed.set_footer(text=f"Requested by {interaction.user.name}")

        await interaction.response.send_message(embed=embed)

        message = await interaction.original_response()

        spin_choices = random.choices(choices, k=20)
        delays = [
            0.08, 0.08, 0.08, 0.09, 0.09,
            0.10, 0.11, 0.12, 0.13, 0.14,
            0.15, 0.17, 0.19, 0.21, 0.24,
            0.28, 0.33, 0.39, 0.46, 0.55
        ]

        for choice, delay in zip(spin_choices, delays):
            embed.description = f"🎡 **{choice}**"
            await message.edit(embed=embed)
            await asyncio.sleep(delay)

        winner = random.choice(choices)

        embed.title = "🏆 Winner!"
        embed.color = discord.Color.green()
        embed.description = f"🎉 The wheel landed on...\n\n# **{winner}**"

        await message.edit(embed=embed)