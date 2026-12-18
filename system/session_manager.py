
import os
import re
import json
import shutil
from datetime import datetime


class SessionManager:

    def __init__(self):
        self.session_path = None
        self.participant_id = None

    def validate_participant_id(self, participant_id):

        participant_id = str(participant_id).strip()

        if not participant_id:
            raise ValueError(
                "ID uczestnika nie może być puste."
            )

        if not re.fullmatch(
            r"[A-Za-z0-9_-]+",
            participant_id
        ):
            raise ValueError(
                "ID może zawierać wyłącznie litery, "
                "cyfry, podkreślenia i myślniki."
            )

        return participant_id

    def create_session_folder(
        self,
        experiment_path,
        participant_id
    ):

        participant_id = self.validate_participant_id(
            participant_id
        )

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

        os.makedirs(
            self.session_path,
            exist_ok=False
        )

        return self.session_path

    def save_configuration(
        self,
        configuration,
        session_path
    ):

        destination_path = os.path.join(
            session_path,
            "konfiguracja.json"
        )

        with open(
            destination_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                configuration,
                file,
                ensure_ascii=False,
                indent=4
            )

    def prepare_session(
        self,
        experiment_path,
        participant_id,
        configuration
    ):

        session_path = self.create_session_folder(
            experiment_path,
            participant_id
        )

        try:
            self.save_configuration(
                configuration,
                session_path
            )

        except Exception:
            shutil.rmtree(
                session_path,
                ignore_errors=True
            )
            self.session_path = None
            raise

        return session_path
