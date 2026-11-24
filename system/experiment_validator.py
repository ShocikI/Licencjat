
import os


class ExperimentValidator:

    def __init__(self):

        self.required_files = [
            "instrukcja.txt",
            "dane.csv",
            "konfiguracja.json"
        ]

        self.required_directories = [
            "wyniki"
        ]

    # ======================================
    # WALIDACJA STRUKTURY EKSPERYMENTU
    # ======================================

    def validate(self, experiment_path):

        missing_elements = []

        # Sprawdzanie plików

        for filename in self.required_files:

            file_path = os.path.join(
                experiment_path,
                filename
            )

            if not os.path.isfile(file_path):

                missing_elements.append(filename)

        # Sprawdzanie folderów

        for directory in self.required_directories:

            directory_path = os.path.join(
                experiment_path,
                directory
            )

            if not os.path.isdir(directory_path):

                missing_elements.append(
                    directory + "/"
                )

        if missing_elements:

            return False, missing_elements

        return True, []
