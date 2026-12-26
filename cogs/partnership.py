import re

import discord
from discord.ext import commands

from common import get_row, i18n

INVITE_PATTERN = re.compile(
    r'(?<![\w./-])(?:https?://)?(?:www\.)?'
    r'(?:discord\.gg|(?:(?:ptb|canary)\.)?discord(?:app)?\.com/invite)'
    r'/[a-z0-9-]+',
    re.IGNORECASE,
)

class View(discord.ui.LayoutView):
    def __init__(self, role: discord.Role | None, link: str, lng: str) -> None:
        super().__init__()

        container = discord.ui.Container(
            discord.ui.TextDisplay(f"### {i18n(lng, 'partnership.view_title')}"),
            *([discord.ui.TextDisplay(f'> {role.mention}')] if role else []),
            discord.ui.Separator(),
            discord.ui.ActionRow(
                discord.ui.Button(
                    style=discord.ButtonStyle.link,
                    label=i18n(lng, 'partnership.guild_link'),
                    url=link,
                )
            )
        )

        self.add_item(container)

class Partnership(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if (message.guild is None) or message.author.bot: return

        lng = (await get_row(message.guild.id, 'general'))['language']
        row = await get_row(message.guild.id, 'partnership')

        lnks = INVITE_PATTERN.findall(message.content)
        if not lnks: return

        lnk = lnks[0]
        if not lnk.lower().startswith('http'):
            lnk = f'https://{lnk}'

        if not row['enabled']: return

        if row['channel_id']:
            channel = message.guild.get_channel(row['channel_id'])
            if not isinstance(channel, discord.TextChannel): return
        else: return

        role = message.guild.get_role(row['ping_role_id'])
        
        await message.reply(view=View(role, lnk, lng), allowed_mentions=discord.AllowedMentions(users=False, roles=True, everyone=False))

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Partnership(bot))
