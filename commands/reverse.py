import discord
from discord import app_commands


def setup(tree):

    @tree.command(name="reverse", description="Reverse some text")
    @app_commands.describe(text="The text to reverse")
    async def reverse(interaction: discord.Interaction, text: str):

        reversed_text = text[::-1]

        embed = discord.Embed(
            title="🔄 Reversed Text",
            description=f"```{reversed_text}```",
            color=discord.Color.blurple()
        )

        embed.set_footer(text=f"Requested by {interaction.user.name}")

        await interaction.response.send_message(embed=embed)