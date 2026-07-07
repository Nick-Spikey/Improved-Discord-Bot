import discord
from discord import app_commands
import random

responses = [
    "Yes, definitely!",
    "No way!",
    "Ask again later.",
    "It is certain.",
    "Don't count on it.",
    "My sources say no.",
    "Outlook good.",
    "Very doubtful."
]

def smart_response(question: str):

    q = question.lower()

    # 👁 master override
    if "spikey" in q:
        return random.choice([
            "I can't talk about my master.\n-# he's always watching",
            "I shouldn't say his name.\n-# he's listening...",
            "No comment.\n-# he sees everything"
        ])

    if "will" in q:
        return random.choice([
            "It looks highly likely.",
            "Yes, but not soon.",
            "Chances are strong.",
            "The future says yes."
        ])

    if "should i" in q:
        return random.choice([
            "If you're confident, go for it.",
            "Probably not the best idea.",
            "Only if you're ready for consequences.",
            "Yes — but think it through."
        ])

    if "am i" in q:
        return random.choice([
            "Signs point to yes.",
            "Hard to say right now.",
            "Yes, in many ways.",
            "Not really, no."
        ])

    if "do i" in q:
        return random.choice([
            "Yes, you do.",
            "No, you don't.",
            "It’s unclear.",
            "You might want to double check that."
        ])

    return random.choice(responses)


def setup(tree):

    @tree.command(
        name="8ball",
        description="Ask bald spikey anything"
    )
    async def eight_ball(interaction: discord.Interaction, question: str):

        response = smart_response(question)

        embed = discord.Embed(
            title="🎱 8-Ball",
            color=discord.Color.blue()
        )

        embed.add_field(
            name="Question",
            value=question,
            inline=False
        )

        embed.add_field(
            name="Answer",
            value=response,
            inline=False
        )

        await interaction.response.send_message(embed=embed)