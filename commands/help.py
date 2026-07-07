import discord
from discord import app_commands


def setup(tree):

    @tree.command(name="help", description="Show all bot commands")
    async def help(interaction: discord.Interaction):

        embed = discord.Embed(
            title="🤖 Bot Help Menu",
            description="All available commands organised by category:",
            color=discord.Color.blurple()
        )

        # --- FUN ---
        embed.add_field(
            name="🎮 Fun",
            value=(
                "`/ascii` - ASCII text generator\n"
                "`/8ball` - Ask the magic 8ball\n"
                "`/emojify` - Convert text to emojis\n"
                "`/reverse` - Reverse text\n"
                "`/rng` - Random generator\n"
                "`/spinwheel` - Spin a random wheel\n"
                "`/trivia` - Create your own trivia"
            ),
            inline=False
        )

        # --- ECONOMY ---
        embed.add_field(
            name="💰 Economy",
            value=(
                "`/balance` - Check your money\n"
                "`/daily` - Daily reward\n"
                "`/dig` - Dig for coins\n"
                "`/fish` - Fishing minigame\n"
                "`/giveMoney` - Give money to someone\n"
                "`/inventory` - View items\n"
                "`/shop` - Open shop\n"
                "`/stats` - View stats\n"                
                "`/roulette` - Russian roulette game\n"
                "`/slots` - Slot machine\n"
                "`/blackjack` - Play blackjack against ai\n"
                "`/coinflip` - Flip a coin"
            ),
            inline=False
        )

        # --- ADMIN ---
        embed.add_field(
            name="🛠 Admin",
            value=(
                "`/reset_user` - Reset a user's data\n"
                "`/reset_all` - Reset server data\n"
                "`/clear` - Clears then entire server"
            ),
            inline=False
        )

        # --- UTILITY ---
        embed.add_field(
            name="⏳ Utility",
            value=(
                "`/countdown` - Start countdown\n"
                "`/help` - Show this menu\n"
                "`/serverinfo` - Shows full server info"
            ),
            inline=False
        )

        embed.set_thumbnail(url=interaction.client.user.display_avatar.url)
        embed.set_footer(text=f"Requested by {interaction.user.name}")

        await interaction.response.send_message(embed=embed)