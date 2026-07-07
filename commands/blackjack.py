import discord
from discord import app_commands
import random

from economy.profile import get_profile
from database.mongo import get_economy


def setup(tree):
    def draw():
        card = random.randint(1, 13)

        if card == 1:
            return 11
        if card >= 11:
            return 10
        return card

    class BlackjackView(discord.ui.View):
        def __init__(self, interaction, economy, guild_id, user_id, bet):
            super().__init__(timeout=60)
            self.interaction = interaction
            self.economy = economy
            self.guild_id = guild_id
            self.user_id = user_id
            self.bet = bet

            self.player = draw() + draw()
            self.dealer = draw() + draw()
            self.game_over = False

        def update_embed(self, reveal=False):

            dealer_value = self.dealer if reveal else "❓"

            embed = discord.Embed(
                title="🃏 Blackjack",
                color=discord.Color.dark_green()
            )

            embed.add_field(name="Your Hand", value=str(self.player), inline=True)
            embed.add_field(name="Dealer", value=str(dealer_value), inline=True)
            embed.add_field(name="Bet", value=f"🪙 {self.bet}", inline=False)

            return embed

        async def end_game(self, interaction, result, color, payout=0):

            self.game_over = True

            if payout != 0:
                self.economy.update_one(
                    {
                        "guild_id": str(self.guild_id),
                        "user_id": str(self.user_id)
                    },
                    {"$inc": {"balance": payout}}
                )

            for item in self.children:
                item.disabled = True

            embed = self.update_embed(reveal=True)
            embed.add_field(name="Result", value=result, inline=False)
            embed.color = color

            await interaction.response.edit_message(embed=embed, view=self)

        @discord.ui.button(label="Hit", style=discord.ButtonStyle.green)
        async def hit(self, interaction: discord.Interaction, button: discord.ui.Button):

            if interaction.user.id != self.user_id:
                return await interaction.response.send_message("❌ Not your game.", ephemeral=True)

            self.player += draw()

            if self.player > 21:
                await self.end_game(
                    interaction,
                    "💥 You busted! You lose.",
                    discord.Color.red(),
                    payout=0
                )
                return

            await interaction.response.edit_message(embed=self.update_embed(), view=self)

        @discord.ui.button(label="Stand", style=discord.ButtonStyle.red)
        async def stand(self, interaction: discord.Interaction, button: discord.ui.Button):

            if interaction.user.id != self.user_id:
                return await interaction.response.send_message("❌ Not your game.", ephemeral=True)

            while self.dealer < 17:
                self.dealer += draw()

            if self.dealer > 21 or self.player > self.dealer:

                payout = self.bet * 2

                await self.end_game(
                    interaction,
                    f"🎉 You win {payout} coins!",
                    discord.Color.green(),
                    payout=self.bet * 2
                )

            elif self.player == self.dealer:

                await self.end_game(
                    interaction,
                    "🤝 Push! Your bet is returned.",
                    discord.Color.light_grey(),
                    payout = self.bet
                )

            else:

                await self.end_game(
                    interaction,
                    "❌ You lose!",
                    discord.Color.red(),
                    payout= 0
                )

    @tree.command(name="blackjack", description="Play blackjack with hit/stand buttons")
    async def blackjack(interaction: discord.Interaction, bet: app_commands.Range[int, 1, 100000]):

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        balance = profile.get("balance", 0)

        if bet > balance:
            return await interaction.response.send_message(
                f"❌ You don't have enough coins. Your balance is {balance}",
                ephemeral=True
            )

        economy.update_one(
            {
                "guild_id": str(interaction.guild.id),
                "user_id": str(interaction.user.id)
            },
            {
                "$inc": {
                    "balance": -bet
                }
            }
        )

        view = BlackjackView(
            interaction,
            economy,
            interaction.guild.id,
            interaction.user.id,
            bet
        )

        await interaction.response.send_message(
            embed=view.update_embed(),
            view=view
        )