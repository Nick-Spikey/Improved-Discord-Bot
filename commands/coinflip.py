import discord
from discord import app_commands
import random

from economy.profile import get_profile
from database.mongo import get_economy


def setup(tree):

    @tree.command(
        name="coinflip",
        description="Bet money on a coin flip"
    )
    async def coinflip(
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 10, 100000]
    ):

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        balance = profile.get("balance", 0)

        # Check minimum bet
        if amount < 10:
            return await interaction.response.send_message(
                "❌ Minimum bet is **10 coins**",
                ephemeral=True
            )

        # Check funds
        if amount > balance:
            return await interaction.response.send_message(
                f"❌ You don't have enough coins. Balance: {balance}",
                ephemeral=True
            )

        # Flip coin
        result = random.choice(["heads", "tails"])
        user_choice = random.choice(["heads", "tails"])  # you can upgrade later

        # Actually better: let user pick choice (optional upgrade later)

        win = random.choice([True, False])

        embed = discord.Embed(
            title="🪙 Coin Flip",
            color=discord.Color.gold()
        )

        embed.add_field(
            name="Bet",
            value=f"🪙 {amount}",
            inline=True
        )

        embed.add_field(
            name="Result",
            value=result.capitalize(),
            inline=True
        )

        # Win / lose logic
        if win:

            economy.update_one(
                {
                    "guild_id": str(interaction.guild.id),
                    "user_id": str(interaction.user.id)
                },
                {"$inc": {"balance": amount}}
            )

            embed.add_field(
                name="Outcome",
                value=f"🎉 You won **{amount} coins**!",
                inline=False
            )

            embed.color = discord.Color.green()

        else:

            economy.update_one(
                {
                    "guild_id": str(interaction.guild.id),
                    "user_id": str(interaction.user.id)
                },
                {"$inc": {"balance": -amount}}
            )

            embed.add_field(
                name="Outcome",
                value=f"❌ You lost **{amount} coins**!",
                inline=False
            )

            embed.color = discord.Color.red()

        await interaction.response.send_message(embed=embed)