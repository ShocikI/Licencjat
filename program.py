
import os
import tkinter as tk

from system.gui.main_window import MainWindow


def main():

    project_dir = os.path.dirname( os.path.abspath(__file__) )

    root = tk.Tk()

    app = MainWindow( root, project_dir )

    root.mainloop()


if __name__ == "__main__":
    main()
