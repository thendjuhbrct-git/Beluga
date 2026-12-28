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
    def __init__(self, role: discord.Role | None, guild_name: str, lng: str) -> None:
        super().__init__()

        container = discord.ui.Container(
            discord.ui.TextDisplay(f"### {i18n(lng, 'partnership.message.title')}"),
            *([discord.ui.TextDisplay(f'> {role.mention}')] if role else []),
            discord.ui.Separator(),
            discord.ui.TextDisplay(f"-# {i18n(lng, 'partnership.message.text', server=discord.utils.escape_markdown(guild_name))}"),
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

        if not row['enabled']: return

        if row['channel_id']:
            channel = message.guild.get_channel(row['channel_id'])
            if not isinstance(channel, discord.TextChannel): return
        else: return

        if channel.id != message.channel.id: return

        role = message.guild.get_role(row['ping_role_id'])

        lnks = INVITE_PATTERN.findall(message.content)
        if not lnks: return

        try:
            invite = await self.bot.fetch_invite(lnks[0])
        except discord.NotFound:
            return

        guild = invite.guild
        if not isinstance(guild, (discord.Guild, discord.PartialInviteGuild)): return

        await message.reply(view=View(role, guild.name, lng), allowed_mentions=discord.AllowedMentions(users=False, roles=True, everyone=False))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Partnership(bot))
