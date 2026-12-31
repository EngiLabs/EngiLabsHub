from aiogram import Router
from aiogram.types import Message
from aiogram.filters.command import CommandStart, Command

from psutil import cpu_percent as CPU, virtual_memory as RAM, process_iter, sensors_temperatures

from json import dumps


import logging
from scripts.logs import log_wrap
logger = logging.getLogger(__name__)
log = log_wrap(logger)

rtr = Router(name="base")


@rtr.message(CommandStart())
@log("start", "green")
async def start(message: Message):
    await message.answer("hi, the server is online")


@rtr.message(Command("stats"))
@log("stats", "cyan")
async def stats(message: Message):
    python_processes = list()
    factorio_processes = list()
    for running_process in process_iter():
        if running_process.name() in ("python", "python3", "python.exe") and len(running_process.cmdline()) > 0:
            python_processes.append(running_process)
        if running_process.name() == "factorio" and len(running_process.cmdline()) > 0:
            factorio_processes.append(running_process)

    do_build = len(python_processes) > 0
    do_factorio = len(factorio_processes) > 0

    r = RAM()
    await message.answer(f"{dumps(
        {
            "cpu": CPU(),
            "cpu_cores": CPU(percpu=True),
            "thermal": [[f"{chip}: {entry.current:.1f}°C (high={entry.high}, crit={entry.critical})" for entry in entries] for chip, entries in sensors_temperatures().items()],
            "ram_p": r.percent,
            "ram_v": (r.total - r.available) / 1073741824
        } | ({
            "cpu_build": sum(map(lambda p: p.cpu_percent(), python_processes)) / len(python_processes),
            "ram_build_p": round(sum(map(lambda p: p.memory_percent(), python_processes)) / len(python_processes), 2),
            "ram_build_v": sum(map(lambda p: p.memory_info().rss, python_processes)) / 1073741824 / len(python_processes)
        } if do_build else {}) | ({
            "cpu_factorio": sum(map(lambda p: p.cpu_percent(), factorio_processes)) / len(factorio_processes),
            "ram_factorio_p": round(sum(map(lambda p: p.memory_percent(), factorio_processes)) / len(factorio_processes), 2),
            "ram_factorio_v": sum(map(lambda p: p.memory_info().rss, factorio_processes)) / 1073741824 / len(factorio_processes)
        } if do_factorio else {}),
        indent=4,
        ensure_ascii=True,
        separators=(', ', ': ')
    )}")
