import customtkinter as ctk


def main() -> None:
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Test CustomTkinter")
    app.geometry("420x220")

    label = ctk.CTkLabel(
        app,
        text="Bienvenue dans l'application de test CustomTkinter",
        font=ctk.CTkFont(size=16),
    )
    label.pack(expand=True, padx=20, pady=20)

    app.mainloop()


if __name__ == "__main__":
    main()
