
from psychopy import gui

from system.experiment_manager import ExperimentManager
from system.experiment_validator import ExperimentValidator
from system.configuration_manager import ConfigurationManager
from system.data_manager import DataManager
from system.session_manager import SessionManager


class ExperimentSystem:

    def __init__(self, project_dir):

        self.project_dir = project_dir

        # Inicjalizacja poszczególnych modułów

        self.experiment_manager = ExperimentManager(
            project_dir
        )

        self.experiment_validator = ExperimentValidator()

        self.configuration_manager = ConfigurationManager()

        self.data_manager = DataManager()
        
        self.session_manager = SessionManager()
        
        # Dane wybranego eksperymentu

        self.experiment_name = None
        self.experiment_path = None
        self.configuration = None

    # ======================================
    # WYŚWIETLANIE KOMUNIKATÓW
    # ======================================

    def show_message(self, title, message):

        dialog = gui.Dlg(title=title)
        dialog.addText(message)
        dialog.show()

    # ======================================
    # URUCHOMIENIE SYSTEMU
    # ======================================

    def run(self):

        try:

            # 1. Wybór eksperymentu

            selection = self.experiment_manager.select_experiment()

            if selection is None:

                print("Anulowano wybór eksperymentu.")
                return

            self.experiment_name, self.experiment_path = selection

            print("----------------------------------")
            print("WYBRANY EKSPERYMENT")
            print("----------------------------------")

            print("Nazwa:", self.experiment_name)
            print("Ścieżka:", self.experiment_path)

            # 2. Walidacja struktury

            valid, missing = self.experiment_validator.validate(
                self.experiment_path
            )

            if not valid:

                message = (
                    "Eksperyment zawiera braki:\n\n"
                    + "\n".join(missing)
                )

                print(message)

                self.show_message(
                    "Błąd struktury eksperymentu",
                    message
                )

                return

            print("----------------------------------")
            print("STRUKTURA EKSPERYMENTU POPRAWNA")
            print("----------------------------------")

            # 3. Odczyt konfiguracji

            valid, configuration, error = (
                self.configuration_manager.load(
                    self.experiment_path
                )
            )

            if not valid:

                print("BŁĄD KONFIGURACJI:")
                print(error)

                self.show_message(
                    "Błąd konfiguracji",
                    error
                )

                return

            self.configuration = configuration

            # 4. Odczyt danych CSV

            valid, data, error = self.data_manager.load(
                self.experiment_path
            )

            if not valid:

                print("BŁĄD DANYCH CSV:")
                print(error)

                self.show_message(
                    "Błąd danych eksperymentalnych",
                    error
                )

                return

            print("----------------------------------")
            print("DANE CSV ODCZYTANE POPRAWNIE")
            print("----------------------------------")

            print("Liczba zdań:", len(data))

            print(
                "Liczba zdań znaczących:",
                sum(row["czy_jest_znaczace"] for row in data)
            )

            print(
                "Liczba zdań nieznaczących:",
                sum(
                    1 for row in data
                    if row["czy_jest_znaczace"] == 0
                )
            )

            # 5. Potwierdzenie

            print("----------------------------------")
            print("KONFIGURACJA ODCZYTANA POPRAWNIE")
            print("----------------------------------")

            print(
                "Nazwa eksperymentu:",
                configuration["experiment_name"]
            )

            print(
                "Liczba prób kalibracyjnych:",
                configuration["calibration_trials"]
            )

            self.show_message(
                "Test systemu",
                "Eksperyment został poprawnie "
                "zweryfikowany i skonfigurowany."
            )
        
            # 6. Przygotowanie sesji uczestnika
            session_path = self.session_manager.prepare_session(
                self.experiment_path,
                self.configuration
            )

            if session_path is None:
                print("Anulowano tworzenie sesji.")
                return

            print("----------------------------------")
            print("SESJA UTWORZONA POPRAWNIE")
            print("----------------------------------")

            print(
                "ID uczestnika:",
                self.session_manager.participant_id
            )

            print(
                "Folder sesji:",
                session_path
            )
        
        except Exception as error:

            print("----------------------------------")
            print("BŁĄD SYSTEMU")
            print("----------------------------------")

            print(type(error).__name__, ":", error)

            self.show_message(
                "Błąd systemu",
                f"{type(error).__name__}:\n{error}"
            )