import discord
from discord import app_commands
import datetime

def setup(tree):

    @tree.command(
        name="serverinfo",
        description="Shows full detailed server information"
    )
    async def serverinfo(interaction: discord.Interaction):

        guild = interaction.guild

        owner = guild.owner
        if owner is None:
            owner = guild.get_member(guild.owner_id)
        if owner is None:
            owner = f"Owner ID: {guild.owner_id}"

        created = guild.created_at.strftime("%d %b %Y %H:%M UTC")

        text_channels = len(guild.text_channels)
        voice_channels = len(guild.voice_channels)
        stage_channels = len(guild.stage_channels)
        forum_channels = len(guild.forum_channels) if hasattr(guild, "forum_channels") else 0
        categories = len(guild.categories)

        roles = len(guild.roles)
        emojis = len(guild.emojis)
        stickers = len(guild.stickers)

        boosts = guild.premium_subscription_count or 0
        boost_level = guild.premium_tier

        verification = str(guild.verification_level).title()
        mfa = "Enabled" if guild.mfa_level > 0 else "Disabled"

        afk_channel = guild.afk_channel.name if guild.afk_channel else "None"
        system_channel = guild.system_channel.name if guild.system_channel else "None"
        rules_channel = guild.rules_channel.name if guild.rules_channel else "None"
        public_updates = guild.public_updates_channel.name if guild.public_updates_channel else "None"

        features = ", ".join(guild.features) if guild.features else "None"
        vanity = guild.vanity_url_code or "None"
        description = guild.description or "No description"

        # ✅ FIXED MEMBER HANDLING (safe + works with intents)
        members = list(guild.members)

        if not members:
            members = [m async for m in guild.fetch_members(limit=None)]

        total = len(members)
        bots = sum(1 for m in members if m.bot)
        humans = total - bots

        # ✅ PRESENCE STATS (requires presences intent)
        online = sum(1 for m in members if str(m.status) == "online")
        idle = sum(1 for m in members if str(m.status) == "idle")
        dnd = sum(1 for m in members if str(m.status) == "dnd")
        offline = sum(1 for m in members if str(m.status) == "offline")

        embed = discord.Embed(
            title=f"📊 Server Dashboard - {guild.name}",
            description=description,
            color=discord.Color.blurple(),
            timestamp=datetime.datetime.utcnow()
        )

        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)

        if guild.banner:
            embed.set_image(url=guild.banner.url)

        embed.add_field(
            name="🧠 Core Info",
            value=(
                f"**ID:** {guild.id}\n"
                f"**Owner:** {owner}\n"
                f"**Created:** {created}\n"
                f"**Vanity:** {vanity}"
            ),
            inline=False
        )

        embed.add_field(
            name="👥 Members",
            value=(
                f"**Total:** {total}\n"
                f"**Humans:** {humans}\n"
                f"**Bots:** {bots}\n\n"
                f"🟢 Online: {online}\n"
                f"🌙 Idle: {idle}\n"
                f"⛔ DND: {dnd}\n"
                f"⚫ Offline: {offline}"
            ),
            inline=False
        )

        embed.add_field(
            name="💬 Channels",
            value=(
                f"**Text:** {text_channels}\n"
                f"**Voice:** {voice_channels}\n"
                f"**Stage:** {stage_channels}\n"
                f"**Forum:** {forum_channels}\n"
                f"**Categories:** {categories}"
            ),
            inline=True
        )

        embed.add_field(
            name="🎭 Community",
            value=(
                f"**Roles:** {roles}\n"
                f"**Emojis:** {emojis}\n"
                f"**Stickers:** {stickers}\n"
                f"**Boost Level:** {boost_level} ({boosts} boosts)"
            ),
            inline=True
        )

        embed.add_field(
            name="🛡 Security",
            value=(
                f"**Verification:** {verification}\n"
                f"**2FA Admins:** {mfa}\n"
                f"**Features:** {features}"
            ),
            inline=False
        )

        embed.add_field(
            name="🔔 System Channels",
            value=(
                f"**System:** {system_channel}\n"
                f"**Rules:** {rules_channel}\n"
                f"**Updates:** {public_updates}\n"
                f"**AFK:** {afk_channel}"
            ),
            inline=False
        )

        await interaction.response.send_message(embed=embed)