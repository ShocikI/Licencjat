
class EEGConnector:

    def __init__(self, configuration):

        self.configuration = configuration

        self.connected = False

        self.connection = configuration["connection"]

        self.markers = configuration["markers"]

    # ======================================
    # SPRAWDZANIE KONFIGURACJI
    # ======================================

    def validate_configuration(self):

        if not self.configuration["enabled"]:

            return False, "Komunikacja EEG jest wyłączona."

        if not self.connection["host"].strip():

            return False, "Nie podano adresu IP BrainVision."

        if self.connection["port"] is None:

            return False, "Nie podano portu BrainVision."

        if not self.markers["enabled"]:

            return False, "Markery EEG są wyłączone."

        if not self.markers["mapping"]:

            return False, "Brak mapowania markerów."

        return True, None

    # ======================================
    # POBIERANIE KODU MARKERA
    # ======================================

    def get_marker_code(self, event_type):

        mapping = self.markers["mapping"]

        if event_type not in mapping:

            raise ValueError(
                f"Nieznany typ zdarzenia: {event_type}"
            )

        return mapping[event_type]

    # ======================================
    # STAN POŁĄCZENIA
    # ======================================

    def is_connected(self):

        return self.connected

    # ======================================
    # ROZŁĄCZENIE
    # ======================================

    def disconnect(self):

        self.connected = False

        return True
