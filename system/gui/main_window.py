
import os
import csv
import json
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from psychopy import core

from system.data_manager import DataManager
from system.stimulus_presenter import StimulusPresenter
from system.session_manager import SessionManager
from system.eeg_configuration_manager import EEGConfigurationManager

from system.gui.connection_panel import ConnectionPanel
from system.gui.experiment_list_panel import ExperimentListPanel
from system.gui.experiment_config_panel import ExperimentConfigPanel


class MainWindow:

    def __init__(self, root, project_dir):

        self.root = root
        self.project_dir = project_dir

        self.root.title("System eksperymentów EEG/ERP")
        self.root.geometry("1350x800")
        self.root.minsize(900, 600)

        self.create_layout()
        self.eeg_configuration_manager = EEGConfigurationManager()
        self.session_manager = SessionManager()

    def create_layout(self):

        # Główny kontener
        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill="both", expand=True)

        # Trzy kolumny
        self.main_frame.columnconfigure(0, weight=2, uniform="columns")
        self.main_frame.columnconfigure(1, weight=2, uniform="columns")
        self.main_frame.columnconfigure(2, weight=2, uniform="columns")

        self.main_frame.rowconfigure(0, weight=1)

        # Lewa kolumna - połączenie EEG
        self.connection_panel = ConnectionPanel(
            self.main_frame
        )

        self.connection_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=5
        )

        # Środkowa kolumna - lista eksperymentów
        self.experiment_list_panel = ExperimentListPanel(
            self.main_frame,
            self.project_dir,
            on_select=self.on_experiment_selected
        )

        self.experiment_list_panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=5
        )

        # Prawa kolumna - konfiguracja eksperymentu
        self.experiment_config_panel = ExperimentConfigPanel(
            self.main_frame
        )

        self.experiment_config_panel.grid(
            row=0,
            column=2,
            sticky="nsew",
            padx=5
        )

        # Przyciski pod kolumnami
        self.create_buttons()

    def create_buttons(self):

        self.connection_save_button = ttk.Button(
            self.main_frame,
            text="Zapisz konfigurację połączenia",
            command=self.save_eeg_configuration
        )

        self.connection_save_button.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=5,
            pady=10
        )

        self.experiment_save_button = ttk.Button(
            self.main_frame,
            text="Zapisz konfigurację eksperymentu",
            command=self.save_experiment_configuration
        )

        self.experiment_save_button.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=5,
            pady=10
        )

        self.start_button = ttk.Button(
            self.main_frame,
            text="Rozpocznij eksperyment",
            command=self.start_experiment
        )

        self.start_button.grid(
            row=1,
            column=2,
            sticky="ew",
            padx=5,
            pady=10
        )

    def save_experiment_configuration(self):

        # Sprawdzenie wyboru eksperymentu
        if not hasattr(self, "selected_experiment_path"):

            messagebox.showwarning(
                "Brak eksperymentu",
                "Najpierw wybierz eksperyment z listy.",
                parent=self.root
            )
            return

        try:

            # Pobranie aktualnych wartości z prawej kolumny
            configuration = (
                self.experiment_config_panel.get_configuration()
            )

            if not configuration:
                raise ValueError(
                    "Konfiguracja eksperymentu jest pusta."
                )

            config_path = os.path.join(
                self.selected_experiment_path,
                "konfiguracja.json"
            )

            # Zapis konfiguracji
            with open(
                config_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    configuration,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

            messagebox.showinfo(
                "Zapis konfiguracji",
                "Konfiguracja eksperymentu została zapisana.",
                parent=self.root
            )

        except (OSError, ValueError, TypeError) as error:

            messagebox.showerror(
                "Błąd zapisu",
                f"Nie udało się zapisać konfiguracji:\n\n{error}",
                parent=self.root
            )

    def on_experiment_selected(self, name, experiment):
        
        self.selected_experiment_path = experiment["path"]
        
        config_path = os.path.join(
            experiment["path"],
            "konfiguracja.json"
        )

        # Brak konfiguracji
        if not os.path.isfile(config_path):

            self.experiment_config_panel.clear_configuration(
                "Nie można wczytać konfiguracji.\n\n"
                "Brakuje pliku konfiguracja.json."
            )

            return

        # Odczyt konfiguracji
        try:

            with open(
                config_path,
                "r",
                encoding="utf-8"
            ) as file:

                config = json.load(file)

            if not isinstance(config, dict):
                raise ValueError(
                    "Główny element JSON musi być obiektem."
                )

            self.experiment_config_panel.load_configuration(
                config,
                experiment_name=name
            )

            # Informacja o pozostałych brakujących plikach
            if experiment["missing_files"]:

                missing = ", ".join(
                    experiment["missing_files"]
                )

                self.experiment_config_panel.status_label.config(
                    text=f"Konfiguracja wczytana.\n"
                         f"Eksperyment niekompletny.\n"
                         f"Brakuje: {missing}"
                )

        except (OSError, json.JSONDecodeError, ValueError) as error:

            self.experiment_config_panel.clear_configuration(
                f"Nie udało się wczytać konfiguracji.\n\n{error}"
            )

    def save_eeg_configuration(self):

        try:

            # Pobranie danych z lewej kolumny
            configuration = (
                self.connection_panel.get_configuration()
            )

            # Zapis przez menedżer konfiguracji
            success, error = (
                self.eeg_configuration_manager.save(
                    self.project_dir,
                    configuration
                )
            )

            if not success:

                messagebox.showerror(
                    "Błąd zapisu",
                    error,
                    parent=self.root
                )

                return

            messagebox.showinfo(
                "Zapis konfiguracji",
                "Konfiguracja EEG została zapisana pomyślnie.",
                parent=self.root
            )

        except (ValueError, TypeError) as error:

            messagebox.showerror(
                "Niepoprawne dane",
                f"Sprawdź wprowadzone wartości:\n\n{error}",
                parent=self.root
            )


    def start_experiment(self):

        # 1. Sprawdzenie wyboru eksperymentu
        experiment = self.experiment_list_panel.get_selected_experiment()

        if experiment is None:
            messagebox.showwarning(
                "Brak eksperymentu",
                "Najpierw wybierz eksperyment."
            )
            return

        if not experiment["complete"]:
            messagebox.showerror(
                "Niekompletny eksperyment",
                "Brakuje plików:\n\n" +
                "\n".join(experiment["missing_files"])
            )
            return

        # 2. Pobranie konfiguracji z trzeciej kolumny
        try:
            configuration = (
                self.experiment_config_panel.get_configuration()
            )
        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Błąd konfiguracji",
                str(error)
            )
            return

        # 3. Wczytanie i walidacja CSV
        data_manager = DataManager()

        valid, data, error = data_manager.load(
            experiment["path"]
        )

        if not valid:
            messagebox.showerror(
                "Błąd danych eksperymentalnych",
                error
            )
            return

        # 4. Identyfikacja uczestnika
        participant_id = simpledialog.askstring(
            "Identyfikacja uczestnika",
            "Podaj ID uczestnika:",
            initialvalue="P001",
            parent=self.root
        )

        if participant_id is None:
            return

        # 5. Przygotowanie sesji
        try:
            session_path = self.session_manager.prepare_session(
                experiment["path"],
                participant_id,
                configuration
            )

        except Exception as error:
            messagebox.showerror(
                "Błąd przygotowania sesji",
                str(error)
            )
            return

        # 6. Przygotowanie prezentera
        presenter = None
        results = []
        interrupted = False

        results_path = os.path.join(
            session_path,
            "wyniki.csv"
        )

        session_clock = core.Clock()

        try:

            presenter = StimulusPresenter(
                session_clock,
                configuration
            )

            # Ukrycie GUI podczas eksperymentu
            self.root.withdraw()

            # Odczyt instrukcji eksperymentu
            instruction_path = os.path.join(
                experiment["path"],
                "instrukcja.txt"
            )

            with open(
                instruction_path,
                "r",
                encoding="utf-8-sig"
            ) as file:
                instruction_text = file.read()

            # Wyświetlenie instrukcji i oczekiwanie na SPACJĘ
            presenter.present_instruction(instruction_text)

            # Prezentacja zdań
            for index, row in enumerate(data, start=1):


                result = presenter.present_sentence(
                    row["zdanie"]
                )

                results.append({
                    "trial": index,
                    "zdanie": row["zdanie"],
                    "czy_jest_znaczace": row["czy_jest_znaczace"],
                    "oczekiwana_odpowiedz": row["oczekiwana_odpowiedz"],
                    "participant_answer": result["participant_answer"],
                    "correct": int(
                        result["participant_answer"]
                        == row["oczekiwana_odpowiedz"]
                    ),
                    "stimulus_onset": result["stimulus_onset"],
                    "response_time": result["response_time"],
                    "reaction_time": result["reaction_time"]
                })

        except KeyboardInterrupt:
            interrupted = True

        except Exception as error:
            messagebox.showerror(
                "Błąd eksperymentu",
                str(error)
            )

        finally:

            # 8. Zamknięcie prezentera
            if presenter is not None:
                presenter.close()

            # 9. Zapis wyników, również po przerwaniu
            if results:

                fieldnames = list(results[0].keys())

                with open(
                    results_path,
                    "w",
                    encoding="utf-8-sig",
                    newline=""
                ) as file:

                    writer = csv.DictWriter(
                        file,
                        fieldnames=fieldnames
                    )

                    writer.writeheader()
                    writer.writerows(results)

            # 10. Powrót do GUI
            self.root.deiconify()
            self.root.lift()

            if interrupted:
                messagebox.showwarning(
                    "Eksperyment przerwany",
                    "Eksperyment został przerwany przez uczestnika.\n\n"
                    f"Zapisano prób: {len(results)}\n"
                    f"Wyniki: {results_path}"
                )

            elif len(results) == len(data):
                messagebox.showinfo(
                    "Eksperyment zakończony",
                    "Wszystkie zdania zostały zaprezentowane.\n\n"
                    f"Liczba prób: {len(results)}\n"
                    f"Wyniki: {results_path}"
                )


if __name__ == "__main__":

    project_dir = os.path.join(
        os.path.expanduser("~"),
        "Desktop",
        "Projekty",
        "Licencjat"
    )

    root = tk.Tk()

    app = MainWindow(
        root,
        project_dir
    )

    root.mainloop()
