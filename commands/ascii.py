import discord
from discord import app_commands
import pyfiglet

def setup(tree):

    @tree.command(name="ascii", description="Convert text into ASCII art")
    @app_commands.describe(text="Text to convert")
    async def ascii(interaction: discord.Interaction, text: str):

        ascii_text = pyfiglet.figlet_format(text)

        if len(ascii_text) > 1900:
            await interaction.response.send_message(
                "❌ Text too long for ASCII output.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="🔤 ASCII Art",
            description=f"```{ascii_text}```",
            color=discord.Color.gold()
        )

        embed.set_footer(text=f"Requested by {interaction.user.name}")

        await interaction.response.send_message(embed=embed)