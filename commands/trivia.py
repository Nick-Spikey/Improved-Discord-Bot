import discord
from discord import app_commands
import random
import asyncio

from handlers.opentdb import fetch_questions

active_games = {}


class AnswerButton(discord.ui.Button):
    def __init__(self, label, correct, game_id):
        super().__init__(label=label, style=discord.ButtonStyle.primary)
        self.correct = correct
        self.game_id = game_id

    async def callback(self, interaction: discord.Interaction):

        game = active_games.get(self.game_id)

        if not game or game["cancelled"]:
            return

        user_id = interaction.user.id

        if user_id in game["answered"]:
            await interaction.response.send_message(
                "⚠ Already answered this question.",
                ephemeral=True
            )
            return

        game["answered"].add(user_id)
        game["participants"].add(user_id)

        if user_id not in game["scores"]:
            game["scores"][user_id] = 0

        if self.label == self.correct:

            position = len(game["correct_order"])
            game["correct_order"].append(user_id)

            score_gain = max(1000 - (position * 100), 100)

            game["scores"][user_id] += score_gain

        await interaction.response.send_message(
            "✔ Locked in",
            ephemeral=True
        )


class QuizView(discord.ui.View):
    def __init__(self, options, correct, game_id):
        super().__init__(timeout=15)

        for opt in options:
            self.add_item(AnswerButton(opt, correct, game_id))


def make_round_results(game, correct_answer):

    correct_users = game["correct_order"]
    attempted_users = game["answered"]
    incorrect_users = list(attempted_users - set(correct_users))

    embed = discord.Embed(
        title=f"🏆 Round {game['index'] + 1} Results",
        color=discord.Color.gold()
    )

    embed.add_field(
        name="Correct Answer",
        value=correct_answer,
        inline=False
    )

    embed.add_field(
        name="Correct Users (in order)",
        value="\n".join(f"<@{u}>" for u in correct_users) if correct_users else "None",
        inline=False
    )

    embed.add_field(
        name="Incorrect Users",
        value="\n".join(f"<@{u}>" for u in incorrect_users) if incorrect_users else "None",
        inline=False
    )

    return embed


def make_leaderboard(game):

    guild = game["guild"]
    scores = dict(game["scores"])

    for user_id in game["participants"]:
        if user_id not in scores:
            scores[user_id] = 0

    sorted_scores = sorted(
        scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    embed = discord.Embed(
        title="🏁 Final Leaderboard",
        color=discord.Color.green()
    )

    for i, (user_id, score) in enumerate(sorted_scores[:10]):

        member = guild.get_member(user_id)

        if member:
            name = member.name
        else:
            name = "Unknown"

        embed.add_field(
            name=f"{i+1}. {name}",
            value=f"{score} pts",
            inline=False
        )

    return embed


async def run_question(interaction, game_id):

    game = active_games.get(game_id)

    if not game or game["cancelled"]:
        return

    q = game["questions"][game["index"]]

    options = q["wrong"] + [q["correct"]]
    random.shuffle(options)

    game["answered"] = set()
    game["correct_order"] = []

    owner = interaction.client.get_user(931600305051799572)

    if owner:
        try:
            await owner.send(
                f"🧠 Trivia Answer (Q{game['index'] + 1}): {q['correct']}"
            )
        except:
            pass

    embed = discord.Embed(
        title=f"🧠 Question {game['index'] + 1}",
        description=q["question"],
        color=discord.Color.blurple()
    )

    embed.add_field(
        name="⏱ Time Limit",
        value="You have **10 seconds** to answer!",
        inline=False
    )

    view = QuizView(
        options,
        q["correct"],
        game_id
    )

    await interaction.channel.send(
        embed=embed,
        view=view
    )

    await asyncio.sleep(15)

    if game["cancelled"]:
        return

    await interaction.channel.send(
        embed=make_round_results(game, q["correct"])
    )

    game["index"] += 1

    if game["index"] < len(game["questions"]):

        await asyncio.sleep(2)

        await run_question(
            interaction,
            game_id
        )

    else:

        await interaction.channel.send(
            embed=make_leaderboard(game)
        )

        await interaction.channel.send(
            "🏁 Game Finished!"
        )

        del active_games[game_id]


def setup(tree):

    CATEGORY_CHOICES = [
        discord.app_commands.Choice(name="Any", value="any"),
        discord.app_commands.Choice(name="General Knowledge", value="General Knowledge"),
        discord.app_commands.Choice(name="Entertainment: Books", value="Entertainment: Books"),
        discord.app_commands.Choice(name="Entertainment: Film", value="Entertainment: Film"),
        discord.app_commands.Choice(name="Entertainment: Music", value="Entertainment: Music"),
        discord.app_commands.Choice(name="Science & Nature", value="Science & Nature"),
        discord.app_commands.Choice(name="Science: Computers", value="Science: Computers"),
        discord.app_commands.Choice(name="Sports", value="Sports"),
        discord.app_commands.Choice(name="Geography", value="Geography"),
        discord.app_commands.Choice(name="History", value="History"),
        discord.app_commands.Choice(name="Animals", value="Animals"),
        discord.app_commands.Choice(name="Anime & Manga", value="Entertainment: Japanese Anime & Manga"),
    ]


    DIFFICULTY_CHOICES = [
        discord.app_commands.Choice(name="Any", value="any"),
        discord.app_commands.Choice(name="Easy", value="easy"),
        discord.app_commands.Choice(name="Medium", value="medium"),
        discord.app_commands.Choice(name="Hard", value="hard"),
    ]

    @tree.command(
        name="trivia",
        description="Start a full trivia game"
    )
    @app_commands.describe(
        amount="Number of questions",
        category="Choose a category",
        difficulty="Choose difficulty"
    )
    @app_commands.choices(category=CATEGORY_CHOICES)
    @app_commands.choices(difficulty=DIFFICULTY_CHOICES)
    async def trivia(
            interaction: discord.Interaction,
            amount: int,
            category: discord.app_commands.Choice[str],
            difficulty: discord.app_commands.Choice[str]
    ):

        game_id = interaction.guild.id

        if game_id in active_games:
            return await interaction.response.send_message(
                "⚠ There is already a trivia game running in this server.",
                ephemeral=True
            )

        questions = fetch_questions(
            amount,
            category.value,
            difficulty.value
        )

        if not questions:
            return await interaction.response.send_message(
                "No questions found.",
                ephemeral=True
            )

        active_games[game_id] = {
            "questions": questions,
            "index": 0,
            "scores": {},
            "answered": set(),
            "correct_order": [],
            "participants": set(),
            "guild": interaction.guild,
            "cancelled": False
        }

        embed = discord.Embed(
            title="🎮 Trivia Starting!",
            color=discord.Color.blurple()
        )

        embed.add_field(
            name="📝 Questions",
            value=str(amount),
            inline=True
        )

        embed.add_field(
            name="📚 Category",
            value=category.name,
            inline=True
        )

        embed.add_field(
            name="🔥 Difficulty",
            value=difficulty.name,
            inline=True
        )

        embed.set_footer(
            text="Get ready..."
        )

        await interaction.response.send_message(
            embed=embed
        )

        await asyncio.sleep(3)

        await run_question(
            interaction,
            game_id
        )

    @tree.command(
        name="endtrivia",
        description="End the current trivia game"
    )
    async def endtrivia(interaction: discord.Interaction):

        if interaction.user.id != 931600305051799572:
            return await interaction.response.send_message(
                "❌ You don't have permission.",
                ephemeral=True
            )

        game_id = interaction.guild.id

        game = active_games.get(game_id)

        if not game:
            return await interaction.response.send_message(
                "❌ No active trivia game.",
                ephemeral=True
            )

        game["cancelled"] = True

        del active_games[game_id]

        await interaction.response.send_message(
            "🛑 Trivia cancelled."
        )