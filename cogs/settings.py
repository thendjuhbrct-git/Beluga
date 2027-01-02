from collections.abc import Callable

import discord
from discord import app_commands
from discord.ext import commands

from common import set_value, get_row, i18n


class TextModal(discord.ui.Modal):
    def __init__(self, *, lng: str, table: str, field: str, current: str | None, max_length: int, view_class: Callable[..., discord.ui.LayoutView]) -> None:
        super().__init__(title=i18n(lng, f'settings.{table}.{field}.modal_title'))
        self.table = table
        self.field = field
        self.view_class = view_class

        self.text_input = discord.ui.TextInput(
            style=discord.TextStyle.paragraph,
            default=current,
            max_length=max_length,
        )
        self.add_item(discord.ui.Label(text=i18n(lng, f'settings.{table}.{field}.modal_label'), component=self.text_input))

    async def on_submit(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await set_value(interaction.guild.id, self.table, self.field, self.text_input.value)

        row = await get_row(interaction.guild.id, self.table)
        await interaction.response.edit_message(view=self.view_class(interaction.locale.value, row))


class BaseView(discord.ui.LayoutView):
    def __init__(self, *, page: str, lng: str) -> None:
        super().__init__(timeout=None)

        btn1 = {
            'general': discord.ui.Button(style=(discord.ButtonStyle.primary if page=='general' else discord.ButtonStyle.secondary), label=i18n(lng, 'settings.nav.general'), emoji='📂' if page=='general' else '📁', disabled=page=='general'),
            'welcome_messages': discord.ui.Button(style=(discord.ButtonStyle.primary if page=='welcome_messages' else discord.ButtonStyle.secondary), label=i18n(lng, 'settings.nav.welcome_messages'), emoji='📂' if page=='welcome_messages' else '📁', disabled=page=='welcome_messages'),
            'farewell_messages': discord.ui.Button(style=(discord.ButtonStyle.primary if page=='farewell_messages' else discord.ButtonStyle.secondary), label=i18n(lng, 'settings.nav.farewell_messages'), emoji='📂' if page=='farewell_messages' else '📁', disabled=page=='farewell_messages'),
        }

        btn2 = {
            'partnership': discord.ui.Button(style=(discord.ButtonStyle.primary if page=='partnership' else discord.ButtonStyle.secondary), label=i18n(lng, 'settings.nav.partnership'), emoji='📂' if page=='partnership' else '📁', disabled=page=='partnership'),
            'confession': discord.ui.Button(style=(discord.ButtonStyle.primary if page=='confession' else discord.ButtonStyle.secondary), label=i18n(lng, 'settings.nav.confession'), emoji='📂' if page=='confession' else '📁', disabled=page=='confession'),
            'counting': discord.ui.Button(style=(discord.ButtonStyle.primary if page=='counting' else discord.ButtonStyle.secondary), label=i18n(lng, 'settings.nav.counting'), emoji='📂' if page=='counting' else '📁', disabled=page=='counting'),
        }

        btn1['general'].callback = self.general_settings
        btn1['welcome_messages'].callback = self.welcome_settings
        btn1['farewell_messages'].callback = self.farewell_settings
        btn2['partnership'].callback = self.partnership_settings
        btn2['confession'].callback = self.confession_settings
        btn2['counting'].callback = self.counting_settings

        container = discord.ui.Container(
            discord.ui.TextDisplay(f"### {i18n(lng, 'settings.header.title')}"),
            discord.ui.TextDisplay(i18n(lng, 'settings.header.subtitle')),
            discord.ui.ActionRow(*btn1.values()),
            discord.ui.ActionRow(*btn2.values()),
            discord.ui.Separator(),
            *self.build_content(lng),
            discord.ui.Separator(),
            discord.ui.ActionRow(
                discord.ui.Button(
                    style=discord.ButtonStyle.link,
                    label=i18n(lng, 'settings.footer.source_code'),
                    url='https://github.com/thendjuhbrct-git/Beluga',
                ),
            ),
        )

        self.add_item(container)

    def build_content(self, lng: str) -> list:
        return []

    async def general_settings(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.edit_message(view=GeneralSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'general')))

    async def welcome_settings(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.edit_message(view=WelcomeMessagesSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_messages')))

    async def farewell_settings(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.edit_message(view=FarewellMessagesSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'farewell_messages')))

    async def partnership_settings(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.edit_message(view=PartnershipSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'partnership')))

    async def confession_settings(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.edit_message(view=ConfessionSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'confession')))

    async def counting_settings(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.edit_message(view=CountingSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'counting')))

class GeneralSettingsView(BaseView):
    def __init__(self, lng: str, row) -> None:
        self.lng = lng
        self.row = row
        super().__init__(page='general', lng=lng)

    def build_content(self, lng: str) -> list:
        self.language_select = discord.ui.Select(
            options=[
                discord.SelectOption(label=i18n(lng, 'settings.general.language.option.en'), value='en', emoji='🇬🇧', default=(self.row['language'] == 'en')),
                discord.SelectOption(label=i18n(lng, 'settings.general.language.option.fr'), value='fr', emoji='🇫🇷', default=(self.row['language'] == 'fr')),
                discord.SelectOption(label=i18n(lng, 'settings.general.language.option.es'), value='es', emoji='🇪🇸', default=(self.row['language'] == 'es')),
                discord.SelectOption(label=i18n(lng, 'settings.general.language.option.de'), value='de', emoji='🇩🇪', default=(self.row['language'] == 'de')),
            ],
        )
        self.language_select.callback = self.change_language

        return [
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.general.language.label')}**"),
            discord.ui.ActionRow(self.language_select),
        ]

    async def change_language(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return 
        new_lng = self.language_select.values[0]
        await set_value(interaction.guild.id, 'general', 'language', new_lng)
        await interaction.response.edit_message(view=GeneralSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'general')))


class WelcomeMessagesSettingsView(BaseView):
    def __init__(self, lng: str, row) -> None:
        self.lng = lng
        self.row = row
        super().__init__(page='welcome_messages', lng=lng)

    def build_content(self, lng: str) -> list:
        self.enable_button = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['enabled'] else discord.ButtonStyle.green, label=i18n(lng, 'common.button.disable') if self.row['enabled'] else i18n(lng, 'common.button.enable'))
        self.enable_button.callback = self.enable

        self.channel_select = discord.ui.ChannelSelect(
            channel_types=[discord.ChannelType.text],
            default_values=[discord.Object(id=self.row['channel_id'], type=discord.abc.GuildChannel)] if self.row['channel_id'] else [],
            max_values=1,
            disabled=not self.row['enabled']
        )
        self.channel_select.callback = self.change_channel

        self.ignore_bots_button = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['ignore_bots'] else discord.ButtonStyle.green, label=i18n(lng, 'common.button.disable') if self.row['ignore_bots'] else i18n(lng, 'common.button.enable'))
        self.ignore_bots_button.callback = self.ignore_bots

        self.edit_title_button = discord.ui.Button(style=discord.ButtonStyle.secondary, label=i18n(lng, 'common.button.edit'), disabled=not self.row['enabled'])
        self.edit_title_button.callback = self.change_title

        self.edit_subtitle_button = discord.ui.Button(style=discord.ButtonStyle.secondary, label=i18n(lng, 'common.button.edit'), disabled=not self.row['enabled'])
        self.edit_subtitle_button.callback = self.change_subtitle

        self.edit_footer_button = discord.ui.Button(style=discord.ButtonStyle.secondary, label=i18n(lng, 'common.button.edit'), disabled=not self.row['enabled'])
        self.edit_footer_button.callback = self.change_footer

        self.title = str(self.row['title']).replace('\n', '\n> ')
        self.subtitle = str(self.row['subtitle']).replace('\n', '\n> ')
        self.footer = str(self.row['footer']).replace('\n', '\n> ')
        
        return [
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.welcome_messages.enabled.label')}**"),
                accessory=self.enable_button
            ),
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.welcome_messages.channel.label')}**"),
            discord.ui.ActionRow(self.channel_select),
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.welcome_messages.title.label')}**"),
                discord.ui.TextDisplay(f'> {self.title}'),
                accessory=self.edit_title_button
            ),
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.welcome_messages.subtitle.label')}**"),
                discord.ui.TextDisplay(f'> {self.subtitle}'),
                accessory=self.edit_subtitle_button
            ),
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.welcome_messages.footer.label')}**"),
                discord.ui.TextDisplay(f'> {self.footer}'),
                accessory=self.edit_footer_button
            ),
        ]

    async def enable(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await set_value(interaction.guild.id, 'welcome_messages', 'enabled', not (await get_row(interaction.guild.id, 'welcome_messages'))['enabled'])
        await interaction.response.edit_message(view=WelcomeMessagesSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_messages')))

    async def ignore_bots(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await set_value(interaction.guild.id, 'welcome_messages', 'ignore_bots', not (await get_row(interaction.guild.id, 'welcome_messages'))['ignore_bots'])
        await interaction.response.edit_message(view=WelcomeMessagesSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_messages')))

    async def change_channel(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        channel =  self.channel_select.values[0]
        await set_value(interaction.guild.id, 'welcome_messages', 'channel_id', channel.id)
        await interaction.response.edit_message(view=WelcomeMessagesSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'welcome_messages')))


    async def change_title(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.send_modal(TextModal(
            lng=self.lng,
            table='welcome_messages',
            field='title',
            current=self.row['title'],
            max_length=200,
            view_class=WelcomeMessagesSettingsView
        ))

    async def change_subtitle(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.send_modal(TextModal(
            lng=self.lng,
            table='welcome_messages',
            field='subtitle',
            current=self.row['subtitle'],
            max_length=200,
            view_class=WelcomeMessagesSettingsView
        ))

    async def change_footer(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.send_modal(TextModal(
            lng=self.lng,
            table='welcome_messages',
            field='footer',
            current=self.row['footer'],
            max_length=200,
            view_class=WelcomeMessagesSettingsView
        ))


class FarewellMessagesSettingsView(BaseView):
    def __init__(self, lng: str, row) -> None:
        self.lng = lng
        self.row = row
        super().__init__(page='farewell_messages', lng=lng)

    def build_content(self, lng: str) -> list:
        self.enable_button = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['enabled'] else discord.ButtonStyle.green, label=i18n(lng, 'common.button.disable') if self.row['enabled'] else i18n(lng, 'common.button.enable'))
        self.enable_button.callback = self.enable

        self.channel_select = discord.ui.ChannelSelect(
            channel_types=[discord.ChannelType.text],
            default_values=[discord.Object(id=self.row['channel_id'], type=discord.abc.GuildChannel)] if self.row['channel_id'] else [],
            max_values=1,
            disabled=not self.row['enabled']
        )
        self.channel_select.callback = self.change_channel

        self.ignore_bots_button = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['ignore_bots'] else discord.ButtonStyle.green, label=i18n(lng, 'common.button.disable') if self.row['ignore_bots'] else i18n(lng, 'common.button.enable'))
        self.ignore_bots_button.callback = self.ignore_bots

        self.edit_title_button = discord.ui.Button(style=discord.ButtonStyle.secondary, label=i18n(lng, 'common.button.edit'), disabled=not self.row['enabled'])
        self.edit_title_button.callback = self.change_title

        self.edit_subtitle_button = discord.ui.Button(style=discord.ButtonStyle.secondary, label=i18n(lng, 'common.button.edit'), disabled=not self.row['enabled'])
        self.edit_subtitle_button.callback = self.change_subtitle

        self.edit_footer_button = discord.ui.Button(style=discord.ButtonStyle.secondary, label=i18n(lng, 'common.button.edit'), disabled=not self.row['enabled'])
        self.edit_footer_button.callback = self.change_footer

        self.title = str(self.row['title']).replace('\n', '\n> ')
        self.subtitle = str(self.row['subtitle']).replace('\n', '\n> ')
        self.footer = str(self.row['footer']).replace('\n', '\n> ')
        
        return [
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.farewell_messages.enabled.label')}**"),
                accessory=self.enable_button
            ),
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.farewell_messages.channel.label')}**"),
            discord.ui.ActionRow(self.channel_select),
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.farewell_messages.title.label')}**"),
                discord.ui.TextDisplay(f'> {self.title}'),
                accessory=self.edit_title_button
            ),
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.farewell_messages.subtitle.label')}**"),
                discord.ui.TextDisplay(f'> {self.subtitle}'),
                accessory=self.edit_subtitle_button
            ),
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.farewell_messages.footer.label')}**"),
                discord.ui.TextDisplay(f'> {self.footer}'),
                accessory=self.edit_footer_button
            ),
        ]

    async def enable(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await set_value(interaction.guild.id, 'farewell_messages', 'enabled', not (await get_row(interaction.guild.id, 'farewell_messages'))['enabled'])
        await interaction.response.edit_message(view=FarewellMessagesSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'farewell_messages')))

    async def ignore_bots(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await set_value(interaction.guild.id, 'farewell_messages', 'ignore_bots', not (await get_row(interaction.guild.id, 'farewell_messages'))['ignore_bots'])
        await interaction.response.edit_message(view=FarewellMessagesSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'farewell_messages')))

    async def change_channel(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        channel =  self.channel_select.values[0]
        await set_value(interaction.guild.id, 'farewell_messages', 'channel_id', channel.id)
        await interaction.response.edit_message(view=FarewellMessagesSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'farewell_messages')))

    async def change_title(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.send_modal(TextModal(
            lng=self.lng,
            table='farewell_messages',
            field='title',
            current=self.row['title'],
            max_length=200,
            view_class=FarewellMessagesSettingsView
        ))

    async def change_subtitle(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.send_modal(TextModal(
            lng=self.lng,
            table='farewell_messages',
            field='subtitle',
            current=self.row['subtitle'],
            max_length=200,
            view_class=FarewellMessagesSettingsView
        ))

    async def change_footer(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.send_modal(TextModal(
            lng=self.lng,
            table='farewell_messages',
            field='footer',
            current=self.row['footer'],
            max_length=200,
            view_class=FarewellMessagesSettingsView
        ))


class PartnershipSettingsView(BaseView):
    def __init__(self, lng: str, row) -> None:
        self.lng = lng
        self.row = row
        super().__init__(page='partnership', lng=lng)

    def build_content(self, lng: str) -> list:
        self.enable_button = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['enabled'] else discord.ButtonStyle.green, label=i18n(lng, 'common.button.disable') if self.row['enabled'] else i18n(lng, 'common.button.enable'))
        self.enable_button.callback = self.enable

        self.channel_select = discord.ui.ChannelSelect(
            channel_types=[discord.ChannelType.text],
            default_values=[discord.Object(id=self.row['channel_id'], type=discord.abc.GuildChannel)] if self.row['channel_id'] else [],
            max_values=1,
            disabled=not self.row['enabled']
        )
        self.channel_select.callback = self.change_channel

        self.role_select = discord.ui.RoleSelect(
            default_values=[discord.Object(id=self.row['ping_role_id'], type=discord.Role)] if self.row['ping_role_id'] else [],
            min_values=0,
            max_values=1,
            disabled=not self.row['enabled']
        )
        self.role_select.callback = self.change_role

        return [
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.partnership.enabled.label')}**"),
                accessory=self.enable_button
            ),
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.partnership.channel.label')}**"),
            discord.ui.ActionRow(self.channel_select),
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.partnership.role.label')}**"),
            discord.ui.ActionRow(self.role_select),
        ]

    async def enable(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await set_value(interaction.guild.id, 'partnership', 'enabled', not (await get_row(interaction.guild.id, 'partnership'))['enabled'])
        await interaction.response.edit_message(view=PartnershipSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'partnership')))

    async def change_channel(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        channel =  self.channel_select.values[0]
        await set_value(interaction.guild.id, 'partnership', 'channel_id', channel.id)
        await interaction.response.edit_message(view=PartnershipSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'partnership')))

    async def change_role(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        role = self.role_select.values[0].id if self.role_select.values else None
        await set_value(interaction.guild.id, 'partnership', 'ping_role_id', role)
        await interaction.response.edit_message(view=PartnershipSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'partnership')))


class ConfessionSettingsView(BaseView):
    def __init__(self, lng: str, row) -> None:
        self.lng = lng
        self.row = row
        super().__init__(page='confession', lng=lng)

    def build_content(self, lng: str) -> list:
        self.enable_button = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['enabled'] else discord.ButtonStyle.green, label=i18n(lng, 'common.button.disable') if self.row['enabled'] else i18n(lng, 'common.button.enable'))
        self.enable_button.callback = self.enable

        self.channel_select = discord.ui.ChannelSelect(
            channel_types=[discord.ChannelType.text],
            default_values=[discord.Object(id=self.row['channel_id'], type=discord.abc.GuildChannel)] if self.row['channel_id'] else [],
            max_values=1,
            disabled=not self.row['enabled']
        )
        self.channel_select.callback = self.change_channel

        return [
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.confession.enabled.label')}**"),
                accessory=self.enable_button
            ),
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.confession.channel.label')}**"),
            discord.ui.ActionRow(self.channel_select),
        ]

    async def enable(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await set_value(interaction.guild.id, 'confession', 'enabled', not (await get_row(interaction.guild.id, 'confession'))['enabled'])
        await interaction.response.edit_message(view=ConfessionSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'confession')))

    async def change_channel(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        channel =  self.channel_select.values[0]
        await set_value(interaction.guild.id, 'confession', 'channel_id', channel.id)
        await interaction.response.edit_message(view=ConfessionSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'confession')))


class CountingSettingsView(BaseView):
    def __init__(self, lng: str, row) -> None:
        self.lng = lng
        self.row = row
        super().__init__(page='counting', lng=lng)

    def build_content(self, lng: str) -> list:
        self.enable_button = discord.ui.Button(style=discord.ButtonStyle.danger if self.row['enabled'] else discord.ButtonStyle.green, label=i18n(lng, 'common.button.disable') if self.row['enabled'] else i18n(lng, 'common.button.enable'))
        self.enable_button.callback = self.enable

        self.channel_select = discord.ui.ChannelSelect(
            channel_types=[discord.ChannelType.text],
            default_values=[discord.Object(id=self.row['channel_id'], type=discord.abc.GuildChannel)] if self.row['channel_id'] else [],
            max_values=1,
            disabled=not self.row['enabled']
        )
        self.channel_select.callback = self.change_channel

        self.edit_checkpoint_interval = discord.ui.Button(style=discord.ButtonStyle.secondary, label=i18n(lng, 'common.button.edit'), disabled=not self.row['enabled'])
        self.edit_checkpoint_interval.callback = self.change_checkpoint_interval

        return [
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.counting.enabled.label')}**"),
                accessory=self.enable_button
            ),
            discord.ui.TextDisplay(f"**{i18n(lng, 'settings.counting.channel.label')}**"),
            discord.ui.ActionRow(self.channel_select),
            discord.ui.Section(
                discord.ui.TextDisplay(f"**{i18n(lng, 'settings.counting.checkpoint_interval.label')}**"),
                discord.ui.TextDisplay(f"-# {self.row['checkpoint_interval']} ({i18n(lng, 'settings.counting.checkpoint_interval.zero')})"),                accessory=self.edit_checkpoint_interval
            ),
        ]

    async def enable(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await set_value(interaction.guild.id, 'counting', 'enabled', not (await get_row(interaction.guild.id, 'counting'))['enabled'])
        await interaction.response.edit_message(view=CountingSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'counting')))

    async def change_channel(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        channel =  self.channel_select.values[0]
        await set_value(interaction.guild.id, 'counting', 'channel_id', channel.id)
        await interaction.response.edit_message(view=CountingSettingsView(interaction.locale.value, await get_row(interaction.guild.id, 'counting')))

    async def change_checkpoint_interval(self, interaction: discord.Interaction) -> None:
        if interaction.guild is None: return
        await interaction.response.send_modal(TextModal(
            lng=self.lng,
            table='counting',
            field='checkpoint_interval',
            current=str(self.row['checkpoint_interval']),
            max_length=200,
            view_class=CountingSettingsView
        ))


VIEWS = {
    'general': GeneralSettingsView,
    'welcome_messages': WelcomeMessagesSettingsView,
    'farewell_messages': FarewellMessagesSettingsView,
    'partnership': PartnershipSettingsView,
    'confession': ConfessionSettingsView,
    'counting': CountingSettingsView,
}


class Settings(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name='settings', description='Allow modification of bot settings related to the server.')
    @app_commands.choices(page=[
        app_commands.Choice(name='General', value='general'),
        app_commands.Choice(name='Welcome messages', value='welcome_messages'),
        app_commands.Choice(name='Farewell messages', value='farewell_messages'),
        app_commands.Choice(name='Partnership', value='partnership'),
        app_commands.Choice(name='Confession', value='confession'),
        app_commands.Choice(name='Counting', value='counting'),
    ])
    @app_commands.guild_only()
    @app_commands.default_permissions(manage_guild=True)
    async def settings(self, interaction: discord.Interaction, page: str = 'general') -> None:
        if interaction.guild is None: return
        row = await get_row(interaction.guild.id, page)
        view = VIEWS[page](interaction.locale.value, row)
        await interaction.response.send_message(view=view, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Settings(bot))
