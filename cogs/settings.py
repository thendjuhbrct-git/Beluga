import discord
from discord import app_commands
from discord.ext import commands

from common import set_value, get_row, i18n

class BaseView(discord.ui.LayoutView):
    def __init__(self, *, page: str, lng: str) -> None:
        super().__init__(timeout=None)

        btn = {
            'general': discord.ui.Button(style=(discord.ButtonStyle.primary if page=='general' else discord.ButtonStyle.secondary), label=i18n(lng, 'settings.button.general'), emoji='📂' if page=='general' else '📁', disabled=page=='general'),
            'w&f': discord.ui.Button(style=(discord.ButtonStyle.primary if page=='w&f' else discord.ButtonStyle.secondary), label=i18n(lng, 'settings.button.w&f_msg'), emoji='📂' if page=='w&f' else '📁', disabled=page=='w&f'),
        }

        btn['general'].callback = self.general_view
        btn['w&f'].callback = self.wf_view

        container = discord.ui.Container(
            discord.ui.TextDisplay(f"### ⚙️ {i18n(lng, 'settings.view_title')}"),
            discord.ui.TextDisplay(i18n(lng, 'settings.view_subtitle')),
            discord.ui.ActionRow(*btn.values()),
            discord.ui.Separator(visible=False, spacing=discord.SeparatorSpacing.small),
            discord.ui.Separator(spacing=discord.SeparatorSpacing.large),
            discord.ui.Separator(visible=False, spacing=discord.SeparatorSpacing.small),
            *self.build_content(lng),
            discord.ui.Separator(visible=False, spacing=discord.SeparatorSpacing.small),
            discord.ui.Separator(spacing=discord.SeparatorSpacing.large),
            discord.ui.Separator(visible=False, spacing=discord.SeparatorSpacing.small),
            discord.ui.ActionRow(
                discord.ui.Button(
                    style=discord.ButtonStyle.link,
                    label=i18n(lng, 'settings.source_code'),
                    url='https://github.com/thendjuhbrct-git/Beluga/',
                ),
            ),
        )

        self.add_item(container)

    def build_content(self, lng: str) -> list:
        return [] 

    async def general_view(self, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(view=GeneralSettingsView(interaction.locale.value))

    async def wf_view(self, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(view=WFSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_and_farewell_messages'))) 


class GeneralSettingsView(BaseView):
    def __init__(self, lng: str) -> None:
        super().__init__(page='general', lng=lng)

    def build_content(self, lng: str) -> list:
        self.language_select = discord.ui.Select(
            options=[
                discord.SelectOption(label='Français', value='fr', emoji='🇫🇷', default=(lng == 'fr')),
                discord.SelectOption(label='English', value='en', emoji='🇬🇧', default=(lng == 'en')),
            ],
        )
        self.language_select.callback = self.change_language

        return [
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.view_language')}**"),
            discord.ui.ActionRow(self.language_select),
        ]

    async def change_language(self, interaction: discord.Interaction) -> None:
        new_lng = self.language_select.values[0]
        await set_value(interaction.guild.id, 'general', 'language', new_lng)
        await interaction.response.edit_message(view=GeneralSettingsView(interaction.locale.value))


class WFSettingsView(BaseView):
    def __init__(self, lng: str, row) -> None:
        self.lng = lng
        self.row = row
        super().__init__(page='w&f', lng=lng)

    def build_content(self, lng: str):
        self.w_msg_enable_btn = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['welcome_messages_enabled'] else discord.ButtonStyle.green, label=i18n(lng, 'settings.btn.disable') if self.row['welcome_messages_enabled'] else i18n(lng, 'settings.btn.enable'))
        self.w_msg_enable_btn.callback = self.enable_w_msg
        self.f_msg_enable_btn = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['farewell_messages_enabled'] else discord.ButtonStyle.green, label=i18n(lng, 'settings.btn.disable') if self.row['farewell_messages_enabled'] else i18n(lng, 'settings.btn.enable'))
        self.f_msg_enable_btn.callback = self.enable_f_msg

        self.w_msg_channel_select = discord.ui.ChannelSelect(
            channel_types=[discord.ChannelType.text],
            default_values=[discord.Object(id=self.row['welcome_messages_channel_id'], type=discord.abc.GuildChannel)] if self.row['welcome_messages_channel_id'] else [],
            max_values=1,
            disabled=not self.row['welcome_messages_enabled']
        )
        self.w_msg_channel_select.callback = self.channel_w_msg
        
        self.f_msg_channel_select = discord.ui.ChannelSelect(
            channel_types=[discord.ChannelType.text],
            default_values=[discord.Object(id=self.row['farewell_messages_channel_id'], type=discord.abc.GuildChannel)] if self.row['farewell_messages_channel_id'] else [],
            max_values=1,
            disabled=not self.row['farewell_messages_enabled']
        )
        self.f_msg_channel_select.callback = self.channel_f_msg

        return [
            discord.ui.Section(
               discord.ui.TextDisplay(f"**{i18n(lng, 'settings.view_w_enabled')}**"),
               accessory=self.w_msg_enable_btn
            ),
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.view_w_channel')}**"),
            discord.ui.ActionRow(self.w_msg_channel_select),
            discord.ui.Separator(),
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.view_f_enabled')}**"),
                accessory=self.f_msg_enable_btn
            ),
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.view_f_channel')}**"),
            discord.ui.ActionRow(self.f_msg_channel_select),
        ]

    async def enable_w_msg(self, interaction: discord.Interaction) -> None:
        await set_value(interaction.guild.id, 'welcome_and_farewell_messages', 'welcome_messages_enabled', not (await get_row(interaction.guild.id, 'welcome_and_farewell_messages'))['welcome_messages_enabled'])
        await interaction.response.edit_message(view=WFSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_and_farewell_messages')))

    async def enable_f_msg(self, interaction: discord.Interaction) -> None:
        await set_value(interaction.guild.id, 'welcome_and_farewell_messages', 'farewell_messages_enabled', not (await get_row(interaction.guild.id, 'welcome_and_farewell_messages'))['farewell_messages_enabled'])
        await interaction.response.edit_message(view=WFSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_and_farewell_messages')))

    async def channel_w_msg(self, interaction: discord.Interaction) -> None:
        channel =  self.w_msg_channel_select.values[0]
        await set_value(interaction.guild.id, 'welcome_and_farewell_messages', 'welcome_messages_channel_id', channel.id)
        await interaction.response.edit_message(view=WFSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_and_farewell_messages')))

    async def channel_f_msg(self, interaction: discord.Interaction) -> None:
        channel =  self.f_msg_channel_select.values[0]
        await set_value(interaction.guild.id, 'welcome_and_farewell_messages', 'farewell_messages_channel_id', channel.id)
        await interaction.response.edit_message(view=WFSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_and_farewell_messages')))

class Settings(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name='settings', description='Allows modification of bot settings related to the server')
    @app_commands.guild_only()
    @app_commands.default_permissions(manage_guild=True)
    async def settings(self, interaction: discord.Interaction) -> None:
        row = await get_row(interaction.guild.id, 'general')
        await interaction.response.send_message(view=GeneralSettingsView(interaction.locale.value), ephemeral=True)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Settings(bot))
    