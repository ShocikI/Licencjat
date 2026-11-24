
import os
import json


class ConfigurationManager:

    # ======================================
    # ODCZYT KONFIGURACJI
    # ======================================

    def load(self, experiment_path):

        config_path = os.path.join(
            experiment_path,
            "konfiguracja.json"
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
                f"Nie można odczytać pliku:\n{error}"
            )

        # Sprawdzanie struktury JSON

        if not isinstance(configuration, dict):

            return False, None, (
                "Konfiguracja musi być obiektem JSON."
            )

        # Sprawdzanie wymaganych parametrów

        required_parameters = [
            "experiment_name",
            "calibration_trials"
        ]

        for parameter in required_parameters:

            if parameter not in configuration:

                return False, None, (
                    f"Brakuje parametru: {parameter}"
                )

        # Walidacja nazwy eksperymentu

        experiment_name = configuration["experiment_name"]

        if (
            not isinstance(experiment_name, str)
            or not experiment_name.strip()
        ):

            return False, None, (
                "experiment_name musi być "
                "niepustym tekstem."
            )

        # Walidacja liczby prób kalibracyjnych

        calibration_trials = configuration[
            "calibration_trials"
        ]

        if (
            type(calibration_trials) is not int
            or calibration_trials < 0
        ):

            return False, None, (
                "calibration_trials musi być "
                "liczbą całkowitą większą lub równą zero."
            )

        return True, configuration, None
