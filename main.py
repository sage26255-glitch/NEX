
import sqlite3
from pathlib import Path
from datetime import datetime

import customtkinter as ctk
from tkinter import messagebox
from winotify import Notification, audio

from core.database import (
    DATABASE,
    initialize_database,
    get_statistics,
    add_reminder,
    get_reminders,
    get_due_reminders,
    mark_notification_sent,
    complete_reminder,
    delete_reminder,
    create_backup,
    get_backups,
    get_last_backup,
)

# =========================================================
# NEX. | MADE BY SAGE TECH
# VERSION 1.0 — EMBER COMMAND CENTER
# BACKUP & RECOVERY INTEGRATION
# =========================================================

ctk.set_appearance_mode("dark")

# =========================================================
# NEX. | MADE BY SAGE TECH
# VERSION 1.0 — EMBER COMMAND CENTER
# =========================================================

ctk.set_appearance_mode("dark")

BASE_DIR = Path(__file__).resolve().parent

app = ctk.CTk()
app.title("NEX. | MADE BY SAGE TECH")

ICON_PATH = BASE_DIR / "NEX_ember_X_icon.ico"

if ICON_PATH.exists():
    app.iconbitmap(str(ICON_PATH))

app.geometry("1250x800")
app.minsize(1050, 700)
app.configure(fg_color="#09090B")

DATABASE_PATH = DATABASE

DATABASE_PATH = DATABASE

# =========================================================
# THEME
# =========================================================

BG = "#09090B"
SIDEBAR = "#101014"
PANEL = "#141419"
PANEL_LIGHT = "#1B1B21"
PANEL_HOVER = "#25252D"

EMBER = "#FF4D00"
ORANGE = "#FF7A18"
EMBER_DARK = "#35190F"
EMBER_BORDER = "#713016"

WHITE = "#F5F5F7"
GREY = "#92929B"
MUTED = "#62626C"
BORDER = "#292930"
RED = "#FF5C5C"

FONT = "Segoe UI"

current_page = "dashboard"
navigation_buttons = {}
notification_enabled = True

total_value = None
completed_value = None
upcoming_value = None

# =========================================================
# DATABASE
# =========================================================

def get_local_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_extra_tables():

    with get_local_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                event_date TEXT NOT NULL,
                notes TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO app_settings
            (setting_key, setting_value)
            VALUES ('notifications_enabled', '1')
        """)


def load_notification_setting():

    global notification_enabled

    with get_local_connection() as connection:

        result = connection.execute("""
            SELECT setting_value
            FROM app_settings
            WHERE setting_key = 'notifications_enabled'
        """).fetchone()

    notification_enabled = result is None or result[0] == "1"


def save_notification_setting(enabled):

    global notification_enabled
    notification_enabled = enabled

    with get_local_connection() as connection:

        connection.execute("""
            INSERT OR REPLACE INTO app_settings
            (setting_key, setting_value)
            VALUES ('notifications_enabled', ?)
        """, ("1" if enabled else "0",))


def update_reminder(reminder_id, title, date, time):

    with get_local_connection() as connection:

        connection.execute("""
            UPDATE reminders
            SET title = ?,
                reminder_date = ?,
                reminder_time = ?,
                notification_sent = 0
            WHERE id = ?
        """, (title, date, time, reminder_id))


def get_events():

    with get_local_connection() as connection:

        return connection.execute("""
            SELECT id, title, event_date, notes
            FROM events
            ORDER BY event_date ASC
        """).fetchall()


def add_event(title, event_date, notes):

    with get_local_connection() as connection:

        connection.execute("""
            INSERT INTO events (title, event_date, notes)
            VALUES (?, ?, ?)
        """, (title, event_date, notes))


def delete_event(event_id):

    with get_local_connection() as connection:

        connection.execute(
            "DELETE FROM events WHERE id = ?",
            (event_id,)
        )


# IMPORTANT:
# Create the extra tables before the main database
# initialization. This ensures the database is ready
# before settings are loaded or the app starts.

initialize_extra_tables()
initialize_database()
load_notification_setting()

# =========================================================
# GENERAL HELPERS
# =========================================================

def make_label(
    parent,
    text,
    size=14,
    color=WHITE,
    weight="normal"
):

    return ctk.CTkLabel(
        parent,
        text=text,
        font=ctk.CTkFont(
            family=FONT,
            size=size,
            weight=weight
        ),
        text_color=color
    )


def clear_frame(frame):

    for widget in frame.winfo_children():
        widget.destroy()


def make_button(
    parent,
    text,
    command,
    width=None,
    height=42,
    color=PANEL_LIGHT,
    hover=PANEL_HOVER,
    text_color=WHITE
):

    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width or 120,
        height=height,
        corner_radius=10,
        border_width=0,
        fg_color=color,
        hover_color=hover,
        text_color=text_color,
        font=ctk.CTkFont(
            family=FONT,
            size=12,
            weight="bold"
        )
    )


def make_entry(parent, placeholder="", height=43):

    return ctk.CTkEntry(
        parent,
        height=height,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text=placeholder,
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=13)
    )


def format_date(value):

    try:
        return datetime.strptime(
            value, "%Y-%m-%d"
        ).strftime("%d %b %Y")

    except (ValueError, TypeError):
        return str(value)


def valid_date(value):

    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True

    except (ValueError, TypeError):
        return False


def show_error(title, error):

    print(title, error)

    messagebox.showerror(
        "NEX.",
        "Something went wrong. Please try again.",
        parent=app
    )


def add_hover_effect(
    widget,
    normal=PANEL_LIGHT,
    hover=PANEL_HOVER
):

    def on_enter(event):

        try:
            widget.configure(fg_color=hover)
        except Exception:
            pass

    def on_leave(event):

        try:
            widget.configure(fg_color=normal)
        except Exception:
            pass

    widget.bind("<Enter>", on_enter)
    widget.bind("<Leave>", on_leave)


def make_form_label(parent, text):

    make_label(
        parent, text.upper(), 10, GREY, "bold"
    ).pack(anchor="w", pady=(13, 6))


# =========================================================
# NOTIFICATIONS
# =========================================================

def send_windows_notification(title, message):

    notification = Notification(
        app_id="NEX. | MADE BY SAGE TECH",
        title=title,
        msg=message,
        duration="short"
    )

    notification.set_audio(audio.Default, loop=False)
    notification.show()


def test_notification():

    try:

        send_windows_notification(
            "NEX. is working",
            "Your notifications are ready."
        )

        messagebox.showinfo(
            "NEX.",
            "Test notification submitted to Windows.",
            parent=app
        )

    except Exception as error:
        show_error("Notification error:", error)


def check_due_notifications():

    if notification_enabled:

        try:

            for reminder in get_due_reminders():

                reminder_id, title, date, time = reminder

                try:

                    send_windows_notification(
                        "NEX. | Reminder due",
                        f"It's time for: {title}"
                    )

                    mark_notification_sent(reminder_id)

                    print("Notification submitted:", title)

                except Exception as error:
                    print("Notification error:", error)

        except Exception as error:
            print("Scheduler error:", error)

    app.after(5000, check_due_notifications)


# =========================================================
# REMINDER ACTIONS
# =========================================================

def mark_as_completed(reminder_id):

    try:

        complete_reminder(reminder_id)
        refresh_current_page()

    except Exception as error:
        show_error("Completion error:", error)


def remove_reminder(reminder_id):

    confirmed = messagebox.askyesno(
        "Delete reminder",
        "Are you sure you want to delete this reminder?",
        parent=app
    )

    if not confirmed:
        return

    try:

        delete_reminder(reminder_id)
        refresh_current_page()

    except Exception as error:
        show_error("Delete error:", error)


def remove_event(event_id):

    confirmed = messagebox.askyesno(
        "Delete event",
        "Delete this event permanently?",
        parent=app
    )

    if not confirmed:
        return

    try:

        delete_event(event_id)
        render_events()

    except Exception as error:
        show_error("Event error:", error)


def refresh_current_page():

    refresh_statistics()

    pages = {
        "dashboard": render_dashboard,
        "reminders": render_reminders,
        "schedule": render_schedule,
        "events": render_events,
        "settings": render_settings
    }

    renderer = pages.get(current_page)

    if renderer:
        renderer()


# =========================================================
# STATISTICS
# =========================================================

def refresh_statistics():

    try:

        total, completed, upcoming = get_statistics()

        if total_value is not None and total_value.winfo_exists():
            total_value.configure(text=str(total))

        if completed_value is not None and completed_value.winfo_exists():
            completed_value.configure(text=str(completed))

        if upcoming_value is not None and upcoming_value.winfo_exists():
            upcoming_value.configure(text=str(upcoming))

    except Exception as error:
        print("Statistics error:", error)


# =========================================================
# REMINDER WINDOW
# =========================================================

def reminder_window(reminder=None):

    editing = reminder is not None

    window = ctk.CTkToplevel(app)

    window.title(
        "Edit Reminder" if editing else "Create Reminder"
    )

    window.geometry("470x610")
    window.resizable(False, False)
    window.configure(fg_color=BG)
    window.transient(app)

    make_label(
        window,
        "NEX. / REMINDER EDITOR",
        10, ORANGE, "bold"
    ).pack(anchor="w", padx=32, pady=(25, 5))

    make_label(
        window,
        "Edit your reminder." if editing else "Make it happen.",
        25, WHITE, "bold"
    ).pack(anchor="w", padx=32)

    make_label(
        window,
        "Keep important things within reach.",
        11, GREY
    ).pack(anchor="w", padx=32, pady=(4, 10))

    make_form_label(window, "Reminder title")

    title_entry = make_entry(
        window, "e.g. Study for JAMB"
    )
    title_entry.pack(fill="x", padx=32)

    make_form_label(window, "Date — DD/MM/YYYY")

    date_frame = ctk.CTkFrame(
        window,
        fg_color="transparent"
    )
    date_frame.pack(anchor="w", padx=32)

    def valid_day_month_digits(value):
        return value == "" or (value.isdigit() and len(value) <= 2)

    def valid_year_digits(value):
        return value == "" or (value.isdigit() and len(value) <= 4)

    day_month_validation = (
        window.register(valid_day_month_digits),
        "%P"
    )
    year_validation = (
        window.register(valid_year_digits),
        "%P"
    )

    day_entry = ctk.CTkEntry(
        date_frame,
        width=65,
        height=43,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text="DD",
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=15),
        justify="center",
        validate="key",
        validatecommand=day_month_validation
    )
    day_entry.pack(side="left")

    make_label(
        date_frame, "/", 20, ORANGE, "bold"
    ).pack(side="left", padx=7)

    month_entry = ctk.CTkEntry(
        date_frame,
        width=65,
        height=43,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text="MM",
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=15),
        justify="center",
        validate="key",
        validatecommand=day_month_validation
    )
    month_entry.pack(side="left")

    make_label(
        date_frame, "/", 20, ORANGE, "bold"
    ).pack(side="left", padx=7)

    year_entry = ctk.CTkEntry(
        date_frame,
        width=90,
        height=43,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text="YYYY",
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=15),
        justify="center",
        validate="key",
        validatecommand=year_validation
    )
    year_entry.pack(side="left")


    # Separate hour and minute entries keep the colon permanently visible.
    make_form_label(window, "Time — 24-hour format")

    time_frame = ctk.CTkFrame(
        window,
        fg_color="transparent"
    )
    time_frame.pack(anchor="w", padx=32)

    def valid_time_digits(value):
        return value == "" or (value.isdigit() and len(value) <= 2)

    digit_validation = (
        window.register(valid_time_digits),
        "%P"
    )

    hour_entry = ctk.CTkEntry(
        time_frame,
        width=82,
        height=43,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text="HH",
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=15),
        justify="center",
        validate="key",
        validatecommand=digit_validation
    )
    hour_entry.pack(side="left")

    make_label(
        time_frame, ":", 22, ORANGE, "bold"
    ).pack(side="left", padx=10)

    minute_entry = ctk.CTkEntry(
        time_frame,
        width=82,
        height=43,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text="MM",
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=15),
        justify="center",
        validate="key",
        validatecommand=digit_validation
    )
    minute_entry.pack(side="left")

    make_label(
        window,
        "Enter hours and minutes separately.",
        10, GREY
    ).pack(anchor="w", padx=32, pady=(6, 0))

    error_label = make_label(window, "", 11, RED)
    error_label.pack(anchor="w", padx=32, pady=(10, 0))

    if editing:

        reminder_id, title, date, time, completed = reminder

        title_entry.insert(0, title)

        try:
            stored_day, stored_month, stored_year = date.split("-")[2], date.split("-")[1], date.split("-")[0]
            day_entry.insert(0, stored_day)
            month_entry.insert(0, stored_month)
            year_entry.insert(0, stored_year)
        except (ValueError, IndexError):
            # Leave an invalid legacy date blank so it can be corrected.
            pass

        if time:
            try:
                hour, minute = time.split(":", 1)
                hour_entry.insert(0, hour)
                minute_entry.insert(0, minute)
            except ValueError:
                # Leave malformed legacy time blank so it can be corrected.
                pass

    else:

        now = datetime.now()

        day_entry.insert(0, now.strftime("%d"))
        month_entry.insert(0, now.strftime("%m"))
        year_entry.insert(0, now.strftime("%Y"))
        hour_entry.insert(0, now.strftime("%H"))
        minute_entry.insert(0, now.strftime("%M"))

    def save():

        title = title_entry.get().strip()
        day = day_entry.get().strip()
        month = month_entry.get().strip()
        year = year_entry.get().strip()
        hour = hour_entry.get().strip()
        minute = minute_entry.get().strip()

        if not title:
            error_label.configure(
                text="Enter a reminder title."
            )
            return

        if not (day and month and year):
            error_label.configure(
                text="Enter the day, month and year."
            )
            return

        try:
            date = datetime.strptime(
                f"{day.zfill(2)}/{month.zfill(2)}/{year}",
                "%d/%m/%Y"
            ).strftime("%Y-%m-%d")
        except ValueError:
            error_label.configure(
                text="Enter a valid date: DD/MM/YYYY."
            )
            return

        if bool(hour) != bool(minute):
            error_label.configure(
                text="Enter both hours and minutes, or leave both blank."
            )
            return

        if hour and minute:

            hour_number = int(hour)
            minute_number = int(minute)

            if not 0 <= hour_number <= 23:
                error_label.configure(
                    text="Hours must be between 00 and 23."
                )
                return

            if not 0 <= minute_number <= 59:
                error_label.configure(
                    text="Minutes must be between 00 and 59."
                )
                return

            time = f"{hour_number:02d}:{minute_number:02d}"

        else:
            time = ""

        try:

            if editing:
                update_reminder(
                    reminder_id, title, date, time
                )

            else:
                add_reminder(title, date, time)

            window.destroy()
            refresh_current_page()

        except Exception as error:

            print("Reminder save error:", error)

            error_label.configure(
                text="Could not save. Please try again."
            )

    make_button(
        window,
        "SAVE CHANGES" if editing else "SAVE REMINDER",
        save,
        height=47,
        color=EMBER,
        hover="#D94300"
    ).pack(fill="x", padx=32, pady=(22, 25))

    window.grab_set()
    title_entry.focus()


def create_reminder_window():
    reminder_window()


def edit_reminder_window(reminder):
    reminder_window(reminder)


# =========================================================
# EVENT WINDOW
# =========================================================

def create_event_window():

    window = ctk.CTkToplevel(app)

    window.title("New Event | NEX.")
    window.geometry("450x490")
    window.resizable(False, False)
    window.configure(fg_color=BG)
    window.transient(app)

    make_label(
        window, "NEX. / EVENT EDITOR",
        10, ORANGE, "bold"
    ).pack(anchor="w", padx=30, pady=(25, 5))

    make_label(
        window, "Remember what matters.",
        23, WHITE, "bold"
    ).pack(anchor="w", padx=30)

    make_form_label(window, "Event name")

    title_entry = make_entry(
        window, "e.g. Mum's birthday"
    )
    title_entry.pack(fill="x", padx=30)

    make_form_label(window, "Event date — DD/MM/YYYY")

    date_frame = ctk.CTkFrame(
        window,
        fg_color="transparent"
    )
    date_frame.pack(anchor="w", padx=30)

    def valid_event_day_month_digits(value):
        return value == "" or (value.isdigit() and len(value) <= 2)

    def valid_event_year_digits(value):
        return value == "" or (value.isdigit() and len(value) <= 4)

    event_day_month_validation = (
        window.register(valid_event_day_month_digits),
        "%P"
    )
    event_year_validation = (
        window.register(valid_event_year_digits),
        "%P"
    )

    day_entry = ctk.CTkEntry(
        date_frame,
        width=65,
        height=43,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text="DD",
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=15),
        justify="center",
        validate="key",
        validatecommand=event_day_month_validation
    )
    day_entry.pack(side="left")

    make_label(
        date_frame, "/", 20, ORANGE, "bold"
    ).pack(side="left", padx=7)

    month_entry = ctk.CTkEntry(
        date_frame,
        width=65,
        height=43,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text="MM",
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=15),
        justify="center",
        validate="key",
        validatecommand=event_day_month_validation
    )
    month_entry.pack(side="left")

    make_label(
        date_frame, "/", 20, ORANGE, "bold"
    ).pack(side="left", padx=7)

    year_entry = ctk.CTkEntry(
        date_frame,
        width=90,
        height=43,
        corner_radius=10,
        fg_color=PANEL,
        border_color=BORDER,
        border_width=1,
        text_color=WHITE,
        placeholder_text="YYYY",
        placeholder_text_color=MUTED,
        font=ctk.CTkFont(family=FONT, size=15),
        justify="center",
        validate="key",
        validatecommand=event_year_validation
    )
    year_entry.pack(side="left")

    make_form_label(window, "Notes (optional)")

    notes_entry = make_entry(
        window, "Add a little detail..."
    )
    notes_entry.pack(fill="x", padx=30)

    error_label = make_label(window, "", 11, RED)
    error_label.pack(anchor="w", padx=30, pady=(10, 0))

    def save():

        title = title_entry.get().strip()
        day = day_entry.get().strip()
        month = month_entry.get().strip()
        year = year_entry.get().strip()
        notes = notes_entry.get().strip()

        if not title:
            error_label.configure(
                text="Give your event a name."
            )
            return

        if not (day and month and year):
            error_label.configure(
                text="Enter the day, month and year."
            )
            return

        try:
            date = datetime.strptime(
                f"{day.zfill(2)}/{month.zfill(2)}/{year}",
                "%d/%m/%Y"
            ).strftime("%Y-%m-%d")
        except ValueError:
            error_label.configure(
                text="Enter a valid date: DD/MM/YYYY."
            )
            return

        try:

            add_event(title, date, notes)

            window.destroy()
            render_events()

        except Exception as error:

            print("Event save error:", error)

            error_label.configure(
                text="Could not save this event."
            )

    make_button(
        window,
        "SAVE EVENT",
        save,
        height=46,
        color=EMBER,
        hover="#D94300"
    ).pack(fill="x", padx=30, pady=(22, 25))

    window.grab_set()
    title_entry.focus()


# =========================================================
# APPLICATION LAYOUT
# =========================================================

app.grid_columnconfigure(1, weight=1)
app.grid_rowconfigure(0, weight=1)

sidebar = ctk.CTkFrame(
    app,
    width=240,
    corner_radius=0,
    fg_color=SIDEBAR
)

sidebar.grid(row=0, column=0, sticky="nsew")
sidebar.grid_propagate(False)

make_label(
    sidebar, "NEX.", 42, EMBER, "bold"
).pack(anchor="w", padx=28, pady=(32, 0))

make_label(
    sidebar, "MADE BY SAGE TECH",
    9, GREY, "bold"
).pack(anchor="w", padx=32, pady=(0, 38))

make_label(
    sidebar, "WORKSPACE", 10, MUTED, "bold"
).pack(anchor="w", padx=28, pady=(0, 12))


def sidebar_item(text, page):

    button = ctk.CTkButton(
        sidebar,
        text=text,
        anchor="w",
        height=46,
        corner_radius=10,
        fg_color="transparent",
        hover_color=PANEL_HOVER,
        text_color=GREY,
        border_spacing=12,
        font=ctk.CTkFont(family=FONT, size=13),
        command=lambda: show_page(page)
    )

    button.pack(fill="x", padx=15, pady=4)

    navigation_buttons[page] = button


sidebar_item("⌂     Dashboard", "dashboard")
sidebar_item("▤     Reminders", "reminders")
sidebar_item("◷     Schedule", "schedule")
sidebar_item("◇     Events", "events")
sidebar_item("⚙     Settings", "settings")

ctk.CTkFrame(
    sidebar, height=1, fg_color=BORDER
).pack(fill="x", padx=22, pady=24)

make_label(
    sidebar, "YOUR SPACE", 10, MUTED, "bold"
).pack(anchor="w", padx=28, pady=(0, 10))

make_label(
    sidebar, "A little more organised.", 12, GREY
).pack(anchor="w", padx=28)

footer_side = ctk.CTkFrame(
    sidebar, fg_color="transparent"
)

footer_side.pack(
    side="bottom", fill="x", padx=25, pady=25
)

make_label(
    footer_side, "YOUR REMINDERS.", 10, GREY
).pack(anchor="w")

make_label(
    footer_side, "YOUR CONTROL.",
    10, EMBER, "bold"
).pack(anchor="w", pady=(3, 0))


# =========================================================
# MAIN CONTENT
# =========================================================

content = ctk.CTkFrame(
    app, fg_color=BG, corner_radius=0
)

content.grid(row=0, column=1, sticky="nsew")

content.grid_columnconfigure(0, weight=1)
content.grid_rowconfigure(1, weight=1)

header = ctk.CTkFrame(
    content, fg_color="transparent"
)

header.grid(
    row=0, column=0,
    sticky="ew", padx=42, pady=(27, 12)
)

header.grid_columnconfigure(0, weight=1)

header_title = make_label(
    header, "YOUR PERSONAL WORKSPACE",
    10, ORANGE, "bold"
)

header_title.grid(row=0, column=0, sticky="w")

header_subtitle = make_label(
    header, "Good morning.", 28, WHITE, "bold"
)

header_subtitle.grid(
    row=1, column=0, sticky="w", pady=(5, 0)
)

header_date = make_label(header, "", 11, GREY)

header_date.grid(
    row=2, column=0, sticky="w", pady=(3, 0)
)

clock_label = make_label(
    header, "00:00:00", 22, ORANGE, "bold"
)

clock_label.grid(
    row=0, column=1, sticky="e", padx=(15, 0)
)

clock_caption = make_label(
    header, "LOCAL TIME", 9, MUTED, "bold"
)

clock_caption.grid(
    row=1, column=1, sticky="e", padx=(15, 0)
)

create_header_button = make_button(
    header,
    "+   Create reminder",
    create_reminder_window,
    width=180,
    height=43,
    color=EMBER,
    hover="#D94300"
)

create_header_button.grid(
    row=1, column=2, rowspan=2, padx=(22, 0)
)

page_container = ctk.CTkFrame(
    content, fg_color="transparent"
)

page_container.grid(
    row=1, column=0,
    sticky="nsew", padx=42, pady=(10, 0)
)

page_container.grid_columnconfigure(0, weight=1)
page_container.grid_rowconfigure(0, weight=1)

make_label(
    content,
    "NEX.   /   MADE BY SAGE TECH",
    9, MUTED
).grid(
    row=2, column=0,
    sticky="e", padx=42, pady=(5, 12)
)


# =========================================================
# SHARED UI COMPONENTS
# =========================================================

def stat_card(
    parent,
    column,
    title,
    description,
    accent,
    page
):

    card = ctk.CTkFrame(
        parent,
        fg_color=PANEL,
        corner_radius=15,
        height=132,
        border_width=1,
        border_color=BORDER
    )

    card.grid(
        row=0, column=column,
        sticky="ew", padx=7
    )

    card.grid_propagate(False)

    make_label(
        card, title, 10, GREY, "bold"
    ).pack(anchor="w", padx=18, pady=(16, 0))

    number = make_label(
        card, "0", 32, accent, "bold"
    )

    number.pack(anchor="w", padx=18, pady=(2, 0))

    make_label(
        card, description, 10, GREY
    ).pack(anchor="w", padx=18)

    make_label(
        card, "OPEN →", 9, ORANGE, "bold"
    ).pack(anchor="e", padx=17, pady=(0, 8))

    add_hover_effect(card, PANEL, PANEL_HOVER)

    card.bind(
        "<Button-1>",
        lambda event: show_page(page)
    )

    for child in card.winfo_children():

        child.bind(
            "<Button-1>",
            lambda event: show_page(page)
        )

    return number


def reminder_card(parent, reminder, show_actions=True):

    reminder_id, title, date, time, completed = reminder

    card = ctk.CTkFrame(
        parent,
        fg_color=PANEL_LIGHT,
        corner_radius=12,
        border_width=1,
        border_color=BORDER
    )

    card.pack(fill="x", padx=5, pady=5)
    card.grid_columnconfigure(0, weight=1)

    status_text = (
        "COMPLETED" if completed else "PENDING"
    )

    status_color = GREY if completed else ORANGE

    make_label(
        card,
        title,
        13,
        GREY if completed else WHITE,
        "bold"
    ).grid(
        row=0, column=0,
        sticky="w", padx=15, pady=(11, 2)
    )

    make_label(
        card,
        f"{format_date(date)}   •   {time or 'No time set'}",
        10, GREY
    ).grid(
        row=1, column=0,
        sticky="w", padx=15, pady=(0, 11)
    )

    make_label(
        card, status_text, 9, status_color, "bold"
    ).grid(row=0, column=1, padx=10)

    if show_actions:

        actions = ctk.CTkFrame(
            card, fg_color="transparent"
        )

        actions.grid(
            row=0, column=2,
            rowspan=2, padx=8
        )

        if not completed:

            make_button(
                actions, "✓",
                lambda rid=reminder_id: mark_as_completed(rid),
                width=34,
                height=34,
                color=EMBER_DARK,
                hover=EMBER,
                text_color=ORANGE
            ).pack(side="left", padx=2)

            make_button(
                actions, "Edit",
                lambda item=reminder: edit_reminder_window(item),
                width=48,
                height=34
            ).pack(side="left", padx=2)

        make_button(
            actions, "×",
            lambda rid=reminder_id: remove_reminder(rid),
            width=34,
            height=34,
            color="#302020",
            hover="#713333",
            text_color="#FF7777"
        ).pack(side="left", padx=2)

    add_hover_effect(
        card, PANEL_LIGHT, "#222229"
    )


def empty_state(parent, title, description):

    make_label(
        parent, "◷", 30, EMBER
    ).pack(pady=(35, 5))

    make_label(
        parent, title, 14, WHITE, "bold"
    ).pack()

    make_label(
        parent, description, 11, GREY
    ).pack(pady=(5, 15))


# =========================================================
# DASHBOARD
# =========================================================

def render_dashboard():

    global total_value, completed_value, upcoming_value

    clear_frame(page_container)

    dashboard = ctk.CTkFrame(
        page_container, fg_color="transparent"
    )

    dashboard.grid(row=0, column=0, sticky="nsew")

    dashboard.grid_columnconfigure((0, 1), weight=1)
    dashboard.grid_rowconfigure(2, weight=1)

    hero = ctk.CTkFrame(
        dashboard,
        fg_color="#1A120E",
        corner_radius=17,
        border_width=1,
        border_color="#542710",
        height=150
    )

    hero.grid(
        row=0, column=0,
        columnspan=2, sticky="ew", pady=(0, 18)
    )

    hero.grid_propagate(False)

    make_label(
        hero, "●  NEX. SYSTEM ONLINE",
        10, ORANGE, "bold"
    ).pack(anchor="w", padx=25, pady=(19, 5))

    make_label(
        hero, "Make room for what matters.",
        24, WHITE, "bold"
    ).pack(anchor="w", padx=25)

    make_label(
        hero,
        "Plan ahead. Stay organised. Move with intention.",
        12, GREY
    ).pack(anchor="w", padx=25, pady=(5, 0))

    stats = ctk.CTkFrame(
        dashboard, fg_color="transparent"
    )

    stats.grid(
        row=1, column=0,
        columnspan=2, sticky="ew", pady=(0, 18)
    )

    stats.grid_columnconfigure((0, 1, 2), weight=1)

    total_value = stat_card(
        stats, 0, "TOTAL REMINDERS",
        "Your saved reminders", EMBER, "reminders"
    )

    completed_value = stat_card(
        stats, 1, "COMPLETED",
        "Tasks you've finished", WHITE, "reminders"
    )

    upcoming_value = stat_card(
        stats, 2, "UPCOMING",
        "What's coming next", ORANGE, "schedule"
    )

    refresh_statistics()

    upcoming_panel = ctk.CTkFrame(
        dashboard,
        fg_color=PANEL,
        corner_radius=15,
        border_width=1,
        border_color=BORDER
    )

    upcoming_panel.grid(
        row=2, column=0,
        sticky="nsew", padx=(0, 9)
    )

    make_label(
        upcoming_panel, "Upcoming reminders",
        17, WHITE, "bold"
    ).pack(anchor="w", padx=20, pady=(17, 3))

    make_label(
        upcoming_panel, "Your schedule at a glance.",
        11, GREY
    ).pack(anchor="w", padx=20, pady=(0, 9))

    upcoming_list = ctk.CTkScrollableFrame(
        upcoming_panel,
        fg_color="transparent",
        scrollbar_button_color=EMBER
    )

    upcoming_list.pack(
        fill="both", expand=True,
        padx=12, pady=(0, 12)
    )

    quick = ctk.CTkFrame(
        dashboard,
        fg_color=PANEL,
        corner_radius=15,
        border_width=1,
        border_color=BORDER
    )

    quick.grid(
        row=2, column=1,
        sticky="nsew", padx=(9, 0)
    )

    make_label(
        quick, "Quick actions", 17, WHITE, "bold"
    ).pack(anchor="w", padx=20, pady=(17, 3))

    make_label(
        quick, "Get things moving.", 11, GREY
    ).pack(anchor="w", padx=20, pady=(0, 12))

    make_button(
        quick, "+   Create a reminder",
        create_reminder_window,
        height=44,
        color=EMBER,
        hover="#D94300"
    ).pack(fill="x", padx=18, pady=5)

    make_button(
        quick, "▤   View my reminders",
        lambda: show_page("reminders"),
        height=44
    ).pack(fill="x", padx=18, pady=5)

    make_button(
        quick, "◷   View my schedule",
        lambda: show_page("schedule"),
        height=44
    ).pack(fill="x", padx=18, pady=5)

    make_button(
        quick, "◇   Add an event",
        create_event_window,
        height=44
    ).pack(fill="x", padx=18, pady=5)

    try:

        reminders = get_reminders()

        pending = [
            item for item in reminders
            if item[4] == 0
        ]

        pending.sort(
            key=lambda item: (
                item[2], item[3] or "00:00"
            )
        )

        for item in pending[:8]:

            reminder_card(
                upcoming_list,
                item,
                show_actions=False
            )

        if not pending:

            empty_state(
                upcoming_list,
                "Nothing scheduled yet",
                "Create a reminder and it will appear here."
            )

    except Exception as error:
        print("Dashboard error:", error)


# =========================================================
# REMINDERS PAGE
# =========================================================

def render_reminders():

    clear_frame(page_container)

    page = ctk.CTkFrame(
        page_container, fg_color="transparent"
    )

    page.grid(row=0, column=0, sticky="nsew")

    page.grid_columnconfigure(0, weight=1)
    page.grid_rowconfigure(3, weight=1)

    make_label(
        page, "YOUR REMINDERS", 10, ORANGE, "bold"
    ).grid(row=0, column=0, sticky="w", pady=(5, 4))

    make_label(
        page, "Everything in one place.",
        25, WHITE, "bold"
    ).grid(row=1, column=0, sticky="w", pady=(0, 14))

    toolbar = ctk.CTkFrame(
        page, fg_color="transparent"
    )

    toolbar.grid(
        row=2, column=0,
        sticky="ew", pady=(0, 10)
    )

    toolbar.grid_columnconfigure(0, weight=1)

    search = make_entry(
        toolbar, "Search reminders..."
    )

    search.grid(
        row=0, column=0,
        sticky="ew", padx=(0, 10)
    )

    filter_choice = ctk.CTkSegmentedButton(
        toolbar,
        values=["All", "Pending", "Completed"],
        selected_color=EMBER,
        selected_hover_color="#D94300",
        unselected_color=PANEL,
        unselected_hover_color=PANEL_HOVER,
        text_color=WHITE,
        font=ctk.CTkFont(family=FONT, size=11),
        height=38
    )

    filter_choice.set("All")

    filter_choice.grid(
        row=0, column=1, padx=(0, 10)
    )

    make_button(
        toolbar, "+ New reminder",
        create_reminder_window,
        width=145, height=38,
        color=EMBER, hover="#D94300"
    ).grid(row=0, column=2)

    list_panel = ctk.CTkFrame(
        page,
        fg_color=PANEL,
        corner_radius=15,
        border_width=1,
        border_color=BORDER
    )

    list_panel.grid(
        row=3, column=0, sticky="nsew"
    )

    make_label(
        list_panel, "SAVED REMINDERS",
        10, GREY, "bold"
    ).pack(anchor="w", padx=18, pady=(14, 5))

    reminder_list = ctk.CTkScrollableFrame(
        list_panel,
        fg_color="transparent",
        scrollbar_button_color=EMBER
    )

    reminder_list.pack(
        fill="both", expand=True,
        padx=12, pady=(0, 12)
    )

    def load_list(*args):

        clear_frame(reminder_list)

        query = search.get().strip().lower()
        selected_filter = filter_choice.get()

        try:

            reminders = get_reminders()

            reminders.sort(
                key=lambda item: (
                    item[4],
                    item[2],
                    item[3] or "00:00"
                )
            )

            filtered = []

            for item in reminders:

                matches_search = (
                    query in item[1].lower()
                    or query in item[2].lower()
                    or query in format_date(item[2]).lower()
                )

                matches_filter = (
                    selected_filter == "All"
                    or (
                        selected_filter == "Pending"
                        and item[4] == 0
                    )
                    or (
                        selected_filter == "Completed"
                        and item[4] == 1
                    )
                )

                if matches_search and matches_filter:
                    filtered.append(item)

            if not filtered:

                empty_state(
                    reminder_list,
                    "No matching reminders",
                    "Try another filter or create a new reminder."
                )

                return

            for item in filtered:
                reminder_card(reminder_list, item)

        except Exception as error:
            print("Reminder page error:", error)

    search.bind("<KeyRelease>", load_list)
    filter_choice.configure(command=load_list)

    load_list()


# =========================================================
# SCHEDULE PAGE
# =========================================================

def render_schedule():

    clear_frame(page_container)

    page = ctk.CTkFrame(
        page_container, fg_color="transparent"
    )

    page.grid(row=0, column=0, sticky="nsew")

    page.grid_columnconfigure(0, weight=1)
    page.grid_rowconfigure(2, weight=1)

    make_label(
        page, "YOUR SCHEDULE", 10, ORANGE, "bold"
    ).grid(row=0, column=0, sticky="w", pady=(5, 4))

    make_label(
        page, "What's coming up?",
        25, WHITE, "bold"
    ).grid(row=1, column=0, sticky="w", pady=(0, 14))

    panel = ctk.CTkFrame(
        page,
        fg_color=PANEL,
        corner_radius=15,
        border_width=1,
        border_color=BORDER
    )

    panel.grid(row=2, column=0, sticky="nsew")

    schedule_list = ctk.CTkScrollableFrame(
        panel,
        fg_color="transparent",
        scrollbar_button_color=EMBER
    )

    schedule_list.pack(
        fill="both", expand=True,
        padx=12, pady=12
    )

    try:

        reminders = get_reminders()

        pending = [
            item for item in reminders
            if item[4] == 0
        ]

        pending.sort(
            key=lambda item: (
                item[2], item[3] or "00:00"
            )
        )

        today = datetime.now().strftime("%Y-%m-%d")

        groups = {}

        for item in pending:
            groups.setdefault(item[2], []).append(item)

        if not groups:

            empty_state(
                schedule_list,
                "Your schedule is clear",
                "New reminders will appear here."
            )

            return

        for date in sorted(groups):

            heading = (
                "TODAY" if date == today
                else format_date(date).upper()
            )

            make_label(
                schedule_list,
                heading,
                11,
                ORANGE,
                "bold"
            ).pack(anchor="w", padx=7, pady=(14, 4))

            for item in groups[date]:
                reminder_card(schedule_list, item)

    except Exception as error:
        print("Schedule error:", error)


# =========================================================
# EVENTS PAGE
# =========================================================

def render_events():

    clear_frame(page_container)

    page = ctk.CTkFrame(
        page_container, fg_color="transparent"
    )

    page.grid(row=0, column=0, sticky="nsew")

    page.grid_columnconfigure(0, weight=1)
    page.grid_rowconfigure(2, weight=1)

    make_label(
        page, "IMPORTANT DATES", 10, ORANGE, "bold"
    ).grid(row=0, column=0, sticky="w", pady=(5, 4))

    title_row = ctk.CTkFrame(
        page, fg_color="transparent"
    )

    title_row.grid(
        row=1, column=0,
        sticky="ew", pady=(0, 14)
    )

    title_row.grid_columnconfigure(0, weight=1)

    make_label(
        title_row, "Events & milestones",
        25, WHITE, "bold"
    ).grid(row=0, column=0, sticky="w")

    make_button(
        title_row, "+ Add event",
        create_event_window,
        width=130, height=39,
        color=EMBER, hover="#D94300"
    ).grid(row=0, column=1)

    panel = ctk.CTkFrame(
        page,
        fg_color=PANEL,
        corner_radius=15,
        border_width=1,
        border_color=BORDER
    )

    panel.grid(row=2, column=0, sticky="nsew")

    event_list = ctk.CTkScrollableFrame(
        panel,
        fg_color="transparent",
        scrollbar_button_color=EMBER
    )

    event_list.pack(
        fill="both", expand=True,
        padx=12, pady=12
    )

    try:

        events = get_events()

        today = datetime.now().strftime("%Y-%m-%d")

        if not events:

            empty_state(
                event_list,
                "No events saved yet",
                "Add birthdays, exams and important dates."
            )

            return

        for event_id, title, date, notes in events:

            card = ctk.CTkFrame(
                event_list,
                fg_color=PANEL_LIGHT,
                corner_radius=12,
                border_width=1,
                border_color=BORDER
            )

            card.pack(fill="x", padx=5, pady=5)
            card.grid_columnconfigure(0, weight=1)

            event_status = (
                "TODAY" if date == today
                else format_date(date)
            )

            make_label(
                card, title, 14, WHITE, "bold"
            ).grid(
                row=0, column=0,
                sticky="w", padx=15, pady=(12, 2)
            )

            make_label(
                card, event_status, 10, ORANGE, "bold"
            ).grid(
                row=1, column=0,
                sticky="w", padx=15
            )

            make_label(
                card,
                notes if notes else "No additional notes",
                11, GREY
            ).grid(
                row=2, column=0,
                sticky="w", padx=15, pady=(3, 12)
            )

            make_button(
                card, "×",
                lambda eid=event_id: remove_event(eid),
                width=34,
                height=34,
                color="#302020",
                hover="#713333",
                text_color="#FF7777"
            ).grid(
                row=0, column=1,
                rowspan=3, padx=12
            )

            add_hover_effect(
                card, PANEL_LIGHT, "#222229"
            )

    except Exception as error:
        print("Events page error:", error)


# =========================================================
# BACKUP ACTIONS
# =========================================================

def perform_manual_backup():

    confirmed = messagebox.askyesno(
        "Create backup",
        "Create a new backup of your NEX data now?",
        parent=app
    )

    if not confirmed:
        return

    try:

        backup_path = create_backup("manual")

        print("Manual backup created:", backup_path)

        messagebox.showinfo(
            "Backup successful",
            f"Your backup was created successfully.\n\n"
            f"{backup_path.name}",
            parent=app
        )

        render_settings()

    except Exception as error:

        print("Manual backup error:", error)

        messagebox.showerror(
            "Backup failed",
            "NEX could not create your backup.\n\n"
            "Your original database has not been intentionally changed.\n"
            "Check the terminal for details.",
            parent=app
        )


# =========================================================
# SETTINGS PAGE
# =========================================================

def render_settings():

    clear_frame(page_container)

    page = ctk.CTkScrollableFrame(
        page_container,
        fg_color="transparent",
        scrollbar_button_color=EMBER,
        scrollbar_button_hover_color=ORANGE
    )

    page.grid(row=0, column=0, sticky="nsew")
    page.grid_columnconfigure(0, weight=1)

    make_label(
        page, "PREFERENCES", 10, ORANGE, "bold"
    ).pack(anchor="w", pady=(5, 4))

    make_label(
        page, "Your NEX settings.",
        25, WHITE, "bold"
    ).pack(anchor="w", pady=(0, 18))

    # ---------------------------------------------
    # NOTIFICATIONS
    # ---------------------------------------------

    notification_panel = ctk.CTkFrame(
        page,
        fg_color=PANEL,
        corner_radius=15,
        border_width=1,
        border_color=BORDER
    )

    notification_panel.pack(
        fill="x", pady=(0, 12)
    )

    make_label(
        notification_panel,
        "NOTIFICATIONS",
        10, ORANGE, "bold"
    ).pack(anchor="w", padx=20, pady=(18, 5))

    make_label(
        notification_panel,
        "Windows reminders",
        16, WHITE, "bold"
    ).pack(anchor="w", padx=20)

    make_label(
        notification_panel,
        "Allow NEX. to send reminder notifications while it is running.",
        11, GREY
    ).pack(anchor="w", padx=20, pady=(4, 12))

    def toggle_notifications():

        save_notification_setting(
            notification_switch.get()
        )

    notification_switch = ctk.CTkSwitch(
        notification_panel,
        text="Enable notifications",
        command=toggle_notifications,
        progress_color=EMBER,
        button_color=WHITE,
        button_hover_color=ORANGE,
        font=ctk.CTkFont(family=FONT, size=12)
    )

    notification_switch.pack(
        anchor="w", padx=20, pady=(0, 18)
    )

    if notification_enabled:
        notification_switch.select()
    else:
        notification_switch.deselect()

    make_button(
        notification_panel,
        "Send test notification",
        test_notification,
        width=190,
        height=38
    ).pack(anchor="w", padx=20, pady=(0, 18))

    # ---------------------------------------------
    # BACKUP & RECOVERY
    # ---------------------------------------------

    backup_panel = ctk.CTkFrame(
        page,
        fg_color=PANEL,
        corner_radius=15,
        border_width=1,
        border_color=BORDER
    )

    backup_panel.pack(
        fill="x", pady=12
    )

    make_label(
        backup_panel,
        "DATA PROTECTION",
        10, ORANGE, "bold"
    ).pack(anchor="w", padx=20, pady=(18, 5))

    make_label(
        backup_panel,
        "Backup & Recovery",
        20, WHITE, "bold"
    ).pack(anchor="w", padx=20)

    make_label(
        backup_panel,
        "Protect your reminders and important events.",
        11, GREY
    ).pack(anchor="w", padx=20, pady=(4, 15))

    # Backup statistics

    backup_stats = ctk.CTkFrame(
        backup_panel,
        fg_color=PANEL_LIGHT,
        corner_radius=11
    )

    backup_stats.pack(
        fill="x", padx=18, pady=(0, 12)
    )

    backup_stats.grid_columnconfigure((0, 1), weight=1)

    try:

        backups = get_backups()
        last_backup = get_last_backup()

        backup_count = len(backups)

        if last_backup:

            last_backup_time = datetime.fromtimestamp(
                last_backup.stat().st_mtime
            ).strftime("%d %b %Y  •  %H:%M")

        else:
            last_backup_time = "No backups yet"

    except Exception as error:

        print("Backup information error:", error)

        backup_count = 0
        last_backup_time = "Unavailable"
        backups = []

    make_label(
        backup_stats,
        "AVAILABLE BACKUPS",
        9, GREY, "bold"
    ).grid(
        row=0, column=0,
        sticky="w", padx=15, pady=(13, 2)
    )

    make_label(
        backup_stats,
        str(backup_count),
        24, ORANGE, "bold"
    ).grid(
        row=1, column=0,
        sticky="w", padx=15, pady=(0, 12)
    )

    make_label(
        backup_stats,
        "LAST BACKUP",
        9, GREY, "bold"
    ).grid(
        row=0, column=1,
        sticky="w", padx=15, pady=(13, 2)
    )

    make_label(
        backup_stats,
        last_backup_time,
        12, WHITE, "bold"
    ).grid(
        row=1, column=1,
        sticky="w", padx=15, pady=(0, 12)
    )

    # Backup information

    make_label(
        backup_panel,
        "Automatic daily backups are created when NEX starts.",
        11, GREY
    ).pack(anchor="w", padx=20, pady=(0, 10))

    make_label(
        backup_panel,
        "Your seven most recent daily backups and seven most recent manual backups are retained.",
        10, MUTED
    ).pack(anchor="w", padx=20, pady=(0, 15))

    # Manual backup button

    make_button(
        backup_panel,
        "↻   BACK UP NOW",
        perform_manual_backup,
        height=46,
        color=EMBER,
        hover="#D94300"
    ).pack(
        fill="x", padx=20, pady=(0, 18)
    )

    # Backup history

    history_header = ctk.CTkFrame(
        backup_panel,
        fg_color="transparent"
    )

    history_header.pack(
        fill="x", padx=20, pady=(0, 9)
    )

    make_label(
        history_header,
        "RECENT BACKUPS",
        10, GREY, "bold"
    ).pack(side="left")

    if backups:

        for backup in backups[:7]:

            try:

                backup_time = datetime.fromtimestamp(
                    backup.stat().st_mtime
                ).strftime("%d %b %Y  •  %H:%M")

                if "nex_daily_" in backup.name:
                    backup_type = "AUTOMATIC"
                else:
                    backup_type = "MANUAL"

                history_row = ctk.CTkFrame(
                    backup_panel,
                    fg_color=PANEL_LIGHT,
                    corner_radius=9
                )

                history_row.pack(
                    fill="x", padx=18, pady=3
                )

                history_row.grid_columnconfigure(
                    0, weight=1
                )

                make_label(
                    history_row,
                    backup_type,
                    9, ORANGE, "bold"
                ).grid(
                    row=0, column=0,
                    sticky="w", padx=12, pady=(9, 2)
                )

                make_label(
                    history_row,
                    backup_time,
                    10, GREY
                ).grid(
                    row=1, column=0,
                    sticky="w", padx=12, pady=(0, 9)
                )

            except OSError as error:
                print("Backup history error:", error)

    else:

        make_label(
            backup_panel,
            "No backups available yet.",
            11, GREY
        ).pack(anchor="w", padx=20, pady=(0, 15))

    make_label(
        backup_panel,
        "Backups are stored locally on this computer. They are not cloud backups.",
        10, MUTED
    ).pack(anchor="w", padx=20, pady=(12, 18))

    # ---------------------------------------------
    # ABOUT
    # ---------------------------------------------

    about_panel = ctk.CTkFrame(
        page,
        fg_color=PANEL,
        corner_radius=15,
        border_width=1,
        border_color=BORDER
    )

    about_panel.pack(
        fill="x", pady=12
    )

    make_label(
        about_panel,
        "ABOUT NEX.",
        10, ORANGE, "bold"
    ).pack(anchor="w", padx=20, pady=(18, 5))

    make_label(
        about_panel,
        "NEX. — Your reminders. Your control.",
        16, WHITE, "bold"
    ).pack(anchor="w", padx=20)

    make_label(
        about_panel,
        "Version 1.0  •  MADE BY SAGE TECH",
        11, GREY
    ).pack(anchor="w", padx=20, pady=(5, 18))

    make_label(
        page,
        "NEX. is a local-first application. Your reminders and events are stored on this device.",
        11, GREY
    ).pack(anchor="w", pady=(15, 20))


# =========================================================
# HEADER AND CLOCK
# =========================================================

def update_header():

    now = datetime.now()

    greeting = (
        "Good morning." if now.hour < 12
        else "Good afternoon." if now.hour < 17
        else "Good evening."
    )

    header_subtitle.configure(text=greeting)

    header_date.configure(
        text=now.strftime("%A, %d %B %Y")
    )


def update_clock():

    now = datetime.now()

    clock_label.configure(
        text=now.strftime("%H:%M:%S")
    )

    app.after(1000, update_clock)


# =========================================================
# NAVIGATION
# =========================================================

def show_page(page):

    global current_page

    current_page = page

    for page_name, button in navigation_buttons.items():

        if page_name == page:

            button.configure(
                fg_color=EMBER_DARK,
                text_color=ORANGE,
                font=ctk.CTkFont(
                    family=FONT,
                    size=13,
                    weight="bold"
                )
            )

        else:

            button.configure(
                fg_color="transparent",
                text_color=GREY,
                font=ctk.CTkFont(
                    family=FONT,
                    size=13
                )
            )

    update_header()

    pages = {
        "dashboard": render_dashboard,
        "reminders": render_reminders,
        "schedule": render_schedule,
        "events": render_events,
        "settings": render_settings
    }

    renderer = pages.get(page)

    if renderer:
        renderer()


# =========================================================
# SMART REFRESH
# =========================================================

def scheduled_refresh():

    refresh_statistics()

    app.after(10000, scheduled_refresh)


# =========================================================
# START APPLICATION
# =========================================================

update_header()
update_clock()

show_page("dashboard")

refresh_statistics()

app.after(10000, scheduled_refresh)
app.after(1500, check_due_notifications)

app.mainloop()
