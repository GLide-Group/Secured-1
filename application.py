import customtkinter as ctk
import requests as req
from colorama import Fore, Back, Style

APP_NAME = "FastMoon"
APP_VERSION = "DEV-0.0.1"
COLOR_THEME = "green"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme(COLOR_THEME)
app = ctk.CTk()
app.geometry("900x700")
app.title(f"{APP_NAME} - Exam (Online'n Offline)")
welcome = ctk.CTkLabel(master=app, text=f"Welcome to {APP_NAME}", font=("Arial", 20))
welcome.place(anchor="nw")



app.mainloop()