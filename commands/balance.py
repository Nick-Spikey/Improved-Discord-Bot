import discord
from discord import app_commands
from economy.profile import get_profile


def setup(tree):

    @tree.command(name="balance", description="Check your balance")
    async def balance(interaction: discord.Interaction):

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        embed = discord.Embed(
            title="💰 Wallet",
            description=f"**{interaction.user.name}**, here is your balance:",
            color=discord.Color.gold()
        )

        embed.add_field(
            name="Balance",
            value=f"🪙 `{profile['balance']:,}` coins",
            inline=False
        )

        embed.set_thumbnail(url=interaction.user.display_avatar.url)

        embed.set_footer(
            text=f"Server: {interaction.guild.name}"
        )

        await interaction.response.send_message(embed=embed)