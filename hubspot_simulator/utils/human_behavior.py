import asyncio
import random
import config

async def human_sleep(short=True):
    """Приостанавливает выполнение на случайное время."""
    if short:
        # Обычная короткая пауза между действиями
        delay = random.uniform(config.SHORT_DELAY_MIN, config.SHORT_DELAY_MAX)
    else:
        # Иногда человек может читать текст или отойти
        has_long_delay = random.random() < config.LONG_DELAY_PROBABILITY
        if has_long_delay:
            delay = random.uniform(config.LONG_DELAY_MIN, config.LONG_DELAY_MAX)
        else:
            delay = random.uniform(config.SHORT_DELAY_MIN, config.SHORT_DELAY_MAX)
    
    await asyncio.sleep(delay)

async def human_scroll(page, scroll_amount=-1):
    """
    Имитирует человеческую прокрутку страницы.
    Если scroll_amount равен -1, прокручивает на случайное расстояние.
    """
    viewport_size = page.viewport_size
    window_height = viewport_size['height'] if viewport_size else 800
    
    if scroll_amount == -1:
        # Случайный скролл: от 200px до двух высот экрана вниз
        scroll_amount = random.randint(200, window_height * 2)

    # Прокручиваем мелкими частями, имитируя колесико мыши
    chunks = random.randint(3, 8)
    chunk_size = scroll_amount / chunks

    for _ in range(chunks):
        # Добавляем небольшую случайность при каждой прокрутке
        current_chunk = chunk_size * random.uniform(0.8, 1.2)
        await page.mouse.wheel(0, current_chunk)
        await asyncio.sleep(random.uniform(0.1, 0.3))

async def human_move_mouse(page, x_target, y_target):
    """Плавно перемещает мышь к цели со случайными отклонениями (jitter)."""
    # Начинаем со случайной начальной позиции или текущей
    start_x = random.randint(0, 800)
    start_y = random.randint(0, 600)
    
    await page.mouse.move(start_x, start_y)
    
    steps = random.randint(5, 10)
    for i in range(1, steps + 1):
        fraction = i / steps
        # Добавляем дрожание курсора (jitter)
        jitter_x = random.randint(-15, 15)
        jitter_y = random.randint(-15, 15)
        
        current_x = start_x + (x_target - start_x) * fraction + jitter_x
        current_y = start_y + (y_target - start_y) * fraction + jitter_y
        
        await page.mouse.move(current_x, current_y)
        await asyncio.sleep(random.uniform(0.01, 0.05))
        
    # Итоговое точное позиционирование
    await page.mouse.move(x_target, y_target)

async def human_click(page, locator):
    """Подводит мышь близко к элементу, затем кликает по нему."""
    box = await locator.bounding_box()
    if box:
        # Целимся в центр элемента
        target_x = box['x'] + box['width'] / 2
        target_y = box['y'] + box['height'] / 2
        
        await human_move_mouse(page, target_x, target_y)
        await asyncio.sleep(random.uniform(0.2, 0.6))
        await page.mouse.click(target_x, target_y)
    else:
        # Резервный вариант, если бокс недоступен
        await locator.click()
