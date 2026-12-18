
import os
import json


class EEGConfigurationManager:

    # ======================================
    # ODCZYT KONFIGURACJI EEG
    # ======================================

    def load(self, project_dir):

        config_path = os.path.join(
            project_dir,
            "konfiguracja_sprzetu",
            "eeg.json"
        )

        try:

            with open(
                config_path,
                "r",
                encoding="utf-8"
            ) as file:

                configuration = json.load(file)

        except json.JSONDecodeError as error:

            return False, None, (
                f"Niepoprawny format JSON:\n{error}"
            )

        except OSError as error:

            return False, None, (
                f"Nie można odczytać konfiguracji EEG:\n{error}"
            )

        # ======================================
        # WALIDACJA STRUKTURY
        # ======================================

        if not isinstance(configuration, dict):

            return False, None, (
                "Konfiguracja EEG musi być obiektem JSON."
            )

        required_sections = [
            "enabled",
            "device",
            "connection",
            "markers"
        ]

        for section in required_sections:

            if section not in configuration:

                return False, None, (
                    f"Brakuje sekcji: {section}"
                )

        # ======================================
        # WALIDACJA ENABLED
        # ======================================

        if type(configuration["enabled"]) is not bool:

            return False, None, (
                "enabled musi mieć wartość true lub false."
            )

        # ======================================
        # WALIDACJA SEKCJI
        # ======================================

        for section in ["device", "connection", "markers"]:

            if not isinstance(configuration[section], dict):

                return False, None, (
                    f"Sekcja {section} musi być obiektem JSON."
                )

        # ======================================
        # WALIDACJA POŁĄCZENIA
        # ======================================

        connection = configuration["connection"]

        required_connection_parameters = [
            "type",
            "host",
            "port",
            "timeout"
        ]

        for parameter in required_connection_parameters:

            if parameter not in connection:

                return False, None, (
                    f"Brakuje parametru połączenia: {parameter}"
                )

        if connection["type"] != "brainvision_rcs2":

            return False, None, (
                "Nieobsługiwany typ połączenia EEG."
            )

        if not isinstance(connection["host"], str):

            return False, None, (
                "host musi być tekstem."
            )

        if (
            connection["port"] is not None
            and (
                type(connection["port"]) is not int
                or not 1 <= connection["port"] <= 65535
            )
        ):

            return False, None, (
                "port musi być liczbą od 1 do 65535."
            )

        if (
            type(connection["timeout"]) not in (int, float)
            or connection["timeout"] <= 0
        ):

            return False, None, (
                "timeout musi być liczbą większą od zera."
            )

        return True, configuration, None


    # ======================================
    # ZAPIS KONFIGURACJI EEG
    # ======================================

    def save(self, project_dir, configuration):

        config_dir = os.path.join(
            project_dir,
            "konfiguracja_sprzetu"
        )

        config_path = os.path.join(
            config_dir,
            "eeg.json"
        )

        try:

            os.makedirs(config_dir, exist_ok=True)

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

            return True, None

        except (OSError, TypeError, ValueError) as error:

            return False, (
                f"Nie udało się zapisać konfiguracji EEG:\n{error}"
            )
