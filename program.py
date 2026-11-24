import os
from system.experiment_system import ExperimentSystem

def main():
    # Katalog główny projektu
    project_dir = os.path.dirname( os.path.abspath(__file__) )

    # Utworzenie systemu
    system = ExperimentSystem( project_dir )

    # Uruchomienie
    system.run()


if __name__ == "__main__":
    main()
