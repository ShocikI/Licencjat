
import numpy as np


class EEGSimulator:

    def __init__(
        self,
        sampling_rate=500,
        n_channels=1,
        noise_amplitude=5.0
    ):

        self.sampling_rate = sampling_rate
        self.n_channels = n_channels
        self.noise_amplitude = noise_amplitude

        # Dane EEG
        self.eeg_data = np.empty( (n_channels, 0) )

        # Znaczniki zdarzeń
        self.markers = []

        # Licznik próbek
        self.sample_count = 0

    # ======================================
    # GENEROWANIE SYGNAŁU EEG
    # ======================================

    def generate_background(self, duration):
        n_samples = int(
            duration * self.sampling_rate
        )

        noise = np.random.normal(
            0,
            self.noise_amplitude,
            (self.n_channels, n_samples)
        )

        self.eeg_data = np.concatenate(
            (self.eeg_data, noise),
            axis=1
        )

        self.sample_count += n_samples

        return noise

    # ======================================
    # GENEROWANIE KOMPONENTU N400
    # ======================================

    def generate_n400(
        self,
        amplitude=-5.0,
        latency=0.400,
        duration=0.200
    ):

        n_samples = int(
            duration * self.sampling_rate
        )

        time = np.arange(n_samples) / self.sampling_rate

        sigma = 0.050

        n400 = amplitude * np.exp(
            -((time - latency) ** 2) / (2 * sigma ** 2)
        )

        return n400

    # ======================================
    # REJESTRACJA MARKERA
    # ======================================

    def add_marker(self, marker_type, timestamp):
        self.markers.append({
            "marker_type": marker_type,
            "timestamp": timestamp,
            "sample": int(
                timestamp * self.sampling_rate
            )
        })


    # ======================================
    # DODAWANIE N400 DO SYGNALU EEG
    # ======================================

    def insert_n400(
        self,
        event_timestamp,
        amplitude=-5.0,
        latency=0.400,
        sigma=0.050,
        channel=0
    ):

        # Generowanie czasu probek
        times = (
            np.arange(self.sample_count)
            / self.sampling_rate
        )

        # Moment maksimum N400
        peak_time = event_timestamp + latency

        # Generowanie przebiegu N400
        n400 = amplitude * np.exp(
            -((times - peak_time) ** 2)
            / (2 * sigma ** 2)
        )

        # Dodanie N400 do sygnalu
        self.eeg_data[channel, :] += n400

        return {
            "peak_time": peak_time,
            "peak_sample": int(
                round(peak_time * self.sampling_rate)
            ),
            "amplitude": amplitude
        }
