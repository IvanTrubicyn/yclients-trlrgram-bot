for s in working_staff:
            report += f"• {s.get('name', 'Без имени')}\n"
    else:
        report += "• Нет данных о сменах\n"

    report += "\n_Данные получены из YCLIENTS API_"
    return report

# ================== КОМАНДЫ ==================

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я бот отчётов из YCLIENTS.\n\n"
        "Доступные команды:\n"
        "/today — отчёт за сегодня\n"
        "/yesterday — отчёт за вчера\n"
        "/now — кто сейчас в смене\n"
        "/report — полный отчёт за вчера"
    )

@dp.message(Command("today"))
async def cmd_today(message: types.Message):
    today = datetime.now(TIMEZONE).date()
    text = await generate_report(today)
    await message.answer(text, parse_mode="HTML")

@dp.message(Command("yesterday"))
@dp.message(Command("report"))
async def cmd_yesterday(message: types.Message):
    yesterday = datetime.now(TIMEZONE).date() - timedelta(days=1)
    text = await generate_report(yesterday)
    await message.answer(text, parse_mode="HTML")

@dp.message(Command("now"))
async def cmd_now(message: types.Message):
    today = datetime.now(TIMEZONE).date()
    schedule = await get_schedule(today.strftime("%Y-%m-%d"))
    staff_list = await get_staff()

    now_time = datetime.now(TIMEZONE).strftime("%H:%M")
    
    working = []
    for item in schedule:
        for slot in item.get("slots", []):
            if slot["from"] <= now_time <= slot["to"]:
                staff = next((s for s in staff_list if s["id"] == item["staff_id"]), None)
                if staff:
                    working.append(staff.get("name", "Без имени"))

    if working:
        text = f"🕐  Сейчас в смене ({now_time}):\n\n" + "\n".join(f"• {name}" for name in working)
    else:
        text = f"🕐  Сейчас ({now_time}) никто не в смене по графику."

    await message.answer(text)

# ================== ЕЖЕДНЕВНЫЙ ОТЧЁТ ==================

async def send_daily_report():
    yesterday = datetime.now(TIMEZONE).date() - timedelta(days=1)
    text = await generate_report(yesterday)
    try:
        await bot.send_message(CHAT_ID, text, parse_mode="HTML")
        logger.info("Ежедневный отчёт отправлен")
    except Exception as e:
        logger.error(f"Ошибка отправки отчёта: {e}")

async def main():
    scheduler = AsyncIOScheduler(timezone=TIMEZONE)
    scheduler.add_job(send_daily_report, "cron", hour=8, minute=0)
    scheduler.start()

    logger.info("Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
