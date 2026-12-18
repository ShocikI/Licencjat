
import tkinter as tk
from tkinter import ttk
import copy

class ExperimentConfigPanel(ttk.LabelFrame):

    def __init__(self, parent):
        super().__init__(
            parent,
            text="Konfiguracja eksperymentu",
            padding=10
        )

        self.configuration = {}
        self.variables = {}
        self.original_types = {}

        self.create_widgets()

    def create_widgets(self):

        # Przewijany obszar
        self.canvas = tk.Canvas(
            self,
            highlightthickness=0
        )

        self.scrollbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview
        )

        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )

        self.canvas.configure(
            yscrollcommand=self.scrollbar.set
        )

        self.canvas.bind(
            "<Configure>",
            self.on_canvas_resize
        )

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.scrollbar.pack(
            side="right",
            fill="y"
        )

    def on_canvas_resize(self, event):

        self.canvas.itemconfigure(
            self.canvas_window,
            width=event.width
        )

    def load_configuration(self, config, experiment_name=None):

        self.configuration = config.copy()
        self.variables.clear()
        self.original_types.clear()

        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        if experiment_name is None:
            experiment_name = config.get(
                "experiment_name",
                "Nieznany eksperyment"
            )

        ttk.Label(
            self.scrollable_frame,
            text=experiment_name,
            font=("Arial", 12, "bold")
        ).pack(
            anchor="w",
            pady=(5, 15)
        )

        self.create_fields(
            self.scrollable_frame,
            config
        )

    def create_fields(self, parent, data, path=()):

        for key, value in data.items():

            current_path = path + (key,)

            # Zagnieżdżony słownik
            if isinstance(value, dict):

                section = ttk.LabelFrame(
                    parent,
                    text=key.replace("_", " ").capitalize(),
                    padding=10
                )

                section.pack(
                    fill="x",
                    pady=8
                )

                self.create_fields(
                    section,
                    value,
                    current_path
                )

            # Wartość logiczna
            elif isinstance(value, bool):

                variable = tk.BooleanVar(value=value)

                self.variables[current_path] = variable
                self.original_types[current_path] = bool

                ttk.Checkbutton(
                    parent,
                    text=key.replace("_", " ").capitalize(),
                    variable=variable
                ).pack(
                    anchor="w",
                    pady=4
                )

            # Pozostałe wartości
            else:

                row = ttk.Frame(parent)

                row.pack(
                    fill="x",
                    pady=4
                )

                ttk.Label(
                    row,
                    text=key.replace("_", " ").capitalize()
                ).pack(
                    anchor="w"
                )

                variable = tk.StringVar(value=str(value))

                self.variables[current_path] = variable
                self.original_types[current_path] = type(value)

                ttk.Entry(
                    row,
                    textvariable=variable
                ).pack(
                    fill="x",
                    expand=True
                )

    def get_configuration(self):

        result = copy.deepcopy(self.configuration)

        for path, variable in self.variables.items():

            value = variable.get()
            original_type = self.original_types[path]

            if original_type == bool:
                converted_value = bool(value)

            elif original_type == int:
                converted_value = int(value)

            elif original_type == float:
                converted_value = float(value)

            else:
                converted_value = value

            current = result

            for key in path[:-1]:
                current = current[key]

            current[path[-1]] = converted_value

        return result

    def clear_configuration(self, message="Wybierz eksperyment z listy."):

        self.configuration = {}
        self.variables.clear()
        self.original_types.clear()

        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        self.status_label.config(text=message)