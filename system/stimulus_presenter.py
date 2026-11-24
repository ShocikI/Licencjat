
from psychopy import visual
from psychopy.hardware import keyboard


class StimulusPresenter:

    def __init__(self, session_clock, configuration):

        self.window = None
        self.keyboard = None
        self.stimulus = None

        self.session_clock = session_clock

        self.stimulus_settings = configuration[
            "stimulus_settings"
        ]

        self.stimulus_onset = None
        self.response_time = None

    # ======================================
    # PRZYGOTOWANIE OKNA
    # ======================================

    def create_window(self):
        settings = self.stimulus_settings

        self.window = visual.Window(
            fullscr=settings["fullscreen"],
            screen=settings["screen"],
            color=settings["background_color"],
            units=settings["units"]
        )

        self.keyboard = keyboard.Keyboard()

        self.stimulus = visual.TextStim(
            win=self.window,
            text="",
            color=settings["text_color"],
            height=settings["text_height"],
            wrapWidth=settings["wrap_width"],
            alignText=settings["text_alignment"]
        )

    # ======================================
    # REJESTRACJA POCZĄTKU BODŹCA
    # ======================================

    def record_stimulus_onset(self):

        self.stimulus_onset = self.session_clock.getTime()

    # ======================================
    # PREZENTACJA ZDANIA
    # ======================================

    def present_sentence(self, sentence):

        if self.window is None:
            self.create_window()

        self.stimulus.text = sentence

        self.stimulus_onset = None
        self.response_time = None

        self.stimulus.draw()

        # Rejestracja czasu podczas flip()

        self.window.callOnFlip(
            self.record_stimulus_onset
        )

        self.window.flip()

        # Oczekiwanie na odpowiedź

        keys = self.keyboard.waitKeys(
            keyList=["0", "1", "escape"],
            waitRelease=True,
            clear=True
        )

        pressed_key = keys[0].name

        if pressed_key == "escape":

            raise KeyboardInterrupt(
                "Eksperyment przerwany przez uczestnika."
            )

        participant_answer = int(pressed_key)

        # Czas odpowiedzi na wspólnej osi czasu

        self.response_time = self.session_clock.getTime()

        # Czas reakcji względem początku bodźca

        reaction_time = (
            self.response_time - self.stimulus_onset
        )

        # Usunięcie bodźca

        self.window.flip()

        return {

            "participant_answer": participant_answer,

            "stimulus_onset": self.stimulus_onset,

            "response_time": self.response_time,

            "reaction_time": reaction_time

        }


    # ======================================
    # ZAMKNIĘCIE OKNA
    # ======================================

    def close(self):

        if self.window is not None:

            self.window.close()

            self.window = None
            self.keyboard = None
            self.stimulus = None
