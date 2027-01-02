import asyncio
import math
from collections import defaultdict

import discord
import simpleeval
from simpleeval import SimpleEval
from discord.ext import commands

from common import set_value, get_row, i18n


class Counting(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.locks: defaultdict[int, asyncio.Lock] = defaultdict(asyncio.Lock)
        self.evaluator = SimpleEval(functions={
            'sqrt': math.sqrt,
            'abs': abs,
            'floor': math.floor,
            'ceil': math.ceil,
        })

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if (message.guild is None) or message.author.bot: return
        
        async with self.locks[message.guild.id]:
            row = await get_row(message.guild.id, 'counting')

            if not row['enabled']: return

            if row['channel_id'] != message.channel.id: return

            lng = (await get_row(message.guild.id, 'general'))['language']
            txt = message.content.replace('x', '*').replace('^', '**').replace('²', '**2')

            try:
                result = self.evaluator.eval(txt)
            except (SyntaxError, ArithmeticError, TypeError, ValueError, simpleeval.InvalidExpression):
                result = None

            is_whole = type(result) is int or (type(result) is float and result.is_integer())
            
            if result is None or not is_whole:
                has_separator = '.' in txt or ',' in txt
                has_letter = any(char.isalpha() for char in txt)
                has_digit = any(char.isdigit() for char in txt)

                if type(result) is float or (has_separator and has_digit and not has_letter):
                    await message.reply(i18n(lng, 'counting.error.not_whole'))
                return

            num = int(result)
            last_num = row['last_number']
            last_user = row['last_user_id']
            interval = row['checkpoint_interval']

            if num == last_num + 1 and message.author.id != last_user:
                await message.add_reaction('✅')
                if num == 100: await message.add_reaction('💯')
                if interval > 0 and num % interval == 0: await message.add_reaction('🚩')

                await set_value(message.guild.id, 'counting', 'last_number', num)
                await set_value(message.guild.id, 'counting', 'last_user_id', message.author.id)
            elif num != last_num + 1 and message.author.id != last_user:
                await message.add_reaction('❌')
                
                checkpoint = last_num - last_num % interval if interval > 0 else 0
                await message.reply(i18n(lng, 'counting.message.chain_broken', number=checkpoint if checkpoint else 1))
                
                await set_value(message.guild.id, 'counting', 'last_number', checkpoint)
                await set_value(message.guild.id, 'counting', 'last_user_id', None)
            elif message.author.id == last_user:
                await message.add_reaction('✋')
                await message.reply(i18n(lng, 'counting.error.same_user'))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Counting(bot))
