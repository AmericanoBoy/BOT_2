from aiogram import filters, types, Router

import config
from database import db



router = Router()

@router.message(filters.Command("add_habit"))
async def add_habit(message: types.Message, command: filters.command.CommandObject):

    try:
        name, frequency = command.args.split("|")
        user_id = message.from_user.id

        if frequency not in config.pos_habits:
            await message.reply(f'Привычка с интервалом {frequency} недопустима\n'
                            f'Допустимые итервалы: {", ".join(config.pos_habits)}')
        else:

            habit_id = await db.add_habit(user_id=user_id, name=name, frequency=frequency)
            await message.reply(f"Привычка с id={habit_id} создана")
    except:
        await message.reply(config.uncorect_command[0])


@router.message(filters.Command("list_habits"))
async def cmd_list_habits(message: types.Message):
    try:
        user_id = message.from_user.id
        habits = await db.list_habits_by_user(user_id)
        await message.reply(f'{habits}')
    except:
        await message.reply(config.uncorect_command[3])



@router.message(filters.Command("get_habit"))
async def habit_get(message: types.Message, command: filters.command.CommandObject):
    try:
        habit_id = int(command.args)
        user_id = message.from_user.id
        habit = await db.get_habit(user_id=user_id, habit_id=habit_id)
        await message.reply(f'{[config.uncorect_command[4],habit][habit!=None]}')
    except:
        await message.reply(f'{config.uncorect_command[2]}')


@router.message(filters.Command("edit_habit"))
async def habit_edit(message: types.Message, command: filters.command.CommandObject):
    try:
        habit_id_and_name, frequency = command.args.split("|")
        habit_id_raw, name = habit_id_and_name.split(" ")
        habit_id = int(habit_id_raw)
        user_id = message.from_user.id
        if frequency not in config.pos_habits:
            await message.reply(f'Привычка с интервалом {frequency} недопустима\n'
                            f'Допустимые итервалы: {", ".join(config.pos_habits)}')
        await db.update_habit(user_id=user_id, habit_id=habit_id, name=name, frequency=frequency)
    except:
        await message.reply(config.uncorect_command[0])
