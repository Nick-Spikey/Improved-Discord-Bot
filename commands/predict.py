import discord
from discord import app_commands
import random
import hashlib

# ---------------- ELO RATINGS ----------------

ratings = {
    "england": 1850, "france": 1880, "germany": 1840, "spain": 1860,
    "portugal": 1835, "netherlands": 1825, "belgium": 1815, "croatia": 1785,
    "switzerland": 1765, "austria": 1755, "scotland": 1725, "czechia": 1730,
    "turkey": 1740, "sweden": 1735, "norway": 1750, "denmark": 1780,

    "brazil": 1890, "argentina": 1900, "colombia": 1820,
    "uruguay": 1810, "ecuador": 1760, "paraguay": 1750,

    "usa": 1780, "mexico": 1790, "canada": 1720,
    "panama": 1700, "haiti": 1650, "curaçao": 1640,

    "morocco": 1800, "senegal": 1790, "egypt": 1760,
    "ghana": 1750, "tunisia": 1745, "algeria": 1765,
    "ivory coast": 1755, "south africa": 1735,
    "cape verde": 1705, "dr congo": 1710,

    "japan": 1820, "south korea": 1810, "iran": 1790,
    "qatar": 1730, "saudi arabia": 1740, "australia": 1780,
    "uzbekistan": 1720, "iraq": 1705, "jordan": 1695,

    "new zealand": 1725
}

# ---------------- HELPERS ----------------

def get(team):
    return ratings.get(team.lower(), 1700)


def exp(a, b):
    return 1 / (1 + 10 ** ((b - a) / 400))


def goals(prob):
    return max(0, min(5, round(random.gauss(prob * 3, 1.1))))


def match_seed(team_a, team_b):
    key = f"{team_a.lower()}_{team_b.lower()}"
    return int(hashlib.md5(key.encode()).hexdigest(), 16)


# ---------------- CORE SIM ----------------

def resolve_match(team_a, team_b):

    seed = match_seed(team_a, team_b)
    random.seed(seed)

    r1, r2 = get(team_a), get(team_b)

    p1 = exp(r1, r2)
    p2 = 1 - p1

    s1 = goals(p1)
    s2 = goals(p2)

    # NO DRAWS EVER
    if s1 == s2:
        if random.random() < 0.5:
            s1 += 1
        else:
            s2 += 1

    return s1, s2


def get_confidence(team_a, team_b):

    seed = match_seed(team_a, team_b)
    random.seed(seed)

    r1, r2 = get(team_a), get(team_b)
    diff = abs(r1 - r2)

    return min(99, round(50 + diff / 20))


# ---------------- AUTOCOMPLETE ----------------

country_list = list(ratings.keys())

async def country_autocomplete(interaction: discord.Interaction, current: str):
    current = current.lower()

    return [
        app_commands.Choice(name=c.title(), value=c)
        for c in country_list
        if current in c.lower()
    ][:25]


# ---------------- COMMAND ----------------

def setup(tree):

    @tree.command(name="predict", description="Spikey World Cup prediction engine")
    @app_commands.describe(team_a="First team", team_b="Second team")
    @app_commands.autocomplete(team_a=country_autocomplete, team_b=country_autocomplete)
    async def predict(interaction: discord.Interaction, team_a: str, team_b: str):

        s1, s2 = resolve_match(team_a, team_b)
        confidence = get_confidence(team_a, team_b)

        winner = team_a if s1 > s2 else team_b

        embed = discord.Embed(
            title="🧠 Baldkey predicts...",
            description=f"⚽ {team_a} vs {team_b}",
            color=discord.Color.blurple()
        )

        embed.add_field(
            name="⚽ Predicted Score",
            value=f"{team_a} {s1} - {s2} {team_b}",
            inline=False
        )

        embed.add_field(
            name="🏆 Winner",
            value=winner,
            inline=False
        )

        embed.add_field(
            name="📊 Confidence",
            value=f"{confidence}%",
            inline=False
        )

        embed.set_footer(text="Elo + form + deterministic simulation engine")

        await interaction.response.send_message(embed=embed)