
import os
import json

from psychopy import visual, event

from system.experiment_manager import ExperimentManager
from system.configuration_manager import ConfigurationManager
from system.eeg_configuration_manager import EEGConfigurationManager


class ConfigurationGUI:

    def __init__(self, project_dir):

        self.project_dir = project_dir

        # Menedżery systemu

        self.experiment_manager = ExperimentManager(
            project_dir
        )

        self.configuration_manager = ConfigurationManager()

        self.eeg_configuration_manager = EEGConfigurationManager()

        # Dane wybranego eksperymentu

        self.experiments = []
        self.selected_experiment = None
        self.selected_experiment_path = None
        self.configuration = None

        # Konfiguracja EEG

        self.eeg_configuration = None

        # Okno PsychoPy

        self.window = visual.Window(
            size=(1400, 900),
            fullscr=False,
            units="height",
            color="#15191f"
        )

        self.mouse = event.Mouse(
            win=self.window
        )

        self.previous_mouse_state = False

        self.running = True

        # Pozycje i rozmiary kolumn

        self.column_positions = [
            -0.52,
            0.0,
            0.52
        ]

        self.column_width = 0.49
        self.column_height = 0.86
        self.column_y = 0.035

        # Wczytanie danych początkowych

        self.load_initial_data()

    # ======================================
    # WCZYTYWANIE DANYCH
    # ======================================

    def load_initial_data(self):

        try:

            self.experiments = (
                self.experiment_manager.get_available_experiments()
            )

        except Exception as error:

            self.experiments = []
            self.experiment_error = str(error)

        valid, configuration, error = (
            self.eeg_configuration_manager.load(
                self.project_dir
            )
        )

        if valid:

            self.eeg_configuration = configuration

            self.eeg_error = None

        else:

            self.eeg_configuration = None
            self.eeg_error = error

    # ======================================
    # WCZYTYWANIE WYBRANEGO EKSPERYMENTU
    # ======================================

    def select_experiment(self, experiment_name):

        experiment_path = os.path.join(
            self.experiment_manager.experiments_dir,
            experiment_name
        )

        valid, configuration, error = (
            self.configuration_manager.load(
                experiment_path
            )
        )

        self.selected_experiment = experiment_name
        self.selected_experiment_path = experiment_path

        if valid:

            self.configuration = configuration
            self.configuration_error = None

        else:

            self.configuration = None
            self.configuration_error = error

    # ======================================
    # RYSOWANIE TEKSTU
    # ======================================

    def draw_text(
        self,
        text,
        position,
        height=0.022,
        color="white",
        wrap_width=0.40
    ):

        stimulus = visual.TextStim(
            self.window,
            text=str(text),
            pos=position,
            height=height,
            color=color,
            wrapWidth=wrap_width,
            alignText="left",
            anchorHoriz="left",
            anchorVert="top",
            font="Arial"
        )

        stimulus.draw()

    # ======================================
    # RYSOWANIE PANELU
    # ======================================

    
    def draw_panel(self, x, title):

        panel = visual.Rect(
            self.window,
            width=self.column_width,
            height=self.column_height,
            pos=(x, self.column_y),
            fillColor="#222831",
            lineColor="#424b57",
            lineWidth=1
        )

        panel.draw()

        self.draw_text(
            title,
            (x - 0.21, 0.47),
            height=0.025
        )

        separator = visual.Rect(
            self.window,
            width=self.column_width - 0.04,
            height=0.002,
            pos=(x, 0.40),
            fillColor="#596575",
            lineColor="#596575"
        )

        separator.draw()


    # ======================================
    # LEWA KOLUMNA - EEG
    # ======================================

    def draw_eeg_panel(self):

        x = self.column_positions[0]

        self.draw_panel(
            x,
            "KONFIGURACJA EEG"
        )

        if self.eeg_configuration is None:

            self.draw_text(
                "Nie wczytano konfiguracji EEG.",
                (x - 0.22, 0.39),
                color="#ff7777"
            )

            if self.eeg_error:

                self.draw_text(
                    self.eeg_error,
                    (x - 0.22, 0.30),
                    height=0.017
                )

            return

        configuration = self.eeg_configuration

        enabled = configuration["enabled"]

        status = (
            "Włączona"
            if enabled
            else "Wyłączona"
        )

        connection = configuration["connection"]
        device = configuration["device"]
        markers = configuration["markers"]

        lines = [
            f"Komunikacja EEG: {status}",
            "",
            "URZĄDZENIE",
            f"Producent: {device.get('manufacturer', '')}",
            f"Model: {device.get('amplifier_model', '')}",
            f"Recorder: {device.get('recorder_version', '')}",
            "",
            "POŁĄCZENIE",
            f"Typ: {connection.get('type', '')}",
            f"Adres IP: {connection.get('host', '')}",
            f"Port: {connection.get('port')}",
            f"Timeout: {connection.get('timeout')} s",
            "",
            "MARKERY",
            f"Aktywne: {markers.get('enabled')}",
        ]

        for event_type, code in markers.get(
            "mapping", {}
        ).items():

            lines.append(
                f"{event_type}: {code}"
            )

        self.draw_text(
            "\n".join(lines),
            (x - 0.22, 0.40),
            height=0.019
        )

        self.draw_text(
            "Stan połączenia: niezweryfikowany",
            (x - 0.22, -0.49),
            height=0.017,
            color="#ffcc66"
        )

    # ======================================
    # ŚRODKOWA KOLUMNA - EKSPERYMENTY
    # ======================================

    def draw_experiment_panel(self):

        x = self.column_positions[1]

        self.draw_panel(
            x,
            "WYBÓR EKSPERYMENTU"
        )

        self.draw_text(
            "Dostępne eksperymenty:",
            (x - 0.22, 0.40),
            height=0.019
        )

        if not self.experiments:

            self.draw_text(
                "Brak dostępnych eksperymentów.",
                (x - 0.22, 0.30),
                color="#ff7777"
            )

            return

        self.experiment_rows = []

        y = 0.25

        for experiment in self.experiments[:7]:

            selected = (
                experiment == self.selected_experiment
            )

            row = visual.Rect(
                self.window,
                width=0.43,
                height=0.065,
                pos=(x, y),
                fillColor=(
                    "#405b78"
                    if selected
                    else "#303944"
                ),
                lineColor="#596575"
            )

            row.draw()

            self.draw_text(
                experiment,
                (x - 0.19, y),
                height=0.019
            )

            self.experiment_rows.append(
                (experiment, y)
            )

            y -= 0.085

        if len(self.experiments) > 10:

            self.draw_text(
                f"Pozostałe eksperymenty: "
                f"{len(self.experiments) - 10}",
                (x - 0.22, -0.57),
                height=0.016,
                color="#aaaaaa"
            )

        if self.selected_experiment:

            self.draw_text(
                "Wybrano:",
                (x - 0.22, -0.57 if len(self.experiments) <= 10 else -0.65),
                height=0.017,
                color="#8fc7ff"
            )

            self.draw_text(
                self.selected_experiment,
                (x - 0.22, -0.62 if len(self.experiments) <= 10 else -0.70),
                height=0.017
            )

    # ======================================
    # PRAWA KOLUMNA - USTAWIENIA
    # ======================================

    def draw_configuration_panel(self):

        x = self.column_positions[2]

        self.draw_panel(
            x,
            "USTAWIENIA EKSPERYMENTU"
        )

        if self.selected_experiment is None:

            self.draw_text(
                "Wybierz eksperyment w środkowej kolumnie.",
                (x - 0.22, 0.39),
                height=0.019,
                color="#aaaaaa"
            )

            return

        if self.configuration is None:

            self.draw_text(
                "Nie udało się wczytać konfiguracji:",
                (x - 0.22, 0.39),
                height=0.018,
                color="#ff7777"
            )

            self.draw_text(
                self.configuration_error,
                (x - 0.22, 0.30),
                height=0.017
            )

            return

        configuration_text = json.dumps(
            self.configuration,
            ensure_ascii=False,
            indent=2
        )

        self.draw_text(
            configuration_text,
            (x - 0.22, 0.40),
            height=0.017,
            wrap_width=0.43
        )

        self.draw_text(
            "Podgląd konfiguracji - edycja w kolejnym etapie.",
            (x - 0.22, -0.55),
            height=0.016,
            color="#aaaaaa"
        )

    # ======================================
    # DOLNY PASEK
    # ======================================

    
    def draw_bottom_buttons(self):

        labels = [
            "ZAPISZ KONFIGURACJĘ EEG",
            "ZAPISZ KONFIGURACJĘ EKSPERYMENTU",
            "ROZPOCZNIJ EKSPERYMENT"
        ]

        for x, label in zip(
            self.column_positions,
            labels
        ):

            button = visual.Rect(
                self.window,
                width=self.column_width,
                height=0.075,
                pos=(x, -0.455),
                fillColor="#303944",
                lineColor="#596575"
            )

            button.draw()

            self.draw_text(
                label,
                (x - 0.21, -0.442),
                height=0.014,
                wrap_width=0.45
            )

    # ======================================
    # OBSŁUGA WYBORU EKSPERYMENTU
    # ======================================

    def handle_mouse(self):

        pressed = bool(
            self.mouse.getPressed()[0]
        )

        if pressed and not self.previous_mouse_state:

            mouse_x, mouse_y = self.mouse.getPos()

            x = self.column_positions[1]

            for experiment, row_y in getattr(
                self,
                "experiment_rows",
                []
            ):

                inside_x = abs(mouse_x - x) <= 0.215
                inside_y = abs(mouse_y - row_y) <= 0.0325

                if inside_x and inside_y:

                    self.select_experiment(
                        experiment
                    )

                    break

        self.previous_mouse_state = pressed

    # ======================================
    # GŁÓWNA PĘTLA GUI
    # ======================================

    def run(self):

        try:

            while self.running:

                self.window.clearBuffer()

                self.draw_eeg_panel()

                self.draw_experiment_panel()

                self.draw_configuration_panel()

                self.draw_bottom_buttons()

                self.window.flip()

                self.handle_mouse()

                keys = event.getKeys()

                if "escape" in keys:

                    self.running = False

        finally:

            self.window.close()
            event.clearEvents()
