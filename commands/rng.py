import random

import discord
from discord import app_commands


class RNGType(app_commands.Choice[str]):
    pass


def setup(tree):

    @tree.command(name="rng", description="Generate something random")
    @app_commands.describe(
        type="What would you like to generate?"
    )
    @app_commands.choices(type=[
        app_commands.Choice(name="🎲 Number (1-100)", value="number"),
        app_commands.Choice(name="🪙 Coin Flip", value="coin"),
        app_commands.Choice(name="🎲 Dice (1-6)", value="dice"),
        app_commands.Choice(name="😀 Emoji", value="emoji"),
        app_commands.Choice(name="🌍 Country", value="country"),
        app_commands.Choice(name="🔤 Letter", value="letter"),
        app_commands.Choice(name="🎨 Colour", value="colour")
    ])
    async def rng(interaction: discord.Interaction, type: str):

        countries = [
            "United Kingdom", "United States", "Canada", "France", "Germany",
            "Spain", "Italy", "Portugal", "Japan", "China",
            "South Korea", "Australia", "Brazil", "Mexico", "Argentina",
            "India", "Norway", "Sweden", "Finland", "Netherlands", "Belgium"
        ]

        emojis = [
            "😀", "😂", "🤣", "😍", "😎", "🥶", "🤯", "👀",
            "🔥", "💀", "🎉", "⭐", "🍕", "🍔", "🐱",
            "🐶", "🦊", "🐸", "🍉", "🚀"
        ]

        colours = [
            "Red", "Blue", "Green", "Yellow", "Purple",
            "Orange", "Pink", "Black", "White", "Cyan",
            "Magenta", "Brown", "Gold", "Silver"
        ]

        if type == "number":
            result = str(random.randint(1, 100))
            title = "🎲 Random Number"

        elif type == "coin":
            result = random.choice(["Heads", "Tails"])
            title = "🪙 Coin Flip"

        elif type == "dice":
            result = str(random.randint(1, 6))
            title = "🎲 Dice Roll"

        elif type == "emoji":
            result = random.choice(emojis)
            title = "😀 Random Emoji"

        elif type == "country":
            result = random.choice(countries)
            title = "🌍 Random Country"

        elif type == "letter":
            result = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            title = "🔤 Random Letter"

        elif type == "colour":
            result = random.choice(colours)
            title = "🎨 Random Colour"

        embed = discord.Embed(
            title=title,
            description=f"# {result}",
            color=discord.Color.random()
        )

        embed.set_footer(text=f"Requested by {interaction.user.name}")

        await interaction.response.send_message(embed=embed)