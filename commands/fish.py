import discord
from discord import app_commands
import random

from economy.profile import get_profile
from economy.multipliers import get_best_multiplier
from database.mongo import get_economy
from items import catch_types, fishing_rods


def setup(tree):

    @tree.command(
        name="fish",
        description="Go fishing for loot"
    )
    @app_commands.checks.cooldown(rate=1, per=5.0)
    async def fish(interaction: discord.Interaction):

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        inventory = profile.get("inventory", {})

        multiplier = get_best_multiplier(inventory, fishing_rods)

        caught_item = random.choice(catch_types)

        base_value = caught_item["value"]
        final_value = base_value * multiplier

        economy.update_one(
            {
                "guild_id": str(interaction.guild.id),
                "user_id": str(interaction.user.id)
            },
            {"$inc": {"balance": final_value}}
        )

        embed = discord.Embed(
            title="🎣 Fishing Results",
            color=discord.Color.blue()
        )

        embed.add_field(
            name="Catch",
            value=f"{caught_item['emoji']} **{caught_item['name']}**",
            inline=False
        )

        embed.add_field(
            name="Multiplier Used",
            value=f"⚡ {multiplier}x",
            inline=False
        )

        embed.add_field(
            name="Result",
            value=f"💰 {final_value:.2f} coins",
            inline=False
        )

        await interaction.response.send_message(embed=embed)