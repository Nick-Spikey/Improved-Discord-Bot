import discord
from discord import app_commands

from database.mongo import get_economy
from economy.profile import get_profile
from utils.permissions import is_admin


def setup(tree):

    @tree.command(
        name="givemoney",
        description="Give or remove money from a user (Admin only)"
    )
    async def givemoney(
        interaction: discord.Interaction,
        user: discord.Member,
        amount: int
    ):

        # Permission check
        if not is_admin(interaction):
            return await interaction.response.send_message(
                "❌ You need Administrator permission to use this command.",
                ephemeral=True
            )

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            user.id
        )

        economy.update_one(
            {
                "guild_id": str(interaction.guild.id),
                "user_id": str(user.id)
            },
            {"$inc": {"balance": amount}}
        )

        # Decide message type
        if amount >= 0:
            msg = f"✅ Gave **🪙 {amount:,} coins** to {user.mention}"
            color = discord.Color.green()
        else:
            msg = f"❌ Removed **🪙 {abs(amount):,} coins** from {user.mention}"
            color = discord.Color.red()

        embed = discord.Embed(
            title="💰 Money Updated",
            description=msg,
            color=color
        )

        await interaction.response.send_message(embed=embed)