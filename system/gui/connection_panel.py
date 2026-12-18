
import tkinter as tk
from tkinter import ttk, messagebox


class ConnectionPanel(ttk.LabelFrame):

    def __init__(self, parent):
        super().__init__(
            parent,
            text="Konfiguracja połączenia EEG",
            padding=10
        )

        self.create_widgets()

    def create_widgets(self):

        # Producent
        ttk.Label(self, text="Producent:").grid(
            row=0, column=0, sticky="w", pady=5
        )

        self.manufacturer_var = tk.StringVar(value="Brain Products")

        manufacturer_entry = ttk.Entry(
            self,
            textvariable=self.manufacturer_var,
            state="readonly"
        )
        manufacturer_entry.grid(
            row=0, column=1, sticky="ew", pady=5
        )

        # Model wzmacniacza
        ttk.Label(self, text="Model wzmacniacza:").grid(
            row=1, column=0, sticky="w", pady=5
        )

        self.amplifier_var = tk.StringVar()

        ttk.Entry(
            self,
            textvariable=self.amplifier_var
        ).grid(row=1, column=1, sticky="ew", pady=5)

        # Wersja Recordera
        ttk.Label(self, text="Wersja Recorder:").grid(
            row=2, column=0, sticky="w", pady=5
        )

        self.recorder_version_var = tk.StringVar()

        ttk.Entry(
            self,
            textvariable=self.recorder_version_var
        ).grid(row=2, column=1, sticky="ew", pady=5)

        # Separator
        ttk.Separator(self).grid(
            row=3, column=0, columnspan=2,
            sticky="ew", pady=10
        )

        # Połączenie
        ttk.Label(self, text="Adres IP / Host:").grid(
            row=4, column=0, sticky="w", pady=5
        )

        self.host_var = tk.StringVar()

        ttk.Entry(
            self,
            textvariable=self.host_var
        ).grid(row=4, column=1, sticky="ew", pady=5)

        ttk.Label(self, text="Port:").grid(
            row=5, column=0, sticky="w", pady=5
        )

        self.port_var = tk.StringVar()

        ttk.Entry(
            self,
            textvariable=self.port_var
        ).grid(row=5, column=1, sticky="ew", pady=5)

        ttk.Label(self, text="Timeout (s):").grid(
            row=6, column=0, sticky="w", pady=5
        )

        self.timeout_var = tk.StringVar(value="5")

        ttk.Entry(
            self,
            textvariable=self.timeout_var
        ).grid(row=6, column=1, sticky="ew", pady=5)

        # Aktywacja EEG
        self.enabled_var = tk.BooleanVar(value=False)

        ttk.Checkbutton(
            self,
            text="Aktywuj komunikację EEG",
            variable=self.enabled_var
        ).grid(
            row=7, column=0, columnspan=2,
            sticky="w", pady=8
        )
        
        # Przycisk sprawdzania polaczenia
        ttk.Button(
            self,
            text="Sprawdź połączenie z EEG",
            command=self.check_connection
        ).grid(
            row=8,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=8
        )
        
        # Separacja markerów
        ttk.Separator(self).grid(
            row=9, column=0, columnspan=2,
            sticky="ew", pady=10
        )

        ttk.Label(
            self,
            text="Konfiguracja markerów",
            font=("Arial", 10, "bold")
        ).grid(
            row=10, column=0, columnspan=2,
            sticky="w", pady=5
        )

        self.markers_enabled_var = tk.BooleanVar(value=True)

        ttk.Checkbutton(
            self,
            text="Włącz markery",
            variable=self.markers_enabled_var
        ).grid(
            row=11, column=0, columnspan=2,
            sticky="w", pady=5
        )

        ttk.Label(self, text="Metoda markerowania:").grid(
            row=11, column=0, sticky="w", pady=5
        )

        self.marker_method_var = tk.StringVar()

        ttk.Entry(
            self,
            textvariable=self.marker_method_var
        ).grid(row=11, column=1, sticky="ew", pady=5)

        # Mapowanie markerów
        self.marker_vars = {}

        marker_types = [
            "TRIAL",
            "CALIBRATION",
            "EXPERIMENT_INTERRUPTED"
        ]

        for index, marker_type in enumerate(marker_types):
            row = 12 + index

            ttk.Label(
                self,
                text=f"{marker_type}:"
            ).grid(row=row, column=0, sticky="w", pady=5)

            variable = tk.StringVar()
            self.marker_vars[marker_type] = variable

            ttk.Entry(
                self,
                textvariable=variable
            ).grid(row=row, column=1, sticky="ew", pady=5)

        self.columnconfigure(1, weight=1)

    def load_configuration(self, config):

        self.manufacturer_var.set(
            config["device"]["manufacturer"]
        )

        self.amplifier_var.set(
            config["device"]["amplifier_model"]
        )

        self.recorder_version_var.set(
            config["device"]["recorder_version"]
        )

        self.enabled_var.set(config["enabled"])

        connection = config["connection"]

        self.host_var.set(connection["host"])
        self.port_var.set(
            "" if connection["port"] is None
            else str(connection["port"])
        )
        self.timeout_var.set(str(connection["timeout"]))

        markers = config["markers"]

        self.markers_enabled_var.set(markers["enabled"])
        self.marker_method_var.set(markers["method"])

        for marker_type, variable in self.marker_vars.items():
            variable.set(markers["mapping"].get(marker_type, ""))

    def get_configuration(self):

        port_value = self.port_var.get().strip()

        return {
            "enabled": self.enabled_var.get(),

            "device": {
                "manufacturer": self.manufacturer_var.get(),
                "amplifier_model": self.amplifier_var.get().strip(),
                "recorder_version": self.recorder_version_var.get().strip()
            },

            "connection": {
                "type": "brainvision_rcs2",
                "host": self.host_var.get().strip(),
                "port": int(port_value) if port_value else None,
                "timeout": float(self.timeout_var.get())
            },

            "markers": {
                "enabled": self.markers_enabled_var.get(),
                "method": self.marker_method_var.get().strip(),
                "mapping": {
                    marker_type: variable.get().strip()
                    for marker_type, variable in self.marker_vars.items()
                }
            }
        }

    def check_connection(self):

        if not self.enabled_var.get():
            messagebox.showwarning(
                "Połączenie EEG",
                "Najpierw aktywuj komunikację EEG."
            )
            return

        host = self.host_var.get().strip()
        port = self.port_var.get().strip()
        timeout = self.timeout_var.get().strip()

        if not host:
            messagebox.showwarning(
                "Brak adresu",
                "Podaj adres IP komputera z BrainVision Recorder."
            )
            return

        try:
            port = int(port)

            if not 1 <= port <= 65535:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Niepoprawny port",
                "Port musi być liczbą z zakresu 1–65535."
            )
            return

        try:
            timeout = float(timeout)

            if timeout <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Niepoprawny timeout",
                "Timeout musi być liczbą większą od zera."
            )
            return

        messagebox.showinfo(
            "Weryfikacja konfiguracji",
            "Parametry połączenia wyglądają poprawnie.\n\n"
            "UWAGA: Nie wykonano rzeczywistego testu połączenia.\n"
            "Komunikacja TCP/IP z BrainVision RCS 2 "
            "nie jest jeszcze zaimplementowana."
        )