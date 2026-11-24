
import os
import csv


class DataManager:

    def __init__(self):

        self.required_columns = [
            "zdanie",
            "czy_jest_znaczace",
            "oczekiwana_odpowiedz"
        ]

        self.data = []

    # ======================================
    # ODCZYT PLIKU CSV
    # ======================================

    def load(self, experiment_path):

        csv_path = os.path.join(
            experiment_path,
            "dane.csv"
        )

        try:

            with open(
                csv_path,
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:

                reader = csv.DictReader(file)

                # Sprawdzenie nagłówków

                if reader.fieldnames is None:

                    return False, None, (
                        "Plik CSV jest pusty."
                    )

                if reader.fieldnames != self.required_columns:

                    return False, None, (
                        "Niepoprawne kolumny CSV.\n"
                        "Wymagane kolumny: "
                        + ", ".join(self.required_columns)
                    )

                rows = list(reader)

        except OSError as error:

            return False, None, (
                f"Nie można odczytać pliku CSV:\n{error}"
            )

        except csv.Error as error:

            return False, None, (
                f"Błąd odczytu CSV:\n{error}"
            )

        # Sprawdzenie liczby rekordów

        if not rows:

            return False, None, (
                "Plik CSV nie zawiera żadnych zdań."
            )

        # Walidacja danych

        valid, error = self.validate(rows)

        if not valid:

            return False, None, error

        self.data = rows

        return True, self.data, None

    # ======================================
    # WALIDACJA DANYCH
    # ======================================

    def validate(self, rows):

        used_sentences = set()

        for row_number, row in enumerate(rows, start=2):

            # Sprawdzenie pustych pól

            for column in self.required_columns:

                value = row.get(column)

                if value is None or not value.strip():

                    return False, (
                        f"Puste pole w wierszu {row_number}: "
                        f"{column}"
                    )

            sentence = row["zdanie"].strip()

            significance = row["czy_jest_znaczace"].strip()

            expected_answer = row["oczekiwana_odpowiedz"].strip()

            # Sprawdzenie wartości logicznych

            if significance not in ("0", "1"):

                return False, (
                    f"Niepoprawna wartość "
                    f"czy_jest_znaczace w wierszu "
                    f"{row_number}. Dozwolone: 0 lub 1."
                )

            if expected_answer not in ("0", "1"):

                return False, (
                    f"Niepoprawna wartość "
                    f"oczekiwana_odpowiedz w wierszu "
                    f"{row_number}. Dozwolone: 0 lub 1."
                )

            # Sprawdzenie zgodności kolumn

            if significance != expected_answer:

                return False, (
                    f"Niezgodność odpowiedzi w wierszu "
                    f"{row_number}."
                )

            # Sprawdzenie duplikatów zdań

            if sentence in used_sentences:

                return False, (
                    f"Powtórzone zdanie w wierszu "
                    f"{row_number}: {sentence}"
                )

            used_sentences.add(sentence)

            # Konwersja wartości logicznych

            row["zdanie"] = sentence

            row["czy_jest_znaczace"] = int(significance)

            row["oczekiwana_odpowiedz"] = int(expected_answer)

        return True, None
