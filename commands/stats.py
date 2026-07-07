import discord
from discord import app_commands

from economy.profile import get_profile
from database.mongo import get_economy


def setup(tree):

    @tree.command(
        name="stats",
        description="View your gambling statistics"
    )
    async def stats(interaction: discord.Interaction):

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        wins = profile.get("wins", 0)
        losses = profile.get("losses", 0)
        jackpots = profile.get("jackpots", 0)

        embed = discord.Embed(
            title="📊 Your Statistics",
            color=discord.Color.blue()
        )

        embed.add_field(
            name="Wins",
            value=f"🏆 {wins:,}",
            inline=False
        )

        embed.add_field(
            name="Losses",
            value=f"💀 {losses:,}",
            inline=False
        )

        embed.add_field(
            name="Jackpots",
            value=f"🎰 {jackpots:,}",
            inline=False
        )

        await interaction.response.send_message(embed=embed)