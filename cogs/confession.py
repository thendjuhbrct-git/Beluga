import discord
from discord import app_commands
from discord.ext import commands

from common import get_row, i18n


class Modal(discord.ui.Modal):
    def __init__(self, lng: str) -> None:
        super().__init__(title=i18n(lng, 'confession.modal.title'))

        self.text_input = discord.ui.TextInput(
            style=discord.TextStyle.paragraph,
            max_length=2000,
        )
        self.add_item(discord.ui.Label(text=i18n(lng, 'confession.modal.label'), component=self.text_input))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        
        row = await get_row(interaction.guild.id, 'confession')

        if row['channel_id']:
            channel = interaction.guild.get_channel(row['channel_id'])
            if not isinstance(channel, discord.TextChannel):
                await interaction.response.send_message(i18n(interaction.locale.value, 'confession.error.no_channel'))
                return
        else:
            await interaction.response.send_message(i18n(interaction.locale.value, 'confession.error.no_channel'))
            return

        await channel.send(view=View(self.text_input.value, (await get_row(interaction.guild.id, 'general'))['language']), allowed_mentions=discord.AllowedMentions.none())
        await interaction.response.send_message(i18n(interaction.locale.value, 'confession.success.sent'), ephemeral=True)


class View(discord.ui.LayoutView):
    def __init__(self, confession: str, lng: str) -> None:
        super().__init__()

        confession = discord.utils.escape_markdown(confession)
        confession = confession.replace('\n', '\n> ')

        container = discord.ui.Container(
            discord.ui.TextDisplay(f"### {i18n(lng, 'confession.message.title')}"),
            discord.ui.Separator(),
            discord.ui.TextDisplay(f"> {confession}"),
        )

        self.add_item(container)


class Confession(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name='confess', description='Allows you to send an anonymous confession message in a predefined channel.')
    @app_commands.guild_only()
    async def ping(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return

        row = await get_row(interaction.guild.id, 'confession')
        lng = (await get_row(interaction.guild.id, 'general'))['language']
        if not row['enabled']: 
            await interaction.response.send_message(i18n(interaction.locale.value, 'confession.error.disabled'))
            return

        await interaction.response.send_modal(Modal(interaction.locale.value))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Confession(bot))
