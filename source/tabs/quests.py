import tkinter as tk
from tkinter import ttk
from ..state import AppState
from ..quests_info import (QUESTS)

class QuestsTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="Quests").grid(
            row=0, column=0, sticky="w", padx=10, pady=5
        )

        
        quest_summary_var = tk.StringVar(
            value="Completed: 0 / 0    In Progress: 0    Not Started: 0"
        )

        ttk.Label(self, textvariable=quest_summary_var).grid(
            row=0, column=0, sticky="e", padx=10, pady=5
        )

        ttk.Separator(self, orient="horizontal").grid(
            row=1, column=0, columnspan=10, sticky="ew", padx=10, pady=5
        )

        # === Scrollable Canvas ===
        style = ttk.Style()
        clam_bg = style.lookup("TFrame", "background")

        canvas = tk.Canvas(
            self,
            highlightthickness=0,
            bg=clam_bg
        )
        scrollbar = ttk.Scrollbar(
            self, orient="vertical", command=canvas.yview)

        scrollable = ttk.Frame(canvas)
        scrollable.columnconfigure(0, weight=1)
        scrollable.bind(
            "<Configure>",
            lambda e: update_scrollregion()
        )

        canvas_window = canvas.create_window((0, 0), window=scrollable, anchor="nw")

        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))

        canvas.configure(yscrollcommand=scrollbar.set)

        # === Update Scroll Region ===
        def update_scrollregion():
            scrollable.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))


        # Scrollable quest list
        canvas.grid(row=2, column=0, sticky="nsew")
        scrollbar.grid(row=2, column=1, sticky="ns")

        # Bottom note
        ttk.Label(self, text="Note: Quests won't update till another save has occurred.", anchor="center").grid(
            row=3, column=0, columnspan=2, sticky="ew", padx=20, pady=5
        )

        # Allow quest list to expand
        self.rowconfigure(2, weight=1)
        self.columnconfigure(0, weight=1)

        # === Mouse wheel support ===

        def _on_mousewheel(event):
            first, last = canvas.yview()

            if first > 0.0 or last < 1.0:
                canvas.yview_scroll(
                    int(-1 * (event.delta / 120)),
                    "units"
                )

        def _bind_mousewheel(event):
            canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind_mousewheel(event):
            canvas.unbind_all("<MouseWheel>")

        canvas.bind("<Enter>", _bind_mousewheel)
        canvas.bind("<Leave>", _unbind_mousewheel)

        # === Toggle helper ===

        def toggle_frame(frame, label=None, title=None):
            if frame.winfo_viewable():
                frame.grid_remove()
                if label and title:
                    label.config(text=f"▶ {title}")
            else:
                frame.grid()
                if label and title:
                    label.config(text=f"▼ {title}")

            update_scrollregion()



        # === Mission Data ===

        mission_header = ttk.Label(
            scrollable,
            text="Mission Data",
            font=("Segoe UI", 10, "bold")
        )
        mission_header.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(8, 4)
        )

        mission_frame = ttk.Frame(scrollable)
        mission_frame.grid(
            row=1,
            column=0,
            sticky="w",
            padx=30
        )

        mission_separator = ttk.Separator(
            scrollable,
            orient="horizontal"
        )
        mission_separator.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=15,
            pady=8
        )

        def render_mission(mission, parent, row, depth=0):
            """Display a mission and its nested missions."""
            name = mission.get("name") or "Unknown Mission"
            status = mission.get("status", "Unknown")
            completed = mission.get("completed", False)
            contact = mission.get("contact")
            objectives = mission.get("objectives", {})
            children = mission.get("children", [])

            indent = depth * 20

            # Mission name and status
            if completed:
                status_text = "Completed = Yes"
            else:
                status_text = f"Status: {status}"

            ttk.Label(
                parent,
                text=f"{name}    [{status_text}]",
                font=("Segoe UI", 9, "bold")
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=(indent, 5),
                pady=(4, 1)
            )

            row += 1

            # Contact
            if contact:
                ttk.Label(
                    parent,
                    text=f"Contact: {contact}"
                ).grid(
                    row=row,
                    column=0,
                    sticky="w",
                    padx=(indent + 15, 5)
                )
                row += 1

            # Mission type
            mission_type = mission.get("type")

            if mission_type:
                ttk.Label(
                    parent,
                    text=f"Type: {mission_type}"
                ).grid(
                    row=row,
                    column=0,
                    sticky="w",
                    padx=(indent + 15, 5)
                )
                row += 1

            # Current objectives
            if objectives:
                ttk.Label(
                    parent,
                    text="Current Objectives:",
                    font=("Segoe UI", 9, "bold")
                ).grid(
                    row=row,
                    column=0,
                    sticky="w",
                    padx=(indent + 15, 5),
                    pady=(3, 0)
                )
                row += 1

                for objective, resource in objectives.items():
                    ttk.Label(
                        parent,
                        text=f"• {objective}",
                        wraplength=600
                    ).grid(
                        row=row,
                        column=0,
                        sticky="w",
                        padx=(indent + 30, 5),
                        pady=1
                    )
                    row += 1

                    ttk.Label(
                        parent,
                        text=resource,
                        wraplength=600,
                        foreground="gray"
                    ).grid(
                        row=row,
                        column=0,
                        sticky="w",
                        padx=(indent + 45, 5),
                        pady=(0, 2)
                    )
                    row += 1

            elif status == "kMS_Active":
                ttk.Label(
                    parent,
                    text="No current objectives."
                ).grid(
                    row=row,
                    column=0,
                    sticky="w",
                    padx=(indent + 15, 5)
                )
                row += 1

            # Nested missions
            for child in children:
                row = render_mission(
                    child,
                    parent,
                    row,
                    depth + 1
                )

            return row

        def refresh_missions(*_):
            """Refresh the Mission Data section after loading a save."""
            for widget in mission_frame.winfo_children():
                widget.destroy()

            missions = AppState.missions

            if not missions:
                ttk.Label(
                    mission_frame,
                    text="No Mission data loaded."
                ).grid(
                    row=0,
                    column=0,
                    sticky="w"
                )
                return

            render_mission(
                missions,
                mission_frame,
                row=0
            )

        # Update when a save is loaded.
        if AppState.missions_var is not None:
            AppState.missions_var.trace_add(
                "write",
                refresh_missions
            )

        refresh_missions()

        # === Quest Status Helper ===

        def get_quest_status(data):
            """
            Determine quest status using completed mission IDs first,
            then fall back to the existing quest flags.
            """

            mission_id = data.get("mission_id")

            # Completed mission IDs take priority.
            if mission_id:
                if mission_id in AppState.completed_primary_missions:
                    return "completed"

                if mission_id in AppState.completed_secondary_missions:
                    return "completed"

            # Fall back to the existing quest flag system.
            flags = data.get("flags", {})

            started = flags.get("started", [])
            completed = flags.get("completed", [])
            accomplished = AppState.quest_flags

            if completed and all(
                flag in accomplished for flag in completed
            ):
                return "completed"

            if any(flag in accomplished for flag in started):
                return "in_progress"

            if not started and not completed:
                return "todo"

            return "not_started"

        # === Build Quest Log ===
        total_quests = sum(len(quests) for quests in QUESTS.values())

        def update_quest_summary():
            completed = 0
            in_progress = 0
            not_started = 0

            for world, quests in QUESTS.items():
                for quest_name, data in quests.items():

                    status = get_quest_status(data)

                    if status == "completed":
                        completed += 1
                    elif status == "in_progress":
                        in_progress += 1
                    else:
                        not_started += 1

            quest_summary_var.set(
                f"Completed: {completed} / {total_quests}    "
                f"In Progress: {in_progress}    "
                f"Not Started: {not_started}"
            )

        update_quest_summary()

        row = 3

        for world, quests in QUESTS.items():
            # ----- World header -----
            world_lbl = ttk.Label(
                scrollable,
                text=world,
                font=("Segoe UI", 10, "bold")
            )
            world_lbl.grid(
                row=row,
                column=0,
                sticky="w",
                padx=15,
                pady=(8, 4)
            )
            row += 1

            for quest_type in ("Main", "Side"):
                type_lbl = ttk.Label(
                    scrollable,
                    text=f"{quest_type} Quests",
                    font=("Segoe UI", 9, "bold")
                )
                type_lbl.grid(
                    row=row,
                    column=0,
                    sticky="w",
                    padx=25,
                    pady=(5, 3)
                )
                row += 1
                
                for quest_name, data in quests.items():
                    if data.get("questtype") != quest_type:
                        continue

                    # ----- Quest header -----
                    quest_lbl = ttk.Label(
                        scrollable,
                        text=f"▶ {quest_name}",
                        cursor="hand2",
                        font=("Segoe UI", 9, "bold")
                    )
                    quest_lbl.grid(
                        row=row,
                        column=0,
                        sticky="w",
                        padx=40,
                        pady=2
                    )

                    # ----- Status -----
                    status_var = tk.StringVar(value="❌ Not Started")

                    status_lbl = ttk.Label(
                        scrollable,
                        textvariable=status_var
                    )
                    status_lbl.grid(
                        row=row,
                        column=1,
                        sticky="e",
                        padx=30,
                        pady=2
                    )

                    quest_frame = ttk.Frame(scrollable)
                    quest_frame.grid(
                        row=row + 1,
                        column=0,
                        sticky="w",
                        padx=50
                    )

                    # Collapsed by default
                    quest_frame.grid_remove()

                    quest_lbl.bind(
                        "<Button-1>",
                        lambda e, f=quest_frame, l=quest_lbl, t=quest_name:
                            toggle_frame(f, l, t)
                    )

                    row += 2

                    # === Quest Status ===

                    def make_status_updater(s=status_var, d=data):
                        def inner(*_):
                            status = get_quest_status(d)

                            if status == "completed":
                                s.set("✅ Completed")
                            elif status == "in_progress":
                                s.set("▶ In Progress")
                            elif status == "todo":
                                s.set("📝 TODO")
                            else:
                                s.set("❌ Not Started")

                        def on_status_changed(*_):
                            inner()
                            update_quest_summary()

                        # Refresh when quest flags change.
                        AppState.quest_flags_var.trace_add(
                            "write",
                            on_status_changed
                        )

                        # Refresh when mission data finishes loading.
                        if AppState.missions_var is not None:
                            AppState.missions_var.trace_add(
                                "write",
                                on_status_changed
                            )

                        inner()

                    make_status_updater()

                    # ----- Description -----
                    ttk.Label(
                        quest_frame,
                        text=f"{data.get('description') or 'N/A'}",
                        wraplength=550
                    ).grid(row=0, column=0, sticky="w")

                    # ----- How to complete -----
                    how_to_frame = ttk.Frame(quest_frame)

                    how_to_label = ttk.Label(
                        quest_frame,
                        text="▶ How to complete",
                        cursor="hand2",
                        font=("Segoe UI", 9, "bold")
                    )
                    how_to_label.grid(
                        row=1,
                        column=0,
                        sticky="w",
                        pady=(4, 2)
                    )

                    how_to_frame.grid(
                        row=2,
                        column=0,
                        sticky="w",
                        padx=20
                    )

                    how_to_frame.grid_remove()

                    how_to_label.bind(
                        "<Button-1>",
                        lambda e, f=how_to_frame, l=how_to_label:
                            toggle_frame(f, l, "How to complete")
                    )

                    how_to_steps = data.get("how_to_complete") or []

                    if how_to_steps:
                        for step_index, step in enumerate(how_to_steps):
                            ttk.Label(
                                how_to_frame,
                                text=f"• {step}",
                                wraplength=550
                            ).grid(
                                row=step_index,
                                column=0,
                                sticky="w",
                                pady=1
                            )
                    else:
                        ttk.Label(
                            how_to_frame,
                            text="N/A"
                        ).grid(
                            row=0,
                            column=0,
                            sticky="w"
                        )

                    # ----- Reward -----
                    ttk.Label(
                        quest_frame,
                        text=f"Reward: {data.get('reward') or 'N/A'}",
                        wraplength=550
                    ).grid(
                        row=3,
                        column=0,
                        sticky="w",
                        pady=(2, 2)
                    )

                # This is OUTSIDE the quest_name loop
                if quest_type == "Side":
                    ttk.Separator(
                        scrollable,
                        orient="horizontal"
                    ).grid(
                        row=row,
                        column=0,
                        columnspan=10,
                        sticky="ew",
                        padx=10,
                        pady=10
                    )
                    row += 1

        update_scrollregion()