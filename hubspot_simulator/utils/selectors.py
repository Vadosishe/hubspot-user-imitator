"""
DOM-селекторы для HubSpot.
HubSpot использует динамические классы, поэтому мы опираемся на data-test-id или aria-labels.
Эти селекторы являются отправными точками и могут корректироваться.
"""

# Навигация
NAV_DEALS = "a#nav-primary-sales-deals"
NAV_CONTACTS = "a#nav-primary-contacts"
NAV_COMPANIES = "a#nav-primary-contacts-companies"

# Сделки (Deals)
DEALS_BOARD_CARD = ".board-item"
DEALS_TABLE_ROW = "tr.uiListTableRow"
DEAL_AMOUNT_FIELD = "[data-selenium-test='property-amount']"
DEAL_STAGE_SELECT = "[data-selenium-test='property-dealstage']"
DEAL_OWNER_SELECT = "[data-selenium-test='property-hubspot_owner_id']"

# Контакты (Contacts)
CONTACT_ROW = "tr.uiListTableRow"
CONTACT_NAME = "h2[data-test-id='profile-header-name']"

# Компании (Companies)
COMPANY_ROW = "tr.uiListTableRow"

# Активность / Заметки (Activity / Notes)
NOTE_TAB_BUTTON = "button[data-selenium-test='timeline-tab-verb-note']"
NOTE_TEXTAREA = "div[data-selenium-test='rich-text-editor']"
SAVE_NOTE_BUTTON = "button[data-selenium-test='save-note-button']"
ACTIVITY_TIMELINE_ITEM = ".timeline-item"

# Общее / Глобальный поиск
GLOBAL_SEARCH_INPUT = "input[data-test-id='global-search-input']"
