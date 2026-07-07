import discord
from discord import app_commands


LETTER_EMOJIS = {
    **{chr(i + 97): chr(0x1F1E6 + i) for i in range(26)},
    "0": "0️⃣",
    "1": "1️⃣",
    "2": "2️⃣",
    "3": "3️⃣",
    "4": "4️⃣",
    "5": "5️⃣",
    "6": "6️⃣",
    "7": "7️⃣",
    "8": "8️⃣",
    "9": "9️⃣",
    "!": "❗",
    "?": "❓"
}


def setup(tree):

    @tree.command(name="emojiify", description="Turn text into emoji letters")
    @app_commands.describe(text="The text to convert")
    async def emojiify(interaction: discord.Interaction, text: str):

        result = []

        for char in text.lower():
            if char in LETTER_EMOJIS:
                result.append(LETTER_EMOJIS[char])
            elif char == " ":
                result.append("   ")
            else:
                result.append(char)

        embed = discord.Embed(
            title="😀 Emojiify",
            description=" ".join(result),
            color=discord.Color.gold()
        )

        embed.set_footer(text=f"Requested by {interaction.user.name}")

        await interaction.response.send_message(embed=embed)