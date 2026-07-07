import discord
from discord import app_commands

YOUR_ID = 931600305051799572


def setup(tree):

    @tree.command(
        name="speak",
        description="Speak as the bot in a selected channel"
    )
    @app_commands.describe(
        channel="Channel to send the message in",
        message="Message to send",
        role="Optional role to ping"
    )
    async def speak(
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        message: str,
        role: discord.Role = None
    ):

        # 🔒 owner lock
        if interaction.user.id != YOUR_ID:
            return await interaction.response.send_message("❌ Not allowed.", ephemeral=True)

        # build message
        content = message

        if role:
            content = f"{role.mention} {content}"

        # send to chosen channel
        await channel.send(content)

        await interaction.response.send_message(
            f"✅ Sent to {channel.mention}",
            ephemeral=True
        )