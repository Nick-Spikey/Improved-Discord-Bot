import discord
from discord import app_commands

from database.mongo import get_economy
from utils.permissions import is_admin


def setup(tree):

    @tree.command(
        name="reset_all",
        description="Reset everyone's balance in this server"
    )
    async def reset_all(interaction: discord.Interaction):

        # Permission check
        if not is_admin(interaction):
            return await interaction.response.send_message(
                "❌ You do not have permission to use this command.",
                ephemeral=True
            )

        economy = get_economy()

        # Reset only THIS guild (important safety fix)
        result = economy.update_many(
            {"guild_id": str(interaction.guild.id)},
            {"$set": {"balance": 0}}
        )

        modified_count = result.modified_count

        embed = discord.Embed(
            title="🔄 Economy Reset",
            description=f"Reset balance for **{modified_count} users** in this server.",
            color=discord.Color.orange()
        )

        await interaction.response.send_message(embed=embed, ephemeral=True)