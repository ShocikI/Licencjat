
import os
import re
import json
import shutil
from datetime import datetime
from psychopy import gui


class SessionManager:

    def __init__(self):

        self.session_path = None
        self.participant_id = None

    # ======================================
    # POBIERANIE ID UCZESTNIKA
    # ======================================

    def get_participant_id(self):

        dialog = gui.Dlg(
            title="Identyfikacja uczestnika"
        )

        dialog.addField(
            "ID uczestnika:",
            initial="P001"
        )

        result = dialog.show()

        if not dialog.OK:
            return None

        participant_id = str(result[0]).strip()

        if not participant_id:
            raise ValueError(
                "ID uczestnika nie może być puste."
            )

        # Dozwolone: litery, cyfry, podkreślenia i myślniki

        if not re.fullmatch(
            r"[A-Za-z0-9_-]+",
            participant_id
        ):

            raise ValueError(
                "ID może zawierać wyłącznie litery, "
                "cyfry, podkreślenia i myślniki."
            )

        return participant_id

    # ======================================
    # TWORZENIE FOLDERU SESJI
    # ======================================

    def create_session_folder(self, experiment_path):

        participant_id = self.get_participant_id()

        if participant_id is None:
            return None

        self.participant_id = participant_id

        results_dir = os.path.join(
            experiment_path,
            "wyniki"
        )

        if not os.path.isdir(results_dir):
            raise FileNotFoundError(
                "Nie znaleziono folderu wyników."
            )

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S"
        )

        session_name = (
            f"{timestamp}_{participant_id}"
        )

        self.session_path = os.path.join(
            results_dir,
            session_name
        )

        # Ochrona przed przypadkowym nadpisaniem

        os.makedirs(
            self.session_path,
            exist_ok=False
        )

        return self.session_path

    # ======================================
    # KOPIOWANIE KONFIGURACJI
    # ======================================

    def copy_configuration(self, experiment_path, session_path):

        source_path = os.path.join(
            experiment_path,
            "konfiguracja.json"
        )

        destination_path = os.path.join(
            session_path,
            "konfiguracja.json"
        )

        shutil.copy2(
            source_path,
            destination_path
        )

    # ======================================
    # PRZYGOTOWANIE SESJI
    # ======================================

    def prepare_session(
        self,
        experiment_path,
        configuration
    ):

        session_path = self.create_session_folder(
            experiment_path
        )

        if session_path is None:
            return None

        self.copy_configuration(
            experiment_path,
            session_path
        )

        return session_path
