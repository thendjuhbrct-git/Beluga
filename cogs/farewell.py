from string import Template

import discord
from discord.ext import commands

from common import get_row


class View(discord.ui.LayoutView):
    def __init__(self, member: discord.Member, title: str, subtitle: str, footer: str) -> None:
        super().__init__()

        container = discord.ui.Container(
            discord.ui.Section(
                discord.ui.TextDisplay(f"### {title}"),
                discord.ui.TextDisplay(subtitle),
                accessory=discord.ui.Thumbnail(media=member.display_avatar.url),
            ),
            discord.ui.Separator(),
            discord.ui.TextDisplay(f'-# {footer}'),
        )

        self.add_item(container)


class Farewell(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        row = await get_row(member.guild.id, 'farewell_messages')

        if not row['enabled']: return
        if row['ignore_bots'] and member.bot: return

        if row['channel_id']:
            channel = member.guild.get_channel(row['channel_id'])
            if not isinstance(channel, discord.TextChannel): return
        else: return

        var = {
            'user_name': member.name,
            'user_global_name': member.global_name,
            'user_display_name': member.display_name,
            'user_nick': member.nick,
            'user_mention': member.mention,
            'user_id': member.id,
            'user_created_at': member.created_at,
            'user_joined_at': member.joined_at,
            'user_avatar_url': member.display_avatar.url,
            'user_roles': ', '.join(role.name for role in member.roles[1:]),

            'server_name': member.guild.name,
            'server_id': member.guild.id,
            'server_description': member.guild.description,
            'server_member_count': member.guild.member_count,
            'server_created_at': member.guild.created_at,
            'server_owner': member.guild.owner.display_name if member.guild.owner else None,
            'server_icon_url': member.guild.icon.url if member.guild.icon else None,
            'server_banner_url': member.guild.banner.url if member.guild.banner else None,
            'server_boost_level': member.guild.premium_tier,
            'server_boost_count': member.guild.premium_subscription_count,
            'server_channel_count': len(member.guild.channels),
            'server_role_count': len(member.guild.roles) - 1,
        }

        await channel.send(view=View(member, Template(row['title']).safe_substitute(var), Template(row['subtitle']).safe_substitute(var), Template(row['footer']).safe_substitute(var)))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Farewell(bot))
