import discord
from discord.ext import commands

from common import get_row, i18n

class WelcomeView(discord.ui.LayoutView):
    def __init__(self, member: discord.Member, lng: str) -> None:
        super().__init__()

        container = discord.ui.Container(
            discord.ui.Section(
                discord.ui.TextDisplay(content=f"### {i18n(lng, 'welcome.view_title')}"),
                discord.ui.TextDisplay(content=i18n(lng, 'welcome.view_subtitle', mention=member.mention)),
                accessory=discord.ui.Thumbnail(media=member.display_avatar.url),
            ),
            discord.ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
            discord.ui.TextDisplay(content=f"-# {i18n(lng, 'welcome.view_footer', member_count=member.guild.member_count)}"),
        )

        self.add_item(container)


class FarewellView(discord.ui.LayoutView):
    def __init__(self, member: discord.Member, lng: str) -> None:
            super().__init__()
    
            container = discord.ui.Container(
                discord.ui.Section(
                    discord.ui.TextDisplay(content=f"### {i18n(lng, 'farewell.view_title')}"),
                    discord.ui.TextDisplay(content=i18n(lng, 'farewell.view_subtitle', mention=member.display_name)),
                    accessory=discord.ui.Thumbnail(media=member.display_avatar.url),
                ),
                discord.ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                discord.ui.TextDisplay(content=f"-# {i18n(lng, 'farewell.view_footer', member_count=member.guild.member_count)}"),
            )
    
            self.add_item(container)


class Messages(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        row = await get_row(member.guild.id, 'welcome_and_farewell_messages')
        language = (await get_row(member.guild.id, 'general'))['language']
        
        if not row['welcome_messages_enabled']: return
        if row['ignore_bots'] and member.bot: return

        channel_id = row['welcome_messages_channel_id']
        if channel_id:
            channel = self.bot.get_channel(channel_id)
            if channel is None: return
        else: return

        await channel.send(view=WelcomeView(member, language), silent=True)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        row = await get_row(member.guild.id, 'welcome_and_farewell_messages')
        language = (await get_row(member.guild.id, 'general'))['language']
        
        if not row['farewell_messages_enabled']: return
        if row['ignore_bots'] and member.bot: return

        channel_id = row['farewell_messages_channel_id']
        if channel_id:
            channel = self.bot.get_channel(channel_id)
            if channel is None: return
        else: return

        await channel.send(view=FarewellView(member, language), silent=True)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Messages(bot))