import discord
from discord import app_commands
import random
import asyncio

from economy.profile import get_profile
from database.mongo import get_economy

slot_symbols = ["🍒", "🍋", "🍉", "⭐", "🔔"]


def setup(tree):

    @tree.command(
        name="slots",
        description="Spin the slot machine and test your luck"
    )
    @app_commands.describe(amount="Bet amount")
    @app_commands.checks.cooldown(rate=1, per=10.0)
    async def slots(interaction: discord.Interaction, amount: int):

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        balance = profile.get("balance", 0)

        if amount <= 0:
            return await interaction.response.send_message(
                "❌ Bet must be higher than 0",
                ephemeral=True
            )

        if amount > balance:
            return await interaction.response.send_message(
                f"❌ Not enough coins. Balance: {balance}",
                ephemeral=True
            )

        # Deduct bet immediately (clean casino logic)
        economy.update_one(
            {
                "guild_id": str(interaction.guild.id),
                "user_id": str(interaction.user.id)
            },
            {"$inc": {"balance": -amount}}
        )

        # Final result
        final = [
            random.choice(slot_symbols),
            random.choice(slot_symbols),
            random.choice(slot_symbols)
        ]

        embed = discord.Embed(
            title="🎰 Slot Machine",
            description="Spinning reels...",
            color=discord.Color.gold()
        )

        embed.add_field(
            name="Reels",
            value="🎰 | 🎰 | 🎰",
            inline=False
        )

        await interaction.response.send_message(embed=embed)
        message = await interaction.original_response()

        # -----------------------
        # 🎰 ANIMATION PHASE
        # -----------------------

        reel1 = ["🎰"] * 6
        reel2 = ["🎰"] * 6
        reel3 = ["🎰"] * 6

        # spin effect (fast shuffle)
        for _ in range(6):

            embed.set_field_at(
                0,
                name="Reels",
                value=f"{random.choice(slot_symbols)} | {random.choice(slot_symbols)} | {random.choice(slot_symbols)}",
                inline=False
            )

            await message.edit(embed=embed)
            await asyncio.sleep(0.12)

        # Reel 1 stops
        for i in range(4):

            embed.set_field_at(
                0,
                name="Reels",
                value=f"{final[0]} | {random.choice(slot_symbols)} | {random.choice(slot_symbols)}",
                inline=False
            )

            await message.edit(embed=embed)
            await asyncio.sleep(0.18)

        # Reel 2 slows
        for i in range(4):

            embed.set_field_at(
                0,
                name="Reels",
                value=f"{final[0]} | {final[1]} | {random.choice(slot_symbols)}",
                inline=False
            )

            await message.edit(embed=embed)
            await asyncio.sleep(0.22)

        # Reel 3 final stop
        for i in range(3):

            embed.set_field_at(
                0,
                name="Reels",
                value=f"{final[0]} | {final[1]} | {final[2]}",
                inline=False
            )

            await message.edit(embed=embed)
            await asyncio.sleep(0.3)

        # -----------------------
        # RESULTS
        # -----------------------

        if final[0] == final[1] == final[2]:

            winnings = min(amount * 250, 100000000000)

            economy.update_one(
                {
                    "guild_id": str(interaction.guild.id),
                    "user_id": str(interaction.user.id)
                },
                {
                    "$inc": {
                        "balance": winnings,
                        "wins": 1,
                        "jackpots": 1
                    }
                }
            )

            embed.add_field(
                name="🎉 JACKPOT!",
                value=f"You won **🪙 {winnings:,} coins**!",
                inline=False
            )

            embed.color = discord.Color.green()

        elif final[0] == final[1] or final[1] == final[2] or final[0] == final[2]:

            winnings = amount * 3

            economy.update_one(
                {
                    "guild_id": str(interaction.guild.id),
                    "user_id": str(interaction.user.id)
                },
                {
                    "$inc": {
                        "balance": winnings,
                        "wins": 1
                    }
                }
            )

            embed.add_field(
                name="✨ Small Win!",
                value=f"You won **🪙 {winnings:,} coins**!",
                inline=False
            )

            embed.color = discord.Color.green()

        else:

            economy.update_one(
                {
                    "guild_id": str(interaction.guild.id),
                    "user_id": str(interaction.user.id)
                },
                {
                    "$inc": {
                        "losses": 1
                    }
                }
            )

            embed.add_field(
                name="❌ Result",
                value=f"You lost **🪙 {amount:,} coins**",
                inline=False
            )

            embed.color = discord.Color.red()

        await message.edit(embed=embed)


    @slots.error
    async def slots_error(interaction: discord.Interaction, error: app_commands.AppCommandError):

        if isinstance(error, app_commands.CommandOnCooldown):
            await interaction.response.send_message(
                f"⏳ You can spin again in {error.retry_after:.2f}s",
                ephemeral=True
            )
        else:
            raise error