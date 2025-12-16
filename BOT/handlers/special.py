from aiogram import filters, types, Router

import config

router = Router()


@router.message(filters.Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(config.message_start)


@router.message(filters.Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(config.message_help)


