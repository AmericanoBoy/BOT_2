from datetime import date

from aiogram import filters, types, Router

from database import db

router = Router()


@router.message(filters.Command("check"))
async def habit_check(message: types.Message, command: filters.command.CommandObject):
    args = command.args.split(" ", 2)
    # 12 2025-12-01 | Выпил 2 л .
    # 12 2025-12-01
    # 12
    user_id = message.from_user.id
    id = None
    check_date = None
    note = None
    if len(args) >= 1:
        id = int(args[0])
    if len(args) >= 2:
        # Чтобы перевести дату вида "2025-12-01" в объект типа date,
        # нужно вызвать метод класса fromisoformat
        check_date = date.fromisoformat(args[1])
    if len(args) == 3:
        note = args[2]

    success = await db.check_habit(user_id, id, check_date, note)
    if success:
        await message.reply("Привычка отмечена успешно")
    else:
        await message.reply("Упс, что-то пошло не так...")


@router.message(filters.Command("uncheck"))
async def habit_check(message: types.Message, command: filters.command.CommandObject):
    args = command.args.split(" ", 2)
    user_id = message.from_user.id
    id = None
    check_date = None
    if len(args) >= 1:
        id = int(args[0])
    if len(args) >= 2:
        check_date = date.fromisoformat(args[1])
    success = await db.check_habit(user_id, id, check_date)
    if success:
        await message.reply("Привычка удалена")
    else:
        await message.reply("Ошибка")
