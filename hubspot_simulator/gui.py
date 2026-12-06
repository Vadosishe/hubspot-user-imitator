"""
GUI-панель управления HubSpot Simulator.
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import asyncio
import threading
import os
import logging
import json
from pathlib import Path

import config
from scheduler import run_scheduled
from macro_recorder import record_macro

logger = logging.getLogger("gui")

class TextHandler(logging.Handler):
    def __init__(self, text_widget: scrolledtext.ScrolledText):
        super().__init__()
        self.text_widget = text_widget

    def emit(self, record):
        msg = self.format(record) + "\n"
        self.text_widget.after(0, self._append, msg)

    def _append(self, msg):
        self.text_widget.configure(state="normal")
        self.text_widget.insert(tk.END, msg)
        self.text_widget.see(tk.END)
        self.text_widget.configure(state="disabled")

class SimulatorGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("HubSpot Simulator")
        self.root.geometry("820x650")

        self._loop = None
        self._thread = None
        self._stop_event = None
        self._running = False

        self.var_headless = tk.BooleanVar(value=config.HEADLESS)
        self.var_record_video = tk.BooleanVar(value=config.RECORD_VIDEO)
        self.var_screenshot = tk.BooleanVar(value=config.SCREENSHOT_ON_ERROR)
        self.var_slow_mo = tk.BooleanVar(value=config.SLOW_MO > 0)
        self.var_slow_mo_val = tk.IntVar(value=config.SLOW_MO if config.SLOW_MO > 0 else 500)
        self.var_loop_mode = tk.BooleanVar(value=True)

        self.var_portal_id = tk.StringVar(value=config.HUBSPOT_PORTAL_ID)
        self.var_max_users = tk.IntVar(value=config.MAX_CONCURRENT_USERS)
        self.var_min_session = tk.IntVar(value=config.MIN_SESSION_TIME)
        self.var_max_session = tk.IntVar(value=config.MAX_SESSION_TIME)
        self.var_work_start = tk.IntVar(value=config.WORK_HOUR_START)
        self.var_work_end = tk.IntVar(value=config.WORK_HOUR_END)
        self.var_startup_min = tk.IntVar(value=config.STARTUP_DELAY_MIN)
        self.var_startup_max = tk.IntVar(value=config.STARTUP_DELAY_MAX)

        self._build_ui()
        self._setup_logging()

    def _build_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=6, pady=6)

        tab_control = ttk.Frame(notebook)
        notebook.add(tab_control, text="  Управление  ")
        self._build_control_tab(tab_control)

        tab_settings = ttk.Frame(notebook)
        notebook.add(tab_settings, text="  Настройки  ")
        self._build_settings_tab(tab_settings)

        tab_monitor = ttk.Frame(notebook)
        notebook.add(tab_monitor, text="  Мониторинг  ")
        self._build_monitor_tab(tab_monitor)

    def _build_control_tab(self, parent):
        opts = ttk.LabelFrame(parent, text="Опции запуска", padding=10)
        opts.pack(fill="x", padx=10, pady=5)

        ttk.Checkbutton(opts, text="Видимый браузер", variable=self.var_headless, onvalue=False, offvalue=True).grid(row=0, column=0, sticky="w")
        ttk.Checkbutton(opts, text="Запись видео", variable=self.var_record_video).grid(row=1, column=0, sticky="w")
        ttk.Checkbutton(opts, text="Скриншоты при ошибках", variable=self.var_screenshot).grid(row=2, column=0, sticky="w")
        
        slow_frame = ttk.Frame(opts)
        slow_frame.grid(row=3, column=0, sticky="w")
        ttk.Checkbutton(slow_frame, text="Slow Motion (мс):", variable=self.var_slow_mo).pack(side="left")
        ttk.Spinbox(slow_frame, from_=100, to=5000, textvariable=self.var_slow_mo_val, width=6).pack(side="left")

        ttk.Checkbutton(opts, text="Циклический режим", variable=self.var_loop_mode).grid(row=4, column=0, sticky="w")

        prof_frame = ttk.LabelFrame(parent, text="Профили", padding=10)
        prof_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.profile_listbox = tk.Listbox(prof_frame, selectmode=tk.MULTIPLE, height=8)
        self.profile_listbox.pack(fill="both", expand=True)
        self._refresh_profiles()

        btn_row = ttk.Frame(prof_frame)
        btn_row.pack(fill="x", pady=5)
        ttk.Button(btn_row, text="Обновить", command=self._refresh_profiles).pack(side="left", padx=2)
        ttk.Button(btn_row, text="Выбрать все", command=self._select_all_profiles).pack(side="left", padx=2)

        actions = ttk.Frame(parent)
        actions.pack(fill="x", padx=10, pady=5)
        self.btn_start = ttk.Button(actions, text="Запустить", command=self._on_start)
        self.btn_start.pack(side="left", padx=4)
        self.btn_stop = ttk.Button(actions, text="Остановить", command=self._on_stop, state="disabled")
        self.btn_stop.pack(side="left", padx=4)
        ttk.Button(actions, text="Логин", command=self._on_login).pack(side="left", padx=4)
        ttk.Button(actions, text="Записать макрос", command=self._on_record_macro).pack(side="left", padx=4)

    def _build_settings_tab(self, parent):
        frame = ttk.Frame(parent, padding=10)
        frame.pack(fill="both", expand=True)
        fields = [
            ("Portal ID:", self.var_portal_id),
            ("Макс. пользователей:", self.var_max_users),
            ("Мин. время сессии:", self.var_min_session),
            ("Макс. время сессии:", self.var_max_session),
            ("Старт раб. дня (час):", self.var_work_start),
            ("Конец раб. дня (час):", self.var_work_end),
        ]
        for i, (text, var) in enumerate(fields):
            ttk.Label(frame, text=text).grid(row=i, column=0, sticky="w", pady=4)
            ttk.Entry(frame, textvariable=var, width=20).grid(row=i, column=1, sticky="w")
        ttk.Button(frame, text="Сохранить", command=self._save_settings).grid(row=len(fields), column=0, columnspan=2, pady=10)

    def _build_monitor_tab(self, parent):
        self.log_text = scrolledtext.ScrolledText(parent, state="disabled", wrap="word", font=("Consolas", 9))
        self.log_text.pack(fill="both", expand=True)

    def _setup_logging(self):
        handler = TextHandler(self.log_text)
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
        logging.getLogger().addHandler(handler)
        logging.getLogger().setLevel(logging.INFO)

    def _refresh_profiles(self):
        self.profile_listbox.delete(0, tk.END)
        if config.PROFILE_DIR.exists():
            for d in sorted(os.listdir(config.PROFILE_DIR)):
                if (config.PROFILE_DIR / d).is_dir():
                    self.profile_listbox.insert(tk.END, d)

    def _select_all_profiles(self):
        self.profile_listbox.select_set(0, tk.END)

    def _on_start(self):
        profiles = [self.profile_listbox.get(i) for i in self.profile_listbox.curselection()]
        if not profiles: return messagebox.showwarning("!", "Выберите профили")
        self._apply_settings()
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")
        self._stop_event = asyncio.Event()
        self._loop = asyncio.new_event_loop()
        def _run():
            asyncio.set_event_loop(self._loop)
            self._loop.run_until_complete(run_scheduled(
                profiles=profiles, headless=self.var_headless.get(),
                record_video=self.var_record_video.get(),
                slow_mo=self.var_slow_mo_val.get() if self.var_slow_mo.get() else 0,
                screenshot_on_error=self.var_screenshot.get(),
                loop=self.var_loop_mode.get(), stop_event=self._stop_event
            ))
            self.root.after(0, self._on_finished)
        threading.Thread(target=_run, daemon=True).start()

    def _on_stop(self):
        if self._stop_event: self._stop_event.set()

    def _on_finished(self):
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled")

    def _apply_settings(self):
        config.HUBSPOT_PORTAL_ID = self.var_portal_id.get()
        config.MAX_CONCURRENT_USERS = self.var_max_users.get()
        config.MIN_SESSION_TIME = self.var_min_session.get()
        config.MAX_SESSION_TIME = self.var_max_session.get()
        config.WORK_HOUR_START = self.var_work_start.get()
        config.WORK_HOUR_END = self.var_work_end.get()
        config.HEADLESS = self.var_headless.get()

    def _save_settings(self):
        self._apply_settings()
        messagebox.showinfo("OK", "Настройки применены")

    def _on_login(self):
        sel = self.profile_listbox.curselection()
        name = self.profile_listbox.get(sel[0]) if sel else simpledialog.askstring("Логин", "Имя профиля:")
        if not name: return
        def _do():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._login_flow(name))
            self.root.after(0, self._refresh_profiles)
        threading.Thread(target=_do, daemon=True).start()

    async def _login_flow(self, profile_name):
        from playwright.async_api import async_playwright
        from utils.browser_utils import create_persistent_context
        from utils.credentials import save_credentials
        
        save_creds = messagebox.askyesno("Креденшалы", "Сохранить email/пароль для авто-входа?")
        email, pwd = "", ""
        if save_creds:
            email = simpledialog.askstring("Email", "HubSpot Email:")
            pwd = simpledialog.askstring("Пароль", "HubSpot Password:", show="*")
        
        logger.info(f"Логин для {profile_name}...")
        async with async_playwright() as p:
            context, page = await create_persistent_context(p, profile_name, headless=False)
            await page.goto(config.HUBSPOT_BASE_URL)
            logger.info("Авторизуйтесь и закройте браузер.")
            try: await page.wait_for_timeout(3600000)
            except: pass
            await context.close()
        
        if save_creds and email and pwd:
            save_credentials(profile_name, email, pwd)
        logger.info(f"Профиль {profile_name} готов.")

    def _on_record_macro(self):
        sel = self.profile_listbox.curselection()
        if not sel: return messagebox.showwarning("!", "Выберите профиль")
        mname = simpledialog.askstring("Макрос", "Имя макроса:")
        if mname:
            threading.Thread(target=lambda: asyncio.run(record_macro(self.profile_listbox.get(sel[0]), mname)), daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = SimulatorGUI(root)
    root.mainloop()
