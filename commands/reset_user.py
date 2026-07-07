import discord
from discord import app_commands

from database.mongo import get_economy
from utils.permissions import is_admin


def setup(tree):

    @tree.command(
        name="reset_user",
        description="Reset a user's balance in this server"
    )
    async def reset_user(
        interaction: discord.Interaction,
        user: discord.Member
    ):

        # Permission check
        if not is_admin(interaction):
            return await interaction.response.send_message(
                "❌ You do not have permission to use this command.",
                ephemeral=True
            )

        economy = get_economy()

        # Reset ONLY this user in this guild
        result = economy.update_one(
            {
                "guild_id": str(interaction.guild.id),
                "user_id": str(user.id)
            },
            {"$set": {"balance": 0}}
        )

        if result.matched_count == 0:
            return await interaction.response.send_message(
                "❌ This user has no economy profile yet.",
                ephemeral=True
            )

        embed = discord.Embed(
            title="🔄 User Reset",
            description=f"Reset balance for {user.mention}",
            color=discord.Color.red()
        )

        await interaction.response.send_message(embed=embed, ephemeral=True)