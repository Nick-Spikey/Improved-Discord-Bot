import discord
from discord import app_commands

from economy.profile import get_profile


def setup(tree):

    @tree.command(
        name="inventory",
        description="View your items"
    )
    async def inventory(interaction: discord.Interaction):

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        inventory = profile.get("inventory", {})

        embed = discord.Embed(
            title="🎒 Your Inventory",
            color=discord.Color.green()
        )

        if not inventory:
            embed.description = "Your inventory is empty."
        else:
            item_list = "\n".join(
                f"📦 **{item}** x{quantity}"
                for item, quantity in inventory.items()
            )
            embed.description = item_list

        await interaction.response.send_message(embed=embed)