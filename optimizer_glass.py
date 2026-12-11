import os
import sys
import shutil
import ctypes
import socket
import platform
import subprocess
from datetime import datetime
import tkinter as tk
from tkinter import messagebox

try:
    import customtkinter as ctk
    HAS_CTK = True
except ImportError:
    HAS_CTK = False

try:
    import psutil
except ImportError:
    psutil = None

ACCESS_CODE = "876987"
USER_NAME = "Даниил"


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin():
    try:
        script = os.path.abspath(sys.argv[0])
        params = f'"{script}"'
        res = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
        if res > 32:
            sys.exit(0)
        else:
            messagebox.showwarning(
                "Права администратора",
                "Запрос UAC отклонён. Программа продолжит работу без прав администратора."
            )
    except Exception as e:
        messagebox.showerror("Ошибка UAC", f"Не удалось запросить права администратора:\n{e}")


def enable_windows_glass(hwnd):
    try:
        dwmapi = ctypes.windll.dwmapi
        dark = ctypes.c_int(1)
        dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), ctypes.sizeof(dark))
        corner = ctypes.c_int(2)
        dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner), ctypes.sizeof(corner))
        backdrop = ctypes.c_int(3)
        dwmapi.DwmSetWindowAttribute(hwnd, 38, ctypes.byref(backdrop), ctypes.sizeof(backdrop))
    except Exception:
        pass


if HAS_CTK:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")


class GlassAuthWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("PC Optimizer — Авторизация")
        self.root.geometry("480x330")
        self.root.resizable(False, False)
        self.root.configure(fg_color="#0b0e17")
        self.center_window(480, 330)

        self.root.update_idletasks()
        enable_windows_glass(ctypes.windll.user32.GetParent(self.root.winfo_id()))
        try:
            self.root.attributes("-alpha", 0.96)
        except Exception:
            pass

        card = ctk.CTkFrame(
            self.root,
            corner_radius=24,
            fg_color="#141928",
            border_width=1,
            border_color="#2e3b5e"
        )
        card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.88, relheight=0.84)

        ctk.CTkLabel(
            card,
            text=f"Welcome back, {USER_NAME}",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color="#ffffff"
        ).pack(pady=(32, 6))

        ctk.CTkLabel(
            card,
            text="Введите пароль для прав администратора",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color="#94a3b8"
        ).pack(pady=(0, 20))

        self.entry = ctk.CTkEntry(
            card,
            placeholder_text="Пароль доступа...",
            show="●",
            width=260,
            height=42,
            corner_radius=14,
            font=ctk.CTkFont(family="Segoe UI", size=15),
            justify="center",
            fg_color="#0d111d",
            border_width=1,
            border_color="#3b4c7a"
        )
        self.entry.pack(pady=(0, 8))
        self.entry.focus_set()
        self.entry.bind("<Return>", lambda e: self.check_password())

        self.status_lbl = ctk.CTkLabel(
            card,
            text="",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#f87171"
        )
        self.status_lbl.pack(pady=(2, 8))

        btn = ctk.CTkButton(
            card,
            text="Войти и подтвердить права",
            width=260,
            height=42,
            corner_radius=14,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            fg_color="#3b82f6",
            hover_color="#2563eb",
            command=self.check_password
        )
        btn.pack(pady=(0, 16))

    def center_window(self, w, h):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def check_password(self):
        entered = self.entry.get().strip()
        if entered == ACCESS_CODE:
            if not is_admin():
                self.status_lbl.configure(text="Запрос прав администратора (UAC)...", text_color="#4ade80")
                self.root.update()
                relaunch_as_admin()
            self.root.destroy()
            launch_main_app()
        else:
            self.status_lbl.configure(text="Неверный пароль доступа!", text_color="#f87171")
            self.entry.delete(0, "end")


class GlassOptimizerApp:
    def __init__(self, root):
        self.root = root
        self.admin_status = is_admin()
        status_tag = "ADMIN" if self.admin_status else "USER"
        self.root.title(f"PC Optimizer Glass — {USER_NAME} [{status_tag}]")
        self.root.geometry("1100x690")
        self.root.minsize(960, 620)
        self.root.configure(fg_color="#090d16")

        self.root.update_idletasks()
        enable_windows_glass(ctypes.windll.user32.GetParent(self.root.winfo_id()))
        try:
            self.root.attributes("-alpha", 0.96)
        except Exception:
            pass

        self.nav_buttons = {}
        self.pages = {}

        self.build_ui()
        self.show_page("dashboard")

    def build_ui(self):
        topbar = ctk.CTkFrame(
            self.root,
            height=62,
            corner_radius=18,
            fg_color="#121827",
            border_width=1,
            border_color="#25314d"
        )
        topbar.pack(side="top", fill="x", padx=14, pady=(12, 8))
        topbar.pack_propagate(False)

        ctk.CTkLabel(
            topbar,
            text=f"✨ PC OPTIMIZER GLASS   |   Добро пожаловать, {USER_NAME}",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color="#f8fafc"
        ).pack(side="left", padx=20)

        badge_bg = "#14532d" if self.admin_status else "#7f1d1d"
        badge_border = "#22c55e" if self.admin_status else "#ef4444"
        badge_txt = "🛡️ Права Администратора: АКТИВНЫ" if self.admin_status else "⚠️ Обычный режим (без UAC)"

        badge = ctk.CTkFrame(
            topbar,
            corner_radius=12,
            fg_color=badge_bg,
            border_width=1,
            border_color=badge_border
        )
        badge.pack(side="right", padx=16, pady=12)
        ctk.CTkLabel(
            badge,
            text=badge_txt,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color="#ffffff"
        ).pack(padx=12, pady=4)

        if not self.admin_status:
            ctk.CTkButton(
                topbar,
                text="Запросить Admin",
                width=130,
                height=34,
                corner_radius=12,
                font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
                fg_color="#3b82f6",
                hover_color="#2563eb",
                command=relaunch_as_admin
            ).pack(side="right", padx=4)

        main_body = ctk.CTkFrame(self.root, fg_color="transparent")
        main_body.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        sidebar = ctk.CTkScrollableFrame(
            main_body,
            width=235,
            corner_radius=20,
            fg_color="#111726",
            border_width=1,
            border_color="#24304a"
        )
        sidebar.pack(side="left", fill="y", padx=(0, 12))

        right_col = ctk.CTkFrame(main_body, fg_color="transparent")
        right_col.pack(side="right", fill="both", expand=True)

        self.content_area = ctk.CTkFrame(
            right_col,
            corner_radius=20,
            fg_color="#101522",
            border_width=1,
            border_color="#222d47"
        )
        self.content_area.pack(side="top", fill="both", expand=True, pady=(0, 10))

        log_card = ctk.CTkFrame(
            right_col,
            height=135,
            corner_radius=18,
            fg_color="#111624",
            border_width=1,
            border_color="#232e47"
        )
        log_card.pack(side="bottom", fill="x")
        log_card.pack_propagate(False)

        ctk.CTkLabel(
            log_card,
            text="📋 Журнал действий",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color="#94a3b8"
        ).pack(anchor="w", padx=16, pady=(8, 2))

        self.log_box = ctk.CTkTextbox(
            log_card,
            corner_radius=12,
            fg_color="#0a0e17",
            text_color="#cbd5e1",
            font=ctk.CTkFont(family="Consolas", size=12),
            border_width=1,
            border_color="#1e293b"
        )
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        self.log_box.configure(state="disabled")

        menu_items = [
            ("dashboard", "📊  Мониторинг ПК"),
            ("clean", "🧹  Очистка дисков"),
            ("ram", "🚀  Оптимизация ОЗУ"),
            ("gaming", "🎮  Игровой режим"),
            ("tweaks", "🛠️  Твики Windows"),
            ("services", "⚙️  Службы"),
            ("network", "🌐  Сеть и DNS"),
            ("processes", "📋  Процессы"),
            ("winutils", "🧰  Утилиты Win"),
            ("info", "💻  О системе"),
        ]

        for key, label in menu_items:
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                height=42,
                corner_radius=14,
                anchor="w",
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                fg_color="transparent",
                text_color="#94a3b8",
                hover_color="#1e293b",
                command=lambda k=key: self.show_page(k)
            )
            btn.pack(fill="x", pady=3, padx=4)
            self.nav_buttons[key] = btn

        self.create_pages()
        self.log(f"Сессия запущена для пользователя {USER_NAME}. Права администратора: {'Да' if self.admin_status else 'Нет'}.")

    def log(self, msg):
        now = datetime.now().strftime("%H:%M:%S")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{now}] {msg}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def run_cmd(self, cmd, desc=""):
        try:
            subprocess.Popen(cmd, shell=True)
            self.log(desc if desc else f"Выполнено: {cmd}")
        except Exception as e:
            self.log(f"Ошибка ({cmd}): {e}")

    def show_page(self, key):
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color="#2563eb", text_color="#ffffff")
            else:
                btn.configure(fg_color="transparent", text_color="#94a3b8")

        for k, frame in self.pages.items():
            if k == key:
                frame.pack(fill="both", expand=True, padx=14, pady=14)
            else:
                frame.pack_forget()

        if key == "dashboard":
            self.update_stats()
        elif key == "processes":
            self.refresh_processes()

    def make_glass_card(self, parent, title):
        card = ctk.CTkFrame(
            parent,
            corner_radius=18,
            fg_color="#161d2e",
            border_width=1,
            border_color="#2a3754"
        )
        card.pack(fill="x", pady=7)
        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            text_color="#f1f5f9"
        ).pack(anchor="w", padx=18, pady=(14, 10))
        return card

    def make_glass_btn(self, parent, text, command, fg="#3b82f6", hover="#2563eb"):
        return ctk.CTkButton(
            parent,
            text=text,
            height=38,
            corner_radius=12,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color=fg,
            hover_color=hover,
            command=command
        )

    def create_pages(self):
        p_dash = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["dashboard"] = p_dash

        c1 = self.make_glass_card(p_dash, "📊 Состояние системы в реальном времени")

        self.lbl_cpu = ctk.CTkLabel(c1, text="CPU: загрузка...", font=ctk.CTkFont(size=14), text_color="#e2e8f0")
        self.lbl_cpu.pack(anchor="w", padx=18, pady=(2, 4))
        self.bar_cpu = ctk.CTkProgressBar(c1, height=10, corner_radius=6, progress_color="#3b82f6")
        self.bar_cpu.pack(fill="x", padx=18, pady=(0, 10))
        self.bar_cpu.set(0)

        self.lbl_ram = ctk.CTkLabel(c1, text="RAM: загрузка...", font=ctk.CTkFont(size=14), text_color="#e2e8f0")
        self.lbl_ram.pack(anchor="w", padx=18, pady=(2, 4))
        self.bar_ram = ctk.CTkProgressBar(c1, height=10, corner_radius=6, progress_color="#8b5cf6")
        self.bar_ram.pack(fill="x", padx=18, pady=(0, 10))
        self.bar_ram.set(0)

        self.lbl_disk = ctk.CTkLabel(c1, text="Диск C:: загрузка...", font=ctk.CTkFont(size=14), text_color="#e2e8f0")
        self.lbl_disk.pack(anchor="w", padx=18, pady=(2, 4))
        self.bar_disk = ctk.CTkProgressBar(c1, height=10, corner_radius=6, progress_color="#10b981")
        self.bar_disk.pack(fill="x", padx=18, pady=(0, 14))
        self.bar_disk.set(0)

        c2 = self.make_glass_card(p_dash, "⚡ Быстрые действия")
        row = ctk.CTkFrame(c2, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(0, 14))
        self.make_glass_btn(row, "🔄 Обновить показатели", self.update_stats).pack(side="left", padx=(0, 10))
        self.make_glass_btn(row, "🧹 Быстрая очистка Temp", self.quick_clean_temp, "#16a34a", "#15803d").pack(side="left", padx=(0, 10))
        self.make_glass_btn(row, "🌐 Сброс кэша DNS", lambda: self.run_cmd("ipconfig /flushdns", "Кэш DNS успешно очищен."), "#0284c7", "#0369a1").pack(side="left")

        p_clean = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["clean"] = p_clean

        cc = self.make_glass_card(p_clean, "🧹 Выборочная очистка временных файлов и кэша")
        self.clean_vars = {
            "user_temp": ctk.BooleanVar(value=True),
            "win_temp": ctk.BooleanVar(value=True),
            "prefetch": ctk.BooleanVar(value=False),
            "chrome": ctk.BooleanVar(value=True),
            "edge": ctk.BooleanVar(value=True),
            "dx_cache": ctk.BooleanVar(value=False),
            "recycle": ctk.BooleanVar(value=False),
        }
        options = [
            ("user_temp", r"Временные файлы пользователя (%TEMP%)"),
            ("win_temp", r"Системные временные файлы (C:\Windows\Temp)"),
            ("prefetch", r"Кэш упреждающей выборки (Prefetch)"),
            ("chrome", r"Кэш браузера Google Chrome"),
            ("edge", r"Кэш браузера Microsoft Edge"),
            ("dx_cache", r"Кэш шейдеров DirectX"),
            ("recycle", r"Очистить Корзину Windows"),
        ]
        for key, text in options:
            ctk.CTkCheckBox(
                cc,
                text=text,
                variable=self.clean_vars[key],
                corner_radius=8,
                font=ctk.CTkFont(size=13),
                fg_color="#3b82f6",
                hover_color="#2563eb"
            ).pack(anchor="w", padx=18, pady=4)

        self.make_glass_btn(cc, "🗑️ Запустить выбранную очистку", self.run_selected_cleanup, "#16a34a", "#15803d").pack(anchor="w", padx=18, pady=(12, 16))

        p_ram = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["ram"] = p_ram

        cr = self.make_glass_card(p_ram, "🚀 Управление оперативной памятью")
        ctk.CTkLabel(
            cr,
            text="Сжатие рабочих наборов неактивных процессов и освобождение кэша ОЗУ.",
            font=ctk.CTkFont(size=13),
            text_color="#94a3b8"
        ).pack(anchor="w", padx=18, pady=(0, 12))
        self.make_glass_btn(cr, "⚡ Освободить неиспользуемую ОЗУ", self.optimize_ram).pack(anchor="w", padx=18, pady=(0, 16))

        p_game = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["gaming"] = p_game

        cg = self.make_glass_card(p_game, "🎮 Игровой профиль и электропитание")
        row_g = ctk.CTkFrame(cg, fg_color="transparent")
        row_g.pack(fill="x", padx=18, pady=(0, 14))
        self.make_glass_btn(
            row_g,
            "🔥 Включить «Высокую производительность»",
            lambda: self.run_cmd("powercfg -setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c", "Включена схема: Высокая производительность."),
            "#ea580c", "#c2410c"
        ).pack(side="left", padx=(0, 10))
        self.make_glass_btn(
            row_g,
            "⚡ Разблокировать «Максимальную производительность»",
            lambda: self.run_cmd("powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61", "Добавлена схема: Максимальная производительность."),
            "#dc2626", "#b91c1c"
        ).pack(side="left")

        cg2 = self.make_glass_card(p_game, "🎯 Оптимизация для игр")
        self.make_glass_btn(
            cg2,
            "🚫 Отключить Xbox Game Bar и фоновую запись DVR",
            self.disable_game_dvr
        ).pack(anchor="w", padx=18, pady=(0, 16))

        p_tw = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["tweaks"] = p_tw

        ct = self.make_glass_card(p_tw, "🛠️ Системные твики реестра и интерфейса")
        self.make_glass_btn(ct, "⌨️ Отключить залипание клавиш (Sticky Keys)", self.disable_sticky_keys).pack(anchor="w", padx=18, pady=(0, 8))
        self.make_glass_btn(ct, "⚡ Ускорить отклик меню и интерфейса Windows", self.speedup_ui).pack(anchor="w", padx=18, pady=(0, 8))
        self.make_glass_btn(
            ct,
            "🔄 Перезапустить Проводник (explorer.exe)",
            lambda: self.run_cmd("taskkill /f /im explorer.exe && start explorer.exe", "Проводник перезапущен."),
            "#475569", "#334155"
        ).pack(anchor="w", padx=18, pady=(0, 16))

        p_srv = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["services"] = p_srv

        cs = self.make_glass_card(p_srv, "⚙️ Быстрое управление службами Windows (нужны права Admin)")
        services_list = [
            ("SysMain", "SysMain (Superfetch — предзагрузка в ОЗУ)"),
            ("DiagTrack", "DiagTrack (Телеметрия и диагностика)"),
            ("WSearch", "Windows Search (Индексирование поиска)"),
            ("Spooler", "Spooler (Диспетчер очереди печати)"),
            ("XblGameSave", "XblGameSave (Сохранения Xbox Live)"),
        ]
        for srv_name, srv_title in services_list:
            r = ctk.CTkFrame(cs, fg_color="#111726", corner_radius=12)
            r.pack(fill="x", padx=18, pady=4)
            ctk.CTkLabel(r, text=srv_title, font=ctk.CTkFont(size=13), text_color="#e2e8f0").pack(side="left", padx=12, pady=8)
            self.make_glass_btn(
                r, "Стоп",
                lambda s=srv_name: self.run_cmd(f"sc stop {s}", f"Остановка службы {s}..."),
                "#dc2626", "#b91c1c"
            ).pack(side="right", padx=(4, 10), pady=6)
            self.make_glass_btn(
                r, "Старт",
                lambda s=srv_name: self.run_cmd(f"sc start {s}", f"Запуск службы {s}..."),
                "#16a34a", "#15803d"
            ).pack(side="right", padx=4, pady=6)
        ctk.CTkFrame(cs, height=8, fg_color="transparent").pack()

        p_net = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["network"] = p_net

        cn = self.make_glass_card(p_net, "🌐 Диагностика и ускорение сети")
        self.make_glass_btn(cn, "🧹 Очистить DNS-кэш (ipconfig /flushdns)", lambda: self.run_cmd("ipconfig /flushdns", "Кэш DNS очищен.")).pack(anchor="w", padx=18, pady=(0, 8))
        self.make_glass_btn(
            cn, "🔄 Сбросить Winsock и стек TCP/IP",
            lambda: self.run_cmd("netsh winsock reset && netsh int ip reset", "Сброс Winsock и TCP/IP выполнен."),
            "#d97706", "#b45309"
        ).pack(anchor="w", padx=18, pady=(0, 8))
        self.make_glass_btn(
            cn, "📡 Проверить пинг до Cloudflare (1.1.1.1)",
            lambda: self.run_cmd("start cmd /k ping 1.1.1.1 -n 6", "Запущена проверка пинга 1.1.1.1."),
            "#0284c7", "#0369a1"
        ).pack(anchor="w", padx=18, pady=(0, 16))

        p_proc = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["processes"] = p_proc

        cp = self.make_glass_card(p_proc, "📋 Топ процессов по потреблению ОЗУ")
        self.proc_box = ctk.CTkTextbox(
            cp,
            height=220,
            corner_radius=12,
            fg_color="#0b0f19",
            text_color="#e2e8f0",
            font=ctk.CTkFont(family="Consolas", size=12),
            border_width=1,
            border_color="#25314d"
        )
        self.proc_box.pack(fill="x", padx=18, pady=(0, 10))
        row_p = ctk.CTkFrame(cp, fg_color="transparent")
        row_p.pack(fill="x", padx=18, pady=(0, 14))
        self.make_glass_btn(row_p, "🔄 Обновить список", self.refresh_processes).pack(side="left", padx=(0, 10))

        self.pid_entry = ctk.CTkEntry(
            row_p,
            placeholder_text="PID процесса",
            width=130,
            height=38,
            corner_radius=12,
            fg_color="#0b0f19",
            border_color="#3b4c7a"
        )
        self.pid_entry.pack(side="left", padx=(0, 8))
        self.make_glass_btn(row_p, "❌ Завершить PID", self.kill_pid, "#dc2626", "#b91c1c").pack(side="left")

        p_ut = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["winutils"] = p_ut

        cu = self.make_glass_card(p_ut, "🧰 Системные инструменты Windows")
        utils = [
            ("Диспетчер задач", "taskmgr"),
            ("Диспетчер устройств", "devmgmt.msc"),
            ("Редактор реестра", "regedit"),
            ("Монитор ресурсов", "resmon"),
            ("Сведения о системе", "msinfo32"),
            ("Диагностика DirectX", "dxdiag"),
            ("Управление дисками", "diskmgmt.msc"),
        ]
        grid_f = ctk.CTkFrame(cu, fg_color="transparent")
        grid_f.pack(fill="x", padx=18, pady=(0, 14))
        for idx, (label, cmd) in enumerate(utils):
            btn = self.make_glass_btn(grid_f, label, lambda c=cmd, l=label: self.run_cmd(f"start {c}", f"Открыто: {l}"), "#334155", "#475569")
            btn.grid(row=idx // 3, column=idx % 3, padx=5, pady=5, sticky="ew")
        for col in range(3):
            grid_f.columnconfigure(col, weight=1)

        cu2 = self.make_glass_card(p_ut, "🩺 Восстановление системных файлов")
        row_u2 = ctk.CTkFrame(cu2, fg_color="transparent")
        row_u2.pack(fill="x", padx=18, pady=(0, 14))
        self.make_glass_btn(
            row_u2, "🔍 Запустить sfc /scannow",
            lambda: self.run_cmd("start cmd /k sfc /scannow", "Запущена проверка системных файлов SFC."),
            "#0284c7", "#0369a1"
        ).pack(side="left", padx=(0, 10))
        self.make_glass_btn(
            row_u2, "🛠️ Восстановление образа DISM",
            lambda: self.run_cmd("start cmd /k DISM /Online /Cleanup-Image /RestoreHealth", "Запущено восстановление DISM."),
            "#0d9488", "#0f766e"
        ).pack(side="left")

        p_info = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.pages["info"] = p_info

        ci = self.make_glass_card(p_info, "💻 Информация об устройстве и сессии")
        info_lines = [
            f"Пользователь: {USER_NAME} ({os.environ.get('USERNAME', 'Unknown')})",
            f"Имя ПК: {socket.gethostname()}",
            f"ОС: {platform.system()} {platform.release()} (Build {platform.version()})",
            f"Архитектура: {platform.machine()}",
            f"Права администратора: {'Активны (Elevated)' if self.admin_status else 'Ограничены (Standard)'}",
            f"Версия Python: {platform.python_version()}",
        ]
        for line in info_lines:
            ctk.CTkLabel(ci, text=line, font=ctk.CTkFont(size=14), text_color="#e2e8f0").pack(anchor="w", padx=18, pady=3)
        ctk.CTkFrame(ci, height=10, fg_color="transparent").pack()

    def update_stats(self):
        if psutil:
            cpu = psutil.cpu_percent(interval=0.1)
            ram = psutil.virtual_memory()
            disk = psutil.disk_usage("C:\\")
            self.lbl_cpu.configure(text=f"CPU: {cpu}% ({psutil.cpu_count()} потоков)")
            self.bar_cpu.set(min(cpu / 100.0, 1.0))

            self.lbl_ram.configure(text=f"RAM: {ram.percent}% — занято {ram.used / (1024**3):.2f} ГБ из {ram.total / (1024**3):.2f} ГБ")
            self.bar_ram.set(min(ram.percent / 100.0, 1.0))

            self.lbl_disk.configure(text=f"Диск C:: {disk.percent}% — свободно {disk.free / (1024**3):.1f} ГБ из {disk.total / (1024**3):.1f} ГБ")
            self.bar_disk.set(min(disk.percent / 100.0, 1.0))
        else:
            total, used, free = shutil.disk_usage("C:\\")
            pct = used / total
            self.lbl_cpu.configure(text="CPU: установите psutil для мониторинга нагрузки")
            self.lbl_disk.configure(text=f"Диск C:: свободно {free / (1024**3):.1f} ГБ из {total / (1024**3):.1f} ГБ")
            self.bar_disk.set(pct)

    def clear_folder(self, path):
        deleted = 0
        if not path or not os.path.exists(path):
            return 0
        for item in os.listdir(path):
            full = os.path.join(path, item)
            try:
                if os.path.isfile(full) or os.path.islink(full):
                    os.unlink(full)
                    deleted += 1
                elif os.path.isdir(full):
                    shutil.rmtree(full, ignore_errors=True)
                    deleted += 1
            except Exception:
                pass
        return deleted

    def quick_clean_temp(self):
        count = self.clear_folder(os.environ.get("TEMP"))
        count += self.clear_folder(r"C:\Windows\Temp")
        self.log(f"Быстрая очистка завершена. Удалено элементов: {count}.")

    def run_selected_cleanup(self):
        total = 0
        local_app = os.environ.get("LOCALAPPDATA", "")
        if self.clean_vars["user_temp"].get():
            total += self.clear_folder(os.environ.get("TEMP"))
        if self.clean_vars["win_temp"].get():
            total += self.clear_folder(r"C:\Windows\Temp")
        if self.clean_vars["prefetch"].get():
            total += self.clear_folder(r"C:\Windows\Prefetch")
        if self.clean_vars["chrome"].get():
            total += self.clear_folder(os.path.join(local_app, r"Google\Chrome\User Data\Default\Cache"))
        if self.clean_vars["edge"].get():
            total += self.clear_folder(os.path.join(local_app, r"Microsoft\Edge\User Data\Default\Cache"))
        if self.clean_vars["dx_cache"].get():
            total += self.clear_folder(os.path.join(local_app, "D3DSCache"))
        if self.clean_vars["recycle"].get():
            try:
                ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x0007)
                self.log("Корзина Windows очищена.")
            except Exception as e:
                self.log(f"Ошибка очистки корзины: {e}")
        self.log(f"Выборочная очистка завершена. Удалено объектов: {total}.")

    def optimize_ram(self):
        if not psutil:
            self.log("Установите psutil для оптимизации ОЗУ.")
            return
        cleaned = 0
        for proc in psutil.process_iter(["pid"]):
            try:
                handle = ctypes.windll.kernel32.OpenProcess(0x001F0FFF, False, proc.info["pid"])
                if handle:
                    ctypes.windll.psapi.EmptyWorkingSet(handle)
                    ctypes.windll.kernel32.CloseHandle(handle)
                    cleaned += 1
            except Exception:
                pass
        self.update_stats()
        self.log(f"Оптимизация ОЗУ завершена. Обработано процессов: {cleaned}.")

    def disable_game_dvr(self):
        cmds = [
            r'reg add "HKCU\System\GameConfigStore" /v GameDVR_Enabled /t REG_DWORD /d 0 /f',
            r'reg add "HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\GameDVR" /v AppCaptureEnabled /t REG_DWORD /d 0 /f'
        ]
        for c in cmds:
            subprocess.run(c, shell=True)
        self.log("Xbox Game Bar и фоновая запись DVR отключены.")

    def disable_sticky_keys(self):
        subprocess.run(r'reg add "HKCU\Control Panel\Accessibility\StickyKeys" /v Flags /t REG_SZ /d 506 /f', shell=True)
        self.log("Залипание клавиш отключено.")

    def speedup_ui(self):
        subprocess.run(r'reg add "HKCU\Control Panel\Desktop" /v MenuShowDelay /t REG_SZ /d 0 /f', shell=True)
        self.log("Задержка отображения меню установлена на 0 мс.")

    def refresh_processes(self):
        self.proc_box.configure(state="normal")
        self.proc_box.delete("1.0", "end")
        if not psutil:
            self.proc_box.insert("end", "Установите psutil для отображения списка процессов.")
            self.proc_box.configure(state="disabled")
            return
        procs = []
        for p in psutil.process_iter(["pid", "name", "memory_info"]):
            try:
                mem_mb = p.info["memory_info"].rss / (1024 * 1024)
                procs.append((mem_mb, p.info["pid"], p.info["name"]))
            except Exception:
                pass
        procs.sort(reverse=True)
        self.proc_box.insert("end", f"{'PID':<8} | {'RAM (MB)':>10} | Имя процесса\n")
        self.proc_box.insert("end", "-" * 52 + "\n")
        for mem_mb, pid, name in procs[:25]:
            self.proc_box.insert("end", f"{pid:<8} | {mem_mb:>10.1f} | {name}\n")
        self.proc_box.configure(state="disabled")

    def kill_pid(self):
        raw = self.pid_entry.get().strip()
        if not raw.isdigit():
            self.log("Введите числовой PID процесса.")
            return
        pid = int(raw)
        try:
            psutil.Process(pid).terminate()
            self.log(f"Процесс PID {pid} завершён.")
            self.pid_entry.delete(0, "end")
            self.refresh_processes()
        except Exception as e:
            self.log(f"Не удалось завершить PID {pid}: {e}")


def launch_main_app():
    if not HAS_CTK:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Не установлена библиотека customtkinter",
            "Для стеклянного интерфейса с закруглениями нужна библиотека customtkinter.\nЗапустите start_glass.bat — он установит её автоматически!"
        )
        return
    main_root = ctk.CTk()
    GlassOptimizerApp(main_root)
    main_root.mainloop()


if __name__ == "__main__":
    if not HAS_CTK:
        launch_main_app()
    elif is_admin():
        launch_main_app()
    else:
        auth_root = ctk.CTk()
        GlassAuthWindow(auth_root)
        auth_root.mainloop()
