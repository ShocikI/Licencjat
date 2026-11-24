
import os
from psychopy import gui


class ExperimentManager:

    def __init__(self, project_dir):

        self.project_dir = project_dir

        self.experiments_dir = os.path.join(
            self.project_dir,
            "eksperymenty"
        )

    # ======================================
    # WYKRYWANIE EKSPERYMENTÓW
    # ======================================

    def get_available_experiments(self):

        if not os.path.isdir(self.experiments_dir):

            raise FileNotFoundError(
                f"Nie znaleziono katalogu: "
                f"{self.experiments_dir}"
            )

        experiments = sorted([
            folder
            for folder in os.listdir(self.experiments_dir)
            if os.path.isdir(
                os.path.join(
                    self.experiments_dir,
                    folder
                )
            )
        ])

        if not experiments:

            raise RuntimeError(
                "Nie znaleziono żadnego eksperymentu."
            )

        return experiments

    # ======================================
    # WYBÓR EKSPERYMENTU
    # ======================================

    def select_experiment(self):

        experiments = self.get_available_experiments()

        dialog = gui.Dlg(
            title="Wybór eksperymentu"
        )

        dialog.addField(
            "Wybierz eksperyment:",
            choices=experiments
        )

        result = dialog.show()

        if not dialog.OK:
            return None

        selected = result[0]

        experiment_path = os.path.join(
            self.experiments_dir,
            selected
        )

        return selected, experiment_path
