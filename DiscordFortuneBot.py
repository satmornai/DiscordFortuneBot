
import os
import discord
import random
from discord.ext import commands


# Import the tarot drawing engine
from data.tarot_engine import draw_tarot_cards


intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


@bot.event
async def setup_hook():

    # Original server
    guild_ids = [
        1383053668399583334,
        1387308802575171644
    ]

    # Sync commands to both servers
    for guild_id in guild_ids:

        guild = discord.Object(id=guild_id)

        bot.tree.copy_global_to(guild=guild)

        synced = await bot.tree.sync(guild=guild)

        print(f"Guild synced: {guild_id}")

        for command in synced:
            print(f"Registered command: /{command.name}")
            print(f"Command ID: {command.id}")

    # Clear old global commands
    bot.tree.clear_commands(guild=None)

    await bot.tree.sync()

    print("Old global commands cleared!")

    # Then clear old global commands
    bot.tree.clear_commands(guild=None)
    
    await bot.tree.sync()

    print("Old global commands cleared!")


@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    print("Fortune Oracle is ready!")


# Original hello command
@bot.tree.command(
    name="hello",
    description="Say hello to Fortune Oracle"
)
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(
        "Hello! Fortune Oracle is ready!"
    )


    
# Tarot number selection menu

class TarotNumberSelect(discord.ui.Select):

    def __init__(self):
        options = [
            discord.SelectOption(
                label=f"抽 {number} 張",
                value=str(number)
            )
            for number in range(1, 11)
        ]

        super().__init__(
            placeholder="請選擇抽牌數量",
            options=options,
            min_values=1,
            max_values=1
        )

    async def callback(self, interaction: discord.Interaction):

        # Get selected number
        number = int(self.values[0])

        # Draw tarot cards
        results = draw_tarot_cards(number)

        # Create result embed
        embed = discord.Embed(
            title="\u5854\u7f85\u5360\u535c",
            description=f"\u672c\u6b21\u62bd\u53d6 {number} \u5f35\u724c",
            color=discord.Color.purple()
        )

        # Display cards
        for index, card in enumerate(results, start=1):

            field_name = f"{index}. {card['name']}"

            field_value = (
                "\u724c\u9762\uff1a" + card["position"]
                + "\n"
                + "\u724c\u7fa9\uff1a" + card["meaning"]
            )

            embed.add_field(
                name=field_name,
                value=field_value,
                inline=False
            )

        embed.set_footer(text="Fortune Oracle")

        # 建立可複製的純文字結果
        copy_text = "\n".join(
            f"{card['name']}{card['position']}"
            for card in results
        )

        # 將抽牌選單替換成結果及複製按鈕
        await interaction.response.edit_message(
            content=None,
            embed=embed,
            view=TarotResultView(
                interaction.user.id,
                copy_text
            )
        )


# Tarot selection view

class TarotNumberView(discord.ui.View):

    def __init__(self, user_id):
        super().__init__(timeout=120)
        self.user_id = user_id
        self.add_item(TarotNumberSelect())

    async def interaction_check(self, interaction):

        if interaction.user.id != self.user_id:

            await interaction.response.send_message(
                "\u9019\u4e0d\u662f\u4f60\u7684\u5360\u535c\u9078\u55ae\u3002",
                ephemeral=True
            )

            return False

        return True


    # Tarot result view with copy button

class TarotResultView(discord.ui.View):

    def __init__(self, user_id, copy_text):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.copy_text = copy_text

    @discord.ui.button(
        label="取得可複製結果",
        style=discord.ButtonStyle.secondary,
        emoji="📋"
    )
    async def copy_result(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        await interaction.response.send_message(
            content=self.copy_text,
            ephemeral=True
        )

    async def interaction_check(
        self,
        interaction: discord.Interaction
    ):

        if interaction.user.id != self.user_id:

            await interaction.response.send_message(
                "這不是你的占卜結果。",
                ephemeral=True
            )

            return False

        return True

# Tarot slash command

@bot.tree.command(
    name="tarot",
    description="\u9078\u64c7\u6578\u91cf\u4e26\u62bd\u53d6\u5854\u7f85\u724c"
)
async def tarot(interaction: discord.Interaction):

    view = TarotNumberView(interaction.user.id)

    await interaction.response.send_message(
        content="\u8acb\u9078\u64c7\u62bd\u724c\u6578\u91cf\uff1a",
        view=view
    )


    
# Eight-level fortune system
fortune_levels = [
    "\u5927\u5409",
    "\u4e2d\u5409",
    "\u5c0f\u5409",
    "\u5409",
    "\u672b\u5409",
    "\u5e73",
    "\u5c0f\u51f6",
    "\u5927\u51f6"
]


# Fortune command
@bot.tree.command(
    name="fortune",
    description="\u5b8c\u5168\u96a8\u6a5f\u62bd\u53d6\u4eca\u65e5\u516b\u7d1a\u904b\u52e2"
)
async def fortune(interaction: discord.Interaction):

    # Randomly select one fortune level
    result = random.choice(fortune_levels)

    # Create Discord embed
    embed = discord.Embed(
        title="\u4eca\u65e5\u904b\u52e2",
        description=f"\u4f60\u4eca\u5929\u7684\u904b\u52e2\u662f\uff1a**{result}**",
        color=discord.Color.gold()
    )

    embed.set_footer(
        text="Fortune Oracle"
    )

    await interaction.response.send_message(
        embed=embed
    )

    

# Single jiao command
@bot.tree.command(
    name="擲筊",
    description="隨機擲筊一次"
)
async def jiao(interaction: discord.Interaction):

    result = draw_jiao()

    embed = discord.Embed(
        title="擲筊結果",
        description=f"你擲出了：**{result}**",
        color=discord.Color.gold()
    )

    embed.set_footer(
        text="Fortune Oracle"
    )

    await interaction.response.send_message(
        embed=embed
    )

    
# Three consecutive jiao command
@bot.tree.command(
    name="擲筊三次",
    description="連續擲筊三次並統計結果"
)
async def jiao_three(interaction: discord.Interaction):

    # Draw three times independently
    results = [
        draw_jiao(),
        draw_jiao(),
        draw_jiao()
    ]

    # Count each result
    counts = {
        "聖筊": results.count("聖筊"),
        "笑筊": results.count("笑筊"),
        "陰筊": results.count("陰筊"),
        "立筊": results.count("立筊")
    }

    # Format three results
    result_text = "\n".join(
        f"第{i + 1}次：**{result}**"
        for i, result in enumerate(results)
    )

    # Format statistics
    count_text = "\n".join(
        f"{name}：{count} 次"
        for name, count in counts.items()
    )

    embed = discord.Embed(
        title="連續擲筊三次",
        description=(
            f"{result_text}\n\n"
            f"**結果統計**\n{count_text}"
        ),
        color=discord.Color.gold()
    )

    embed.set_footer(
        text="Fortune Oracle"
    )

    await interaction.response.send_message(
        embed=embed
    )

    
@bot.tree.command(
    name="shuffle",
    description="將你提供的選項隨機排列"
)
async def shuffle_options(
    interaction: discord.Interaction,
    options: str
):
    # 支援中文逗號、頓號及英文逗號
    normalized = options.replace("，", ",").replace("、", ",")

    # 分割選項並清除前後空白
    items = [
        item.strip()
        for item in normalized.split(",")
        if item.strip()
    ]

    # 檢查選項數量
    if len(items) < 2:
        await interaction.response.send_message(
            "請至少提供 2 個選項！",
            ephemeral=True
        )
        return

    if len(items) > 20:
        await interaction.response.send_message(
            "最多只能提供 20 個選項！",
            ephemeral=True
        )
        return

    # 隨機排列
    random.shuffle(items)

    # 建立回覆內容
    result = "\n".join(
        f"**{index + 1}.** {item}"
        for index, item in enumerate(items)
    )

    embed = discord.Embed(
        title="🎲 Fortune Oracle｜隨機排序",
        description=result,
        color=discord.Color.gold()
    )

    embed.set_footer(text="Fortune Oracle")

    await interaction.response.send_message(embed=embed)

    
@bot.tree.command(
    name="pick",
    description="從你提供的選項中隨機抽出一個"
)
async def pick_option(
    interaction: discord.Interaction,
    options: str
):
    # 支援中文逗號、頓號及英文逗號
    normalized = options.replace("，", ",").replace("、", ",")

    # 分割選項並清除前後空白
    items = [
        item.strip()
        for item in normalized.split(",")
        if item.strip()
    ]

    # 檢查選項數量
    if len(items) < 2:
        await interaction.response.send_message(
            "請至少提供 2 個選項！",
            ephemeral=True
        )
        return

    if len(items) > 20:
        await interaction.response.send_message(
            "最多只能提供 20 個選項！",
            ephemeral=True
        )
        return

    # 隨機抽出一個選項
    result = random.choice(items)

    # 建立回覆
    embed = discord.Embed(
        title="🎲 Fortune Oracle｜命運選擇",
        description=f"抽選結果：\n\n# {result}",
        color=discord.Color.gold()
    )

    embed.set_footer(
        text=f"本次從 {len(items)} 個選項中隨機抽出 1 個"
    )

    await interaction.response.send_message(embed=embed)


    
@bot.tree.command(
    name="luckdraw",
    description="為每個選項隨機抽取一種九級吉凶運勢"
)
async def luck_draw(
    interaction: discord.Interaction,
    options: str
):
    # 支援中文逗號、頓號及英文逗號
    normalized = options.replace("，", ",").replace("、", ",")

    # 分割選項並清除前後空白
    items = [
        item.strip()
        for item in normalized.split(",")
        if item.strip()
    ]

    # 檢查選項數量
    if len(items) < 1:
        await interaction.response.send_message(
            "請至少提供 1 個選項！",
            ephemeral=True
        )
        return

    if len(items) > 20:
        await interaction.response.send_message(
            "最多只能提供 20 個選項！",
            ephemeral=True
        )
        return

    # 九級普通運勢
    fortune_levels = [
        "大吉",
        "中吉",
        "小吉",
        "吉",
        "末吉",
        "平",
        "小凶",
        "大凶",
        "超兇"
    ]

    # 三種特殊運勢
    special_levels = [
        "不要知道比較好",
        "這我一定吉",
        "凶到愛因斯坦覺得沒救"
    ]

    # 建立加權抽籤池
    # 特殊結果各 1%
    # 普通結果各 97/9 %
    weighted_levels = (
        [(level, 9) for level in special_levels]
        + [(level, 97) for level in fortune_levels]
    )

    # 為每個選項獨立抽取結果
    results = [
        (
            item,
            random.choices(
                [level for level, weight in weighted_levels],
                weights=[weight for level, weight in weighted_levels],
                k=1
            )[0]
        )
        for item in items
    ]


    # 建立結果文字
    result_text = "\n".join(
        f"**{item}**　→　{fortune}"
        for item, fortune in results
    )

    embed = discord.Embed(
        title="✨ Fortune Oracle｜吉凶占卜",
        description=result_text,
        color=discord.Color.gold()
    )

    embed.set_footer(
        text=f"共抽取 {len(items)} 個選項｜特殊運勢各 1%｜普通運勢各約 10.7778%"
    )

    await interaction.response.send_message(embed=embed)



import random


def draw_jiao():
    """隨機擲筊，回傳一種結果。"""

    results = [
        "聖筊",
        "笑筊",
        "陰筊",
        "立筊"
    ]

    weights = [
        499750,
        249625,
        249625,
        1000
    ]

    return random.choices(
        results,
        weights=weights,
        k=1
    )[0]



# Read Discord token
token = os.getenv("DISCORD_TOKEN")

if not token:
    raise RuntimeError("DISCORD_TOKEN not found.")

bot.run(token)
