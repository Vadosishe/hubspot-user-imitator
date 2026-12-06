import random
import logging
from actions.deals import view_deal_list, edit_deal, open_deal
from actions.contacts import view_contacts_list, open_contact
from actions.companies import view_companies
from actions.notes import add_note
from actions.search import global_search
from actions.tasks import view_tasks, create_task
from actions.macro import play_random_macro, list_macros

logger = logging.getLogger(__name__)

# Распределение вероятностей действий
ACTIONS = [
    ("deals",     45),
    ("contacts",  15),
    ("companies", 10),
    ("edit_deal",  8),
    ("note",       7),
    ("search",     5),
    ("tasks",      5),
    ("macro",      5),
]

async def execute_random_behavior(page):
    weights = [a[1] for a in ACTIONS]
    names = [a[0] for a in ACTIONS]
    action = random.choices(names, weights=weights, k=1)[0]
    
    try:
        if action == "deals":
            await view_deal_list(page)
        elif action == "contacts":
            await view_contacts_list(page)
        elif action == "companies":
            await view_companies(page)
        elif action == "edit_deal":
            await edit_deal(page)
        elif action == "note":
            await view_deal_list(page)
            await open_deal(page)
            await add_note(page)
        elif action == "search":
            await global_search(page)
        elif action == "tasks":
            await view_tasks(page)
            if random.random() < 0.4: await create_task(page)
        elif action == "macro":
            if list_macros(): await play_random_macro(page)
            else: await view_deal_list(page)
    except Exception as e:
        logger.error(f"Ошибка в {action}: {e}")
