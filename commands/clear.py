import discord
from discord import app_commands
import asyncio


YOUR_ID = 123456789012345678  # only this user can actually execute


def setup(tree):

    def smart_confirm(stage: str):

        if stage == "warn":
            return "⚠️ This will delete ALL channels and roles.\nType YES to continue."

        if stage == "final":
            return "🚨 FINAL STEP\nType DELETE EVERYTHING to proceed."

        return "Unknown step"


    @tree.command(
        name="clear",
        description="Reset server (channels + roles only)"
    )
    async def clear(interaction: discord.Interaction):

        guild = interaction.guild

        # ❌ ONLY BLOCK INITIAL USE FROM NON ADMINS (optional safety)
        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("❌ Admin only.", ephemeral=False)

        # STEP 1
        await interaction.response.send_message(smart_confirm("warn"), ephemeral=False)

        def check(m):
            return m.author.id == interaction.user.id and m.channel.id == interaction.channel.id

        try:
            msg1 = await interaction.client.wait_for("message", timeout=30.0, check=check)
        except:
            return await interaction.followup.send("❌ Cancelled (timeout).", ephemeral=False)

        if msg1.content.lower() != "yes":
            return await interaction.followup.send("❌ Cancelled.", ephemeral=False)

        # STEP 2
        await interaction.followup.send(smart_confirm("final"), ephemeral=False)

        try:
            msg2 = await interaction.client.wait_for("message", timeout=30.0, check=check)
        except:
            return await interaction.followup.send("❌ Cancelled (timeout).", ephemeral=False)

        if msg2.content != "DELETE EVERYTHING":
            return await interaction.followup.send("❌ Cancelled.", ephemeral=False)

        # STEP 3 — NO AUTH YET (everyone can reach here)

        await interaction.followup.send(
            "🔐 Final verification required.\nType your USER ID to proceed:",
            ephemeral=True
        )

        try:
            msg3 = await interaction.client.wait_for("message", timeout=30.0, check=check)
        except:
            return await interaction.followup.send("❌ Cancelled (timeout).", ephemeral=False)

        # 🚨 ONLY REAL PROTECTION IS HERE
        if int(msg3.content) != YOUR_ID:
            return await interaction.followup.send(
                "❌ Invalid user ID. Only the bot owner can execute this.",
                ephemeral=True
            )

        # 🔥 EXECUTION
        await interaction.followup.send("⏳ Clearing server...", ephemeral=False)

        # DELETE CHANNELS
        for channel in list(guild.channels):
            try:
                await channel.delete()
            except:
                pass

        # DELETE ROLES
        for role in list(guild.roles):
            if role.is_default():
                continue
            if role.managed:
                continue
            try:
                await role.delete()
            except:
                pass

        # OPTIONAL RECREATE
        try:
            await guild.create_text_channel("general")
        except:
            pass

        await interaction.followup.send("✅ Server cleared successfully.", ephemeral=False)