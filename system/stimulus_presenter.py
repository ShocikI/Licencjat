
from psychopy import visual, core
from psychopy.hardware import keyboard


class StimulusPresenter:

    def __init__(self, session_clock, configuration):

        self.window = None
        self.keyboard = None
        self.stimulus = None

        self.session_clock = session_clock

        self.stimulus_settings = configuration[ "stimulus_settings" ]
        
        self.response_settings = configuration[ "response_settings" ]
        self.yes_key = self.response_settings["yes_key"]
        self.no_key = self.response_settings["no_key"]
        self.escape_key = self.response_settings["escape_key"]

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

        self.keyboard = keyboard.Keyboard( clock=self.session_clock )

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


    def present_instruction(self, instruction_text):

        if self.window is None:
            self.create_window()

        instruction_stimulus = visual.TextStim(
            win=self.window,
            text=instruction_text,
            color=self.stimulus_settings["text_color"],
            height=self.stimulus_settings["text_height"],
            wrapWidth=self.stimulus_settings["wrap_width"],
            alignText="center",
            units=self.stimulus_settings["units"]
        )

        instruction_stimulus.draw()
        self.window.flip()

        self.keyboard.clearEvents()

        while True:

            keys = self.keyboard.getKeys(
                keyList=["space", self.escape_key],
                waitRelease=False,
                clear=True
            )

            for key in keys:

                if key.name == self.escape_key:
                    raise KeyboardInterrupt(
                        "Eksperyment przerwany przez uczestnika."
                    )

                if key.name == "space":
                    return

            core.wait(0.001)


    # ======================================
    # PREZENTACJA ZDANIA
    # ======================================

    def present_sentence(self, sentence):

        if self.window is None:
            self.create_window()

        self.stimulus.text = sentence

        self.stimulus_onset = None
        self.response_time = None

        # Usunięcie wcześniejszych zdarzeń klawiatury
        self.keyboard.clearEvents()

        self.stimulus.draw()

        # Rejestracja początku bodźca podczas flip()
        self.window.callOnFlip( self.record_stimulus_onset )

        self.window.flip()

        # Oczekiwanie na odpowiedź
        while True:

            keys = self.keyboard.getKeys(
                keyList=[ self.yes_key, self.no_key, self.escape_key ],
                waitRelease=False,
                clear=True
            )
            
            for key in keys:
                # Odrzucenie klawiszy sprzed początku bodźca
                if key.rt < self.stimulus_onset:
                    continue

                # Obsługa klawisza przerwania
                if key.name == self.escape_key:
                    raise KeyboardInterrupt(
                        "Eksperyment przerwany przez uczestnika."
                    )

                # Rozpoznawanie odpowiedzi
                if key.name == self.yes_key:
                    participant_answer = 1
                elif key.name == self.no_key:
                    participant_answer = 0
                else:
                    continue

                # Czas odpowiedzi na wspólnej osi czasu
                self.response_time = key.rt

                # Czas reakcji względem początku bodźca
                reaction_time = ( self.response_time - self.stimulus_onset )

                # Usunięcie bodźca
                self.window.flip()

                return {
                    "participant_answer": participant_answer,
                    "stimulus_onset": self.stimulus_onset,
                    "response_time": self.response_time,
                    "reaction_time": reaction_time
                }

            # Krótka przerwa ograniczająca obciążenie CPU 
            core.wait(0.001)

    # ======================================
    # ZAMKNIĘCIE OKNA
    # ======================================

    def close(self):

        if self.window is not None:

            self.window.close()

            self.window = None
            self.keyboard = None
            self.stimulus = None
