import discord
from discord.ext import commands
import json
import os
import random
import time


path1 = './data.json'
if not os.path.exists(path1):
	with open(path1, 'w') as file:
		json.dump({}, file, ensure_ascii=False)


intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents) 
bot.owner_id = 1165520514136150078


cooldown = 1
pigs = {'ordinary': [3, 70, 70], 'rare': [6, 30, 20], 'epic': [10, 10, 10], 'legendary': [50, 1, 1], 'mythic': [200, 0.1, 0.1]}
items = {'1': ['Корм для свинок', 500], '2': ['СуперКорм для свинок', 5000]}


def check(uid):
	with open(path1, 'r') as file:
		data = json.load(file)
	if uid in data:
		return True
	else:
		return False


def register(uid, username):
	with open(path1, 'r') as file:
		data = json.load(file)
		data[uid] = {"ordinary": 1, "rare": 0, "epic": 0, "legendary": 0, "mythic": 0, "food": 0, "superfood": 0,"money": 0, "cost": 10, "time": 0}
	with open(path1, 'w') as file:
		json.dump(data, file, ensure_ascii=False)
		print(f'Пользователь {username} зарегистрировался.')


def get_data():
	with open(path1, 'r') as file:
		return json.load(file)


@bot.command()
async def info(ctx):
    uid = str(ctx.author.id)
    data = get_data()
    await ctx.reply(f'Этот бот позволяет вам растить свинок и развивать свиноферму!\n\n`!buy` - позволяет вам купить свинку за {data[uid]["cost"]}$ (с маленьким шансом могут выпасть редкие/эпические/легендарные/мифические свинки дающие больше денег)\n\n`!collect` - позволяет собрать деньги со всех свинок раз в 1 минуту\n\n`!status` - показывает ваше количество денег и всех свинок по их редкостям\n\n`!shop` - магазин для покупки бустеров и т.д.\n\n`!leaders` - лидерборды по заработку\n\nПри каждой купленной свинке, цена за покупку следующей будет расти на 3$. Существуют свинки разной редкости приносящие больше денег при сборе, все они могут выпасть при покупке с некоторым шансом. Покупайте свинок, собирайте деньги и развивайте свою свиноферму!')


@bot.command()
async def collect(ctx):
	global cooldown
	uid = str(ctx.author.id)
	if not check(uid):
		register(uid, ctx.author.name)
	data = get_data()
	if round(time.time()) - data[uid]["time"] >= 60:
		income = data[uid]["ordinary"] * pigs["ordinary"][0] + data[uid]["rare"] * pigs["rare"][0]+ data[uid]["epic"] * pigs["epic"][0] + data[uid]["legendary"] * pigs["legendary"][0] + data[uid]["mythic"] * pigs["mythic"][0]
		if data[uid]["superfood"] > 0:
			data[uid]["superfood"] -= 1
			await ctx.reply(f'Свинки съели 1 единицу {items["2"][0]} и дали 5x денег! У вас осталось {data[uid]["superfood"]} единиц {items["2"][0]}.')
			income *= 5
		else:
			if data[uid]["food"] > 0:
				data[uid]["food"] -= 1
				await ctx.reply(f'Свинки съели 1 единицу {items["1"][0]} и дали 2x денег! У вас осталось {data[uid]["food"]} единиц {items["1"][0]}.')
				income *= 2
		data[uid]["money"] += income
		data[uid]["time"] = round(time.time())
		with open(path1, 'w') as file:
			json.dump(data, file, ensure_ascii=False)
		await ctx.reply(f'Поздравляю, **{ctx.author.name}**, ты собрал {income}$ со своих свинок. Твой баланс {data[uid]["money"]}$. Возвращайся через {cooldown} минуту.\n\n`!buy` чтобы купить свинку за {data[uid]["cost"]}$')
		print(f'Пользователь {ctx.author.name} собрал {income}$.')
	else:
		await ctx.reply(f'Вы пока что не можете собрать прибыль со свинок. Подождите {60 - (round(time.time()) - data[uid]["time"])} секунд до следующего сбора.')
   
   
@bot.command()
async def status(ctx):
	uid = str(ctx.author.id)
	if not check(uid):
		register(uid, ctx.author.name)
	data = get_data()
	income = data[uid]["ordinary"] * pigs["ordinary"][0] + data[uid]["rare"] * pigs["rare"][0]+ data[uid]["epic"] * pigs["epic"][0] + data[uid]["legendary"] * pigs["legendary"][0] + data[uid]["mythic"] * pigs["mythic"][0]
	await ctx.reply(f'**Статистика {ctx.author.name}**:\nДеньги: {data[uid]["money"]}$\nПрибыль: {income}$\n\n**Ваши свинки:**\nОбычных свинок: {data[uid]["ordinary"]}\nРедких свинок: {data[uid]["rare"]}\nЭпических свинок: {data[uid]["epic"]}\nЛегендарных свинок: {data[uid]["legendary"]}\nМифических свинок: {data[uid]["mythic"]}\n\n**Ваши предметы:**\nКорм для свинок: {data[uid]["food"]}\nСуперКорм для свинок: {data[uid]["superfood"]}')


@bot.command()
async def buy(ctx):
	uid = str(ctx.author.id)
	if not check(uid):
		register(uid, ctx.author.name)
	data = get_data()
	if data[uid]["money"] < data[uid]["cost"]:
		await ctx.reply(f'У вас нет {data[uid]["cost"]}$ для покупки свинки. Ваш баланс {data[uid]["money"]}$')
	else:
		data[uid]["money"] -= data[uid]["cost"]
		chance = random.random() * 100
		if chance <= pigs["mythic"][1]:
			await ctx.reply(f'Вам выпала Мифическая свинка с шансом {pigs["mythic"][2]}% приносящая по {pigs["mythic"][0]}$! Ваш баланс {data[uid]["money"]}$.')
			data[uid]["mythic"] += 1
			print(f'Пользователь {ctx.author.name} купил Мифическую свинку за {data[uid]["cost"]}$.')
		elif chance <= pigs["legendary"][1]:
			await ctx.reply(f'Вам выпала Легендарная свинка с шансом {pigs["legendary"][2]}% приносящая по {pigs["legendary"][0]}$! Ваш баланс {data[uid]["money"]}$.')
			data[uid]["legendary"] += 1
			print(f'Пользователь {ctx.author.name} купил Легендарную свинку за {data[uid]["cost"]}$.')
		elif chance <= pigs["epic"][1]:
			await ctx.reply(f'Вам выпала Эпическая свинка с шансом {pigs["epic"][2]}% приносящая по {pigs["epic"][0]}$! Ваш баланс {data[uid]["money"]}$.')
			data[uid]["epic"] += 1
			print(f'Пользователь {ctx.author.name} купил Эпическую свинку за {data[uid]["cost"]}$.')
		elif chance <= pigs["rare"][1]:
			await ctx.reply(f'Вам выпала Редкая свинка с шансом {pigs["rare"][2]}% приносящая по {pigs["rare"][0]}$! Ваш баланс {data[uid]["money"]}$.')
			data[uid]["rare"] += 1
			print(f'Пользователь {ctx.author.name} купил Редкую свинку за {data[uid]["cost"]}$.')
		else:
			await ctx.reply(f'Вам выпала Обычная свинка с шансом {pigs["ordinary"][2]}% приносящая по {pigs["ordinary"][0]}$! Ваш баланс {data[uid]["money"]}$.')
			data[uid]["ordinary"] += 1
			print(f'Пользователь {ctx.author.name} купил Обычную свинку за {data[uid]["cost"]}$.')
		data[uid]["cost"] += 3
		with open(path1, 'w') as file:
			json.dump(data, file, ensure_ascii=False)


@bot.command()
async def leaders(ctx):
	data = get_data()
	sorted_users = sorted(data.items(), key=lambda x: x[1]['money'], reverse=True)
	top_users = sorted_users[:5]
	message = '**Топ игроков по деньгам:**\n\n'
	for i, (user_id, stats) in enumerate(top_users, 1):
		user = await bot.fetch_user(int(user_id))
		name = user.name
		message += f'**{name}** — {stats["money"]}$\n'
	total_players = len(data)
	message += f'\nВсего игроков: {total_players}'
	await ctx.reply(message)


@bot.command()
async def shop(ctx, item: int=None):
	uid = str(ctx.author.id)
	if not check(uid):
		register(uid, ctx.author.name)
	data = get_data()
	if item == None:
		await ctx.reply(f'**Список предметов доступных к покупке:**\n\n1 ({items["1"][1]}$) - {items["1"][0]} (Дает 2x денег один раз при сборе денег)\n2 ({items["2"][1]}$) - {items["2"][0]} (Дает 5x денег один раз при сборе денег)\n\nЧтобы купить предмет с любым номером (например 1) используйте комманду `!shop 1`.')
	elif item == 1:
		if data[uid]["money"] < items["1"][1]:
			await ctx.reply(f'У вас нет {items["1"][1]}$ для покупки {items["1"][0]}. Ваш баланс {data[uid]["money"]}$.')
		else:
			data[uid]["food"] += 1
			data[uid]["money"] -= items["1"][1]
			print(f'Пользователь {ctx.author.name} купил {items["1"][0]} за {items["1"][1]}$.')
			await ctx.reply(f'Вы успешно приобрели {items["1"][0]} за {items["1"][1]}$. Ваш баланс {data[uid]["money"]}$.')
			with open(path1, 'w') as file:
				json.dump(data, file, ensure_ascii=False)
	elif item == 2:
		if data[uid]["money"] < items["2"][1]:
			await ctx.reply(f'У вас нет {items["2"][1]}$ для покупки {items["2"][0]}. Ваш баланс {data[uid]["money"]}$.')
		else:
			data[uid]["superfood"] += 1
			data[uid]["money"] -= items["2"][1]
			print(f'Пользователь {ctx.author.name} купил {items["2"][0]} за {items["2"][1]}$.')
			await ctx.reply(f'Вы успешно приобрели {items["2"][0]} за {items["2"][1]}$. Ваш баланс {data[uid]["money"]}$.')
			with open(path1, 'w') as file:
				json.dump(data, file, ensure_ascii=False)
	else:
		await ctx.reply(f'Предмета под номером {item} нет в магазине! Вы можете посмотреть список всех доступных к покупке предметов при помощи команды `!shop`.')
		


@bot.command()
@commands.is_owner()
async def wipe(ctx):
		with open(path1, 'w') as file:
			json.dump({}, file, ensure_ascii=False)
		await ctx.reply(f'JSON файл `{path1}` был успешно очищен.')


@bot.command()
@commands.is_owner()
async def send(ctx, channel_id: int):
	channel = bot.get_channel(channel_id)
	if channel:
		await channel.send('О, мама❤️')


@bot.command()
@commands.is_owner()
async def set(ctx, uid: str, field: str, value: int):
	data = get_data()
	try:
		data[uid][field] = value
		await ctx.reply(f'Значение поля `{field}` принадлежащее uid `{uid}` было изменено на `{value}`.')
		with open(path1, 'w') as file:
			json.dump(data, file, ensure_ascii=False)
	except Exception as e:
		await ctx.reply(f'Что-то пошло не так.\n\nОшибка: {e}')


@bot.command()
@commands.is_owner()
async def data(ctx):
	with open(path1, 'r') as file:
		data = file.read()
	await ctx.reply(f'Данные JSON сохранений:```json\n{data}\n```')


@bot.event
async def on_ready():
    print(f'Бот {bot.user} готов!')
    guild = bot.get_guild(1485679108791992350)
    if guild:
        await guild.leave()
        print(f"Вышел с сервера: {guild.name}")

bot.run('MTUyMDg3NTgyNDY3MTIyNzkyNA.G-5wd1.pUYsQyQ7IXqtLDf0t0R2N0SQ2DzCLs5smrBhFg')