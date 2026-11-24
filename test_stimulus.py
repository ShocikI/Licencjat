import json

from psychopy import core

from system.stimulus_presenter import StimulusPresenter


# Odczyt konfiguracji

with open(
    "eksperymenty/eksperyment_1/konfiguracja.json",
    "r",
    encoding="utf-8"
) as file:

    configuration = json.load(file)


# Wspólny zegar

session_clock = core.Clock()

presenter = StimulusPresenter(
    session_clock,
    configuration
)

try:

    result = presenter.present_sentence(
        "Chociaż kot przez większość dnia spokojnie "
        "odpoczywał na parapecie, wieczorem postanowił "
        "zeskoczyć na podłogę i pobiec do kuchni."
    )

    print("----------------------------------")
    print("WYNIK PREZENTACJI")
    print("----------------------------------")

    print("Odpowiedź:", result["participant_answer"])
    print("Początek bodźca:", result["stimulus_onset"])
    print("Czas odpowiedzi:", result["response_time"])
    print("Czas reakcji:", result["reaction_time"])

finally:

    presenter.close()