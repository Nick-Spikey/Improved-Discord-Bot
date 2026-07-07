import discord
from discord import app_commands

from economy.profile import get_profile
from database.mongo import get_economy


def setup(tree):

    @tree.command(
        name="daily",
        description="Claim your daily reward"
    )
    @app_commands.checks.cooldown(rate=1, per=86400.0)
    async def daily(interaction: discord.Interaction):

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        reward = 5000

        economy.update_one(
            {
                "guild_id": str(interaction.guild.id),
                "user_id": str(interaction.user.id)
            },
            {"$inc": {"balance": reward}}
        )

        embed = discord.Embed(
            title="🎁 Daily Reward Claimed!",
            description=f"You received **🪙 {reward:,} coins**",
            color=discord.Color.green()
        )

        embed.set_thumbnail(
            url=interaction.user.display_avatar.url
        )

        embed.set_footer(
            text="Come back in 24 hours for your next reward!"
        )

        await interaction.response.send_message(embed=embed)


    @daily.error
    async def daily_error(interaction: discord.Interaction, error: app_commands.AppCommandError):

        if isinstance(error, app_commands.CommandOnCooldown):

            seconds = int(error.retry_after)

            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            secs = seconds % 60

            embed = discord.Embed(
                title="⏳ Cooldown Active",
                description=(
                    f"You can claim your daily again in "
                    f"**{hours}h {minutes}m {secs}s**"
                ),
                color=discord.Color.red()
            )

            await interaction.response.send_message(embed=embed, ephemeral=True)

        else:
            raise error