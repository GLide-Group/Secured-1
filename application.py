import customtkinter as ctk
import requests as req
from colorama import Fore, Back, Style

APP_NAME = "FastMoon"
APP_VERSION = "DEV-0.0.1"
COLOR_THEME = "blue"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme(COLOR_THEME)
app = ctk.CTk()
app.geometry("900x700")
app.title("FastMoon - Exam (Online'n Offline)")

app.mainloop()