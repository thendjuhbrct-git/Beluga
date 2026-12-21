import discord
from discord import app_commands
from discord.ext import commands

from common import set_value, get_row, i18n

class GeneralSettingsView(discord.ui.LayoutView):
    def __init__(self, lng: str):
        super().__init__(timeout=None)

        general_btn = discord.ui.Button(style=discord.ButtonStyle.primary, label=i18n(lng, 'settings.button.general'), emoji='📂', disabled=True)

        self.language_select = discord.ui.Select(
            options=[
                discord.SelectOption(label='Français', value='fr', emoji='🇫🇷', default=(lng == 'fr')),
                discord.SelectOption(label='English', value='en', emoji='🇬🇧', default=(lng == 'en')),
            ],
        )
        self.language_select.callback = self.lng

        container = discord.ui.Container(
            discord.ui.TextDisplay(content=f"### ⚙️ {i18n(lng, 'settings.view_title')}"),
            discord.ui.TextDisplay(content=f"{i18n(lng, 'settings.view_subtitle')}"),
            discord.ui.ActionRow(general_btn),
            discord.ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
            discord.ui.TextDisplay(content=f'**{i18n(lng, 'settings.view_language')}**'),
            discord.ui.ActionRow(self.language_select),
            discord.ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
            discord.ui.ActionRow(
                discord.ui.Button(
                    style=discord.ButtonStyle.link,
                    label='Github',
                    emoji='🐙',
                    url='https://github.com/thendjuhbrct-git/Beluga/'
                ),
            ),
        )

        self.add_item(container)

    async def lng(self, interaction: discord.Interaction) -> None:
        lng = self.language_select.values[0]
        await set_value(interaction.guild.id, 'general', 'language', lng)
        await interaction.response.edit_message(view=GeneralSettingsView(interaction.locale.value))


class Settings(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name='settings', description='Allows modification of bot settings related to the server')
    @app_commands.guild_only()
    @app_commands.default_permissions(manage_guild=True)
    async def settings(self, interaction: discord.Interaction) -> None:
        row = await get_row(interaction.guild.id, 'general')
        await interaction.response.send_message(view=GeneralSettingsView(row['language']), ephemeral=True)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Settings(bot))
    