import customtkinter as ctk
import tkinter as tk
import requests as req

APP_NAME = "FastMoon"
APP_VERSION = "DEV-0.0.1"
COLOR_THEME = "green"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme(COLOR_THEME)
app = ctk.CTk()
app.geometry("900x700")
app.title(f"{APP_NAME} - Exam (Online'n Offline)")
welcome = ctk.CTkLabel(master=app, text=f"Welcome to {APP_NAME}", font=("Arial", 20))
welcome.pack(anchor="nw")
underwelcome = ctk.CTkLabel(master=app, text="Select an exam to continue")
underwelcome.pack(anchor="nw")
button1 = ctk.CTkButton(master=app, text="Its Rainy taco")
button1.pack(anchor="center")
app.mainloop()