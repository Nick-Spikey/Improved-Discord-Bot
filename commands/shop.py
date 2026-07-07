import discord
from discord import app_commands

from database.mongo import get_economy
from economy.profile import get_profile
from items import fishing_rods, pickaxes


def setup(tree):

    @tree.command(
        name="shop",
        description="Browse and buy items"
    )
    async def shop(interaction: discord.Interaction):

        embed = discord.Embed(
            title="🛒 Welcome to the Shop!",
            description="Select a category below.",
            color=discord.Color.gold()
        )

        await interaction.response.send_message(
            embed=embed,
            view=BuyView(),
            ephemeral=True
        )


# ---------------- UI ---------------- #

class BuyView(discord.ui.View):
    def __init__(self):
        super().__init__()
        self.add_item(ItemCategorySelect())


class ItemCategorySelect(discord.ui.Select):
    def __init__(self):

        options = [
            discord.SelectOption(
                label="Fishing Rods",
                description="Browse fishing rods",
                emoji="🎣"
            ),
            discord.SelectOption(
                label="Pickaxes",
                description="Browse pickaxes",
                emoji="⛏️"
            )
        ]

        super().__init__(
            placeholder="Select a category",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):

        category = self.values[0]

        items = fishing_rods if category == "Fishing Rods" else pickaxes

        embed = discord.Embed(
            title=f"🛍️ {category}",
            color=discord.Color.blue() if category == "Fishing Rods" else discord.Color.green()
        )

        for item in items:
            embed.add_field(
                name=item["name"],
                value=(
                    f"💰 Price: {item['price']:,}\n"
                    f"📜 {item['description']}\n"
                    f"⚡ Multiplier: {item['multiplier']:.2f}"
                ),
                inline=False
            )

        await interaction.response.edit_message(
            embed=embed,
            view=ItemSelect(items)
        )


class ItemSelect(discord.ui.View):
    def __init__(self, items):
        super().__init__()
        self.add_item(ItemDropdown(items))


class ItemDropdown(discord.ui.Select):

    def __init__(self, items):

        self.items = items

        options = [
            discord.SelectOption(
                label=item["name"],
                description=f"{item['description']} - {item['price']:,} coins",
                value=item["name"]
            )
            for item in items
        ]

        super().__init__(
            placeholder="Select an item to buy",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):

        economy = get_economy()

        profile = get_profile(
            interaction.guild.id,
            interaction.user.id
        )

        selected_item_name = self.values[0]

        selected_item = next(
            item for item in self.items
            if item["name"] == selected_item_name
        )

        price = selected_item["price"]

        balance = profile.get("balance", 0)

        # Check funds
        if balance < price:
            return await interaction.response.send_message(
                "❌ You don't have enough coins.",
                ephemeral=True
            )

        # Deduct money + (future: add inventory)
        economy.update_one(
            {
                "guild_id": str(interaction.guild.id),
                "user_id": str(interaction.user.id)
            },
            {
                "$inc": {"balance": -price},
                "$set": {f"inventory.{selected_item_name}": 1}
            }
        )

        await interaction.response.send_message(
            f"✅ You bought **{selected_item['name']}** for 🪙 {price:,}",
            ephemeral=True
        )