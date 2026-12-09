import os
import tkinter as tk
from tkinter import ttk
from .. import saveio
from ..widgets import ImageTooltip
from ..constants import (COSTUME_DISPLAY_NAMES, COSTUME_IMAGES, COSTUME_OPTIONS, COSTUMEPATTERN_IMAGES, COSTUME_PIECES, COSTUMEPATTERN_DIR, COSTUMEPIECE_DIR,NAMES,)

class CostumesTab(ttk.Frame):
    def __init__(self, parent, progress_text_var=None, progress_text_var2=None, progress_text_var3=None):
        super().__init__(parent)

        self.costume_entries = {}
        self.pattern_entries = {}
        self.piece_entries = {}
        self.image_tooltips = []
        self.recipe_images = []
        self.recipe_data = {}

        self.toggle_all_var = tk.StringVar(value="0")
        self.toggle_all_patterns_var = tk.StringVar(value="0")
        self.toggle_all_pieces_var = tk.StringVar(value="0")

        self.progress_text = progress_text_var
        self.pattern_progress_text = progress_text_var2
        self.piece_progress_text = progress_text_var3

        self.missing_costumes_var = tk.StringVar(value="All")
        self.missing_patterns_var = tk.StringVar(value="All")

        self._build_ui()
        self.update_progress()
        self.update_missing_costumes()
        self.update_missing_patterns()

    def _build_ui(self):
        row = 0

        # --------------------------------------------------
        # Costumes
        # --------------------------------------------------

        ttk.Label(self, text="Costumes").grid(
            row=row, column=0, padx=10, pady=5, sticky="w"
        )

        ttk.Checkbutton(self, text="Toggle All", variable=self.toggle_all_var, command=self.toggle_all_costumes).grid(
            row=row, column=1, padx=10, pady=5, sticky="w"
        )

        if self.progress_text is not None:
            ttk.Label(self, textvariable=self.progress_text).grid(
                row=row, column=2, padx=10, pady=5, sticky="w"
            )

        ttk.Separator(self, orient="horizontal").grid(
            row=1, column=0, columnspan=10,
            sticky="ew", padx=10, pady=5
        )

        costumes_per_col = 4
        start_row = 2

        for col in range(20):
            self.columnconfigure(col, weight=0)

        self.columnconfigure(9, weight=1)

        for i, (costume_num, name) in enumerate(COSTUME_DISPLAY_NAMES.items()):
            col = i // costumes_per_col
            item_row = start_row + (i % costumes_per_col)

            var = tk.StringVar(value="0")
            var.trace_add("write", lambda *args: self.on_change())

            check = ttk.Checkbutton(
                self,
                text=name,
                variable=var,
                onvalue="1",
                offvalue="0",
                width=15
            )
            check.grid(
                row=item_row, column=col,
                sticky="w", padx=10, pady=5
            )

            img_path = COSTUME_IMAGES.get(costume_num)

            if img_path and os.path.isfile(img_path):
                tooltip = ImageTooltip(check, img_path)
                self.image_tooltips.append(tooltip)

            self.costume_entries[costume_num] = var

        row = start_row + (
            (len(COSTUME_DISPLAY_NAMES) + costumes_per_col - 1)
            // costumes_per_col
        ) + 1

        ttk.Separator(self, orient="horizontal").grid(
            row=row, column=0, columnspan=10,
            sticky="ew", padx=10, pady=5
        )
        row += 1

        # Missing costumes
        missing_frame = ttk.Frame(self)
        missing_frame.grid(
            row=row, column=0, columnspan=10, sticky="ew"
        )
        missing_frame.columnconfigure(1, weight=1)

        ttk.Label(missing_frame, text="Missing Costumes:").grid(
            row=0, column=0, padx=10, pady=5, sticky="w"
        )

        self.missing_costumes_label = ttk.Label(
            missing_frame,
            textvariable=self.missing_costumes_var,
            anchor="w",
            wraplength=400
        )
        self.missing_costumes_label.grid(
            row=0, column=1, sticky="ew", padx=10, pady=5
        )

        self.bind("<Configure>", self._update_wrap)

        row += 1

        ttk.Separator(self, orient="horizontal").grid(
            row=row, column=0, columnspan=10,
            sticky="ew", padx=10, pady=5
        )
        row += 1

        # --------------------------------------------------
        # Costume Patterns
        # --------------------------------------------------

        ttk.Label(self, text="Costume Patterns").grid(
            row=row, column=0, padx=10, pady=5, sticky="w"
        )

        ttk.Checkbutton(
            self,
            text="Toggle All",
            variable=self.toggle_all_patterns_var,
            command=self.toggle_all_patterns
        ).grid(row=row, column=1, padx=10, pady=5, sticky="w")

        if self.pattern_progress_text is not None:
            ttk.Label(
                self, textvariable=self.pattern_progress_text
            ).grid(row=row, column=2, padx=10, pady=5, sticky="w")

        ttk.Separator(self, orient="horizontal").grid(
            row=row + 1, column=0, columnspan=10,
            sticky="ew", padx=10, pady=5
        )

        patterns_per_col = 4
        start_row = row + 2

        for i, (costume_num, name) in enumerate(
            COSTUME_DISPLAY_NAMES.items()
        ):
            col = i // patterns_per_col
            item_row = start_row + (i % patterns_per_col)

            var = tk.StringVar(value="0")
            var.trace_add("write", lambda *args: self.on_change())

            check = ttk.Checkbutton(
                self,
                text=name,
                variable=var,
                onvalue="1",
                offvalue="0",
                width=15
            )
            check.grid(
                row=item_row, column=col,
                sticky="w", padx=10, pady=5
            )

            img_path = COSTUMEPATTERN_IMAGES.get(costume_num)

            if img_path and os.path.isfile(img_path):
                tooltip = ImageTooltip(check, img_path)
                self.image_tooltips.append(tooltip)

            self.pattern_entries[costume_num] = var

        row = start_row + (
            (len(COSTUME_DISPLAY_NAMES) + patterns_per_col - 1)
            // patterns_per_col
        )
        row += 1

        ttk.Separator(self, orient="horizontal").grid(
            row=row, column=0, columnspan=10,
            sticky="ew", padx=10, pady=5
        )
        row += 1

        # Missing patterns
        missing_frame = ttk.Frame(self)
        missing_frame.grid(
            row=row, column=0, columnspan=10, sticky="ew"
        )
        missing_frame.columnconfigure(1, weight=1)

        ttk.Label(
            missing_frame, text="Missing Patterns:"
        ).grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.missing_patterns_label = ttk.Label(
            missing_frame,
            textvariable=self.missing_patterns_var,
            anchor="w",
            wraplength=400
        )
        self.missing_patterns_label.grid(
            row=0, column=1, sticky="ew", padx=10, pady=5
        )

        row += 1

        ttk.Separator(self, orient="horizontal").grid(
            row=row, column=0, columnspan=10,
            sticky="ew", padx=10, pady=5
        )
        row += 1

        # --------------------------------------------------
        # Costume Recipes
        # --------------------------------------------------

        ttk.Label(self, text="Costume Recipes").grid(
            row=row, column=0, padx=10, pady=5, sticky="w"
        )
        row += 1

        recipe_names = []

        for costume_name, items in COSTUME_PIECES.items():
            pattern = next(
                (
                    (item_id, item_name)
                    for item_id, item_name in items.items()
                    if item_id.startswith("CostumePattern_")
                ),
                None
            )

            pieces = [
                (item_id, item_name)
                for item_id, item_name in items.items()
                if item_id.startswith("CostumePiece_")
            ]

            # Only show recipes with a pattern and three pieces.
            if pattern is not None and len(pieces) == 3:
                self.recipe_data[costume_name] = (pieces, pattern)
                recipe_names.append(costume_name)

        self.recipe_choice = tk.StringVar(
            value=recipe_names[0] if recipe_names else ""
        )

        self.recipe_dropdown = ttk.Combobox(
            self,
            textvariable=self.recipe_choice,
            values=recipe_names,
            state="readonly",
            width=25
        )
        self.recipe_dropdown.grid(
            row=row, column=0, padx=10, pady=5, sticky="w"
        )
        self.recipe_dropdown.bind(
            "<<ComboboxSelected>>",
            self._show_selected_recipe
        )

        row += 1

        self.recipe_display = ttk.LabelFrame(
            self, text="Recipe", padding=8
        )
        self.recipe_display.grid(
            row=row, column=0, columnspan=10,
            sticky="ew", padx=10, pady=5
        )

        for col in range(7):
            self.recipe_display.columnconfigure(col, weight=1)

        self._show_selected_recipe()

    def _show_selected_recipe(self, event=None):
        """Display the selected costume recipe."""

        for child in self.recipe_display.winfo_children():
            child.destroy()

        costume_name = self.recipe_choice.get()

        if costume_name not in self.recipe_data:
            return

        pieces, pattern = self.recipe_data[costume_name]

        # Three costume pieces with plus signs.
        for index, (piece_id, piece_name) in enumerate(pieces):
            piece_filename = (
                piece_id.removeprefix("CostumePiece_").lower()
                + ".png"
            )
            piece_image = os.path.join(
                COSTUMEPIECE_DIR, piece_filename
            )

            self._add_recipe_item(
                self.recipe_display,
                piece_name,
                piece_image,
                row=0,
                col=index * 2
            )

            if index < 2:
                ttk.Label(
                    self.recipe_display,
                    text="+",
                    font=("TkDefaultFont", 16, "bold")
                ).grid(
                    row=0, column=index * 2 + 1, padx=4
                )

        # Equals sign.
        ttk.Label(
            self.recipe_display,
            text="=",
            font=("TkDefaultFont", 16, "bold")
        ).grid(row=0, column=5, padx=4)

        # Resulting costume pattern.
        pattern_id, pattern_name = pattern
        pattern_suffix = pattern_id.removeprefix(
            "CostumePattern_"
        ).lower()

        pattern_image = os.path.join(
            COSTUMEPATTERN_DIR,
            f"costumepattern_{pattern_suffix}.png"
        )

        self._add_recipe_item(
            self.recipe_display,
            pattern_name,
            pattern_image,
            row=0,
            col=6
        )

    def _add_recipe_item(
        self, parent, item_name, image_path, row, col
    ):
        """Display one item image and its name in a recipe."""

        item_frame = ttk.Frame(parent)
        item_frame.grid(
            row=row, column=col,
            padx=4, pady=4, sticky="nsew"
        )

        image_label = ttk.Label(item_frame)
        image_label.pack()

        if image_path and os.path.isfile(image_path):
            try:
                image = tk.PhotoImage(file=image_path)
                image_label.configure(image=image)
                image_label.image = image
                self.recipe_images.append(image)
            except tk.TclError:
                image_label.configure(text="[Image unavailable]")
        else:
            image_label.configure(text="[Image unavailable]")

        ttk.Label(
            item_frame,
            text=item_name,
            wraplength=100,
            justify="center"
        ).pack(pady=(4, 0))

    def _update_wrap(self, event=None):
        width = self.winfo_width()

        if width > 150:
            self.missing_costumes_label.configure(
                wraplength=width - 150
            )

            self.missing_patterns_label.configure(
                wraplength=width - 150
            )

    def update_missing_costumes(self):
        owned = {
            costume_num
            for costume_num, var in self.costume_entries.items()
            if var.get() == "1"
        }

        if not owned:
            self.missing_costumes_var.set("All")
        elif len(owned) == len(self.costume_entries):
            self.missing_costumes_var.set("None")
        else:
            missing = [
                name
                for costume_num, name in COSTUME_DISPLAY_NAMES.items()
                if costume_num not in owned
            ]
            self.missing_costumes_var.set(", ".join(missing))

    def update_missing_patterns(self):
        owned = {
            costume_num
            for costume_num, var in self.pattern_entries.items()
            if var.get() == "1"
        }

        if not owned:
            self.missing_patterns_var.set("All")
        elif len(owned) == len(self.pattern_entries):
            self.missing_patterns_var.set("None")
        else:
            missing = [
                name
                for costume_num, name in COSTUME_DISPLAY_NAMES.items()
                if costume_num in self.pattern_entries
                and costume_num not in owned
            ]
            self.missing_patterns_var.set(", ".join(missing))

    def toggle_all_costumes(self):
        val = self.toggle_all_var.get()

        for var in self.costume_entries.values():
            var.set(val)

        self.on_change()

    def toggle_all_patterns(self):
        val = self.toggle_all_patterns_var.get()

        for var in self.pattern_entries.values():
            var.set(val)

        self.on_change()

    def toggle_all_pieces(self):
        val = self.toggle_all_pieces_var.get()

        for var in self.piece_entries.values():
            var.set(val)

        self.on_change()

    def update_progress(self):
        for entries, progress_var in (
            (self.costume_entries, self.progress_text),
            (self.pattern_entries, self.pattern_progress_text),
            (self.piece_entries, self.piece_progress_text),
        ):
            if progress_var is None:
                continue

            total = len(entries)
            collected = sum(
                1 for var in entries.values() if var.get() == "1"
            )
            percent = (
                (collected / total) * 100 if total > 0 else 0
            )

            progress_var.set(
                f"{collected} / {total} ({percent:.0f}%)"
            )

    def on_change(self, event=None):
        self.update_progress()
        self.update_missing_costumes()
        self.update_missing_patterns()
