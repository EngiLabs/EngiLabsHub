from asyncio import run

from server import *
from routers import *


async def main():
    dispatcher.include_routers(
        base_r,
        factorio_r
    )
    dispatcher.startup.register(set_commands)
    await dispatcher.start_polling(bot)


if __name__ == '__main__':
    run(main())
