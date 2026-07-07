import discord
from discord import app_commands
import random

from economy.profile import get_profile
from database.mongo import get_economy


def setup(tree):

    @tree.command(
        name="roulette",
        description="Bet on a number (0-36) for 37x payout"
    )
    async def roulette(
        interaction: discord.Interaction,
        number: app_commands.Range[int, 0, 36],
        bet: app_commands.Range[int, 1, 100000]
    ):

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        balance = profile.get("balance", 0)

        # Check funds
        if bet > balance:
            return await interaction.response.send_message(
                f"❌ You don't have enough coins. Your balance is {balance}",
                ephemeral=True
            )

        # Roll result
        rolled = random.randint(0, 36)

        embed = discord.Embed(
            title="🎲 Roulette",
            color=discord.Color.dark_gold()
        )

        embed.add_field(
            name="Your Pick",
            value=str(number),
            inline=True
        )

        embed.add_field(
            name="Rolled",
            value=str(rolled),
            inline=True
        )

        embed.add_field(
            name="Bet",
            value=f"🪙 {bet}",
            inline=False
        )

        # Win condition
        if number == rolled:

            winnings = bet * 37

            economy.update_one(
                {
                    "guild_id": str(interaction.guild.id),
                    "user_id": str(interaction.user.id)
                },
                {"$inc": {"balance": winnings - bet}}
            )

            embed.add_field(
                name="Result",
                value=f"🎉 YOU WON {winnings} coins!",
                inline=False
            )

            embed.color = discord.Color.green()

        else:

            economy.update_one(
                {
                    "guild_id": str(interaction.guild.id),
                    "user_id": str(interaction.user.id)
                },
                {"$inc": {"balance": -bet}}
            )

            embed.add_field(
                name="Result",
                value=f"❌ You lost {bet} coins",
                inline=False
            )

            embed.color = discord.Color.red()

        await interaction.response.send_message(embed=embed)