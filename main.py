from asyncio import get_event_loop

from server import *
from routers import *


async def main():
    dispatcher.include_routers(
        base_r
    )

    await dispatcher.start_polling(bot)


if __name__ == '__main__':
    loop = get_event_loop()
    loop.run_until_complete(main())
