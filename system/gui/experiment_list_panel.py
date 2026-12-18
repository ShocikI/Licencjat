
import os
import tkinter as tk
from tkinter import ttk


class ExperimentListPanel(ttk.LabelFrame):

    REQUIRED_FILES = [
        "instrukcja.txt",
        "dane.csv",
        "konfiguracja.json"
    ]

    def __init__(self, parent, project_dir, on_select=None):
        super().__init__(
            parent,
            text="Dostępne eksperymenty",
            padding=10
        )

        self.project_dir = project_dir
        self.on_select = on_select
        self.experiments = {}
        self.selected_experiment = None
        self.experiment_frames = {}

        self.create_widgets()
        self.refresh_experiments()

    def create_widgets(self):

        # Kontener przewijany
        self.canvas = tk.Canvas(
            self,
            highlightthickness=0
        )

        # Przycisk odswiezania na gorze kolumny
        ttk.Button(
            self,
            text="Odśwież listę",
            command=self.refresh_experiments
        ).pack(
            fill="x",
            pady=(0, 10)
        )
        
        # Informacja o wybranym eksperymencie
        self.status_label = ttk.Label(
            self,
            text="Wybierz eksperyment z listy.",
            wraplength=250,
            justify="left"
        )
        
        self.status_label.pack(
            fill="x",
            pady=(0, 10)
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

    def refresh_experiments(self):

        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        self.experiments.clear()
        self.experiment_frames.clear()
        self.selected_experiment = None

        experiments_dir = os.path.join(
            self.project_dir,
            "eksperymenty"
        )

        if not os.path.isdir(experiments_dir):
            self.status_label.config(
                text="Nie znaleziono katalogu eksperymenty/."
            )
            return

        directories = sorted(
            name for name in os.listdir(experiments_dir)
            if os.path.isdir(
                os.path.join(experiments_dir, name)
            )
        )

        if not directories:
            self.status_label.config(
                text="Nie znaleziono żadnych eksperymentów."
            )
            return

        for name in directories:

            experiment_path = os.path.join(
                experiments_dir,
                name
            )

            missing_files = [
                filename
                for filename in self.REQUIRED_FILES
                if not os.path.isfile(
                    os.path.join(experiment_path, filename)
                )
            ]

            self.experiments[name] = {
                "path": experiment_path,
                "complete": not missing_files,
                "missing_files": missing_files
            }

            self.create_experiment_card(
                name,
                missing_files
            )

        self.status_label.config(
            text="Wybierz eksperyment z listy."
        )

    def create_experiment_card(self, name, missing_files):

        card = ttk.Frame(
            self.scrollable_frame,
            padding=10,
            relief="solid",
            borderwidth=1
        )

        card.pack(
            fill="x",
            pady=4
        )

        self.experiment_frames[name] = card

        title = ttk.Label(
            card,
            text=name,
            font=("Arial", 10, "bold")
        )

        title.pack(anchor="w")

        if missing_files:

            status = ttk.Label(
                card,
                text="Niekompletny",
                foreground="#C47A00"
            )

            status.pack(anchor="w", pady=(4, 0))

            missing = ttk.Label(
                card,
                text="Brakuje: " + ", ".join(missing_files),
                wraplength=220
            )

            missing.pack(anchor="w")

        else:

            status = ttk.Label(
                card,
                text="Kompletny",
                foreground="#238636"
            )

            status.pack(anchor="w", pady=(4, 0))

        # Kliknięcie dowolnego elementu panelu wybiera eksperyment
        for widget in card.winfo_children():
            widget.bind(
                "<Button-1>",
                lambda event, experiment_name=name:
                    self.select_experiment(experiment_name)
            )

        card.bind(
            "<Button-1>",
            lambda event, experiment_name=name:
                self.select_experiment(experiment_name)
        )

    def select_experiment(self, name):

        self.selected_experiment = name

        experiment = self.experiments[name]

        # Wizualne zaznaczenie wybranego panelu
        for experiment_name, frame in self.experiment_frames.items():

            if experiment_name == name:
                frame.configure(relief="solid", borderwidth=3)
            else:
                frame.configure(relief="solid", borderwidth=1)

        if experiment["complete"]:

            self.status_label.config(
                text=f"{name}\n\nWszystkie wymagane pliki są dostępne."
            )

        else:

            missing = "\n".join(
                f"- {filename}"
                for filename in experiment["missing_files"]
            )

            self.status_label.config(
                text=f"{name}\n\nBrakujące pliki:\n{missing}"
            )
        
        if self.on_select:
            self.on_select(name, experiment)

    def get_selected_experiment(self):

        if self.selected_experiment is None:
            return None

        return self.experiments[self.selected_experiment]
