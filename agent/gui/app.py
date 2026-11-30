import sys
import warnings
from pathlib import Path
from tkinter import PhotoImage, messagebox, simpledialog

import customtkinter as ctk

BASE_DIR = Path(__file__).resolve().parent
BUILD_DIR = BASE_DIR.parent / "build"
DATA_DIR = BASE_DIR.parent / "data"
ICON_DIR = BASE_DIR / "icon"

if str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

try:
    import bibliotheque_py
except ImportError as exc:
    raise SystemExit(
        "Module bibliotheque_py introuvable. Compilez-le depuis agent/ avec :\n"
        "  cmake -S . -B build -DPython_EXECUTABLE=/usr/bin/python3\n"
        "  cmake --build build -j"
    ) from exc

PAGES = ("Livres", "Utilisateurs", "Paramètres")

PAGE_TITLES = {
    "Livres": "Bibliothèque Livres",
    "Utilisateurs": "Bibliothèque Utilisateurs",
    "Paramètres": "Bibliothèque Paramètres",
}

CARD_BORDER = ("gray70", "gray30")
CELL_BG = ("gray98", "gray17")
HEADER_BG = ("gray90", "gray22")
MUTED_TEXT = ("gray30", "gray75")


def make_card(parent) -> ctk.CTkFrame:
    return ctk.CTkFrame(
        parent,
        corner_radius=0,
        border_width=1,
        border_color=CARD_BORDER,
        fg_color=("gray97", "gray14"),
    )


def make_cell(parent, text: str, row: int, column: int, header: bool = False) -> ctk.CTkFrame:
    cell = ctk.CTkFrame(
        parent,
        corner_radius=0,
        border_width=1,
        border_color=CARD_BORDER,
        fg_color=HEADER_BG if header else CELL_BG,
    )
    cell.grid(row=row, column=column, sticky="nsew", padx=(0, 1), pady=(0, 1))
    label = ctk.CTkLabel(
        cell,
        text=text,
        anchor="center" if header else "w",
        justify="center" if header else "left",
        wraplength=150,
        font=ctk.CTkFont(size=12, weight="bold" if header else "normal"),
    )
    label.pack(fill="both", expand=True, padx=6, pady=8)
    return cell


def build_add_form(
    parent,
    title: str,
    fields: tuple[str, ...],
) -> tuple[ctk.CTkFrame, dict[str, ctk.CTkEntry], ctk.CTkButton]:
    form = make_card(parent)
    form.grid_columnconfigure(0, weight=1)

    title_label = ctk.CTkLabel(
        form,
        text=title,
        font=ctk.CTkFont(size=16, weight="bold"),
    )
    title_label.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 24))

    entries: dict[str, ctk.CTkEntry] = {}
    for index, field in enumerate(fields, start=1):
        label = ctk.CTkLabel(form, text=field, anchor="w")
        label.grid(row=index * 2 - 1, column=0, sticky="ew", padx=16, pady=(0, 6))
        entry = ctk.CTkEntry(form, height=34)
        entry.grid(row=index * 2, column=0, sticky="ew", padx=16, pady=(0, 18))
        entries[field] = entry

    add_button = ctk.CTkButton(
        form,
        text="Ajouter",
        height=40,
        corner_radius=20,
        fg_color="transparent",
        border_width=1,
        text_color=("gray10", "gray90"),
    )
    add_button.grid(row=7, column=0, sticky="ew", padx=40, pady=(8, 24))
    return form, entries, add_button


class BooksPage(ctk.CTkFrame):
    def __init__(self, master, library):
        super().__init__(master, fg_color="transparent")
        self.library = library
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.filter_mode = "title"

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="Rechercher par titre",
            height=40,
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 24))
        self.search_entry.bind("<Return>", lambda event: self.search_books())
        self.search_entry.bind("<KP_Enter>", lambda event: self.search_books())

        self.filter_icon = PhotoImage(file=str(ICON_DIR / "filter.png"))
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=".*Given image is not CTkImage.*")
            self.filter_button = ctk.CTkButton(
                toolbar,
                text="Filtre : Titre",
                width=180,
                height=32,
                fg_color="transparent",
                border_width=1,
                text_color=("gray10", "gray90"),
                image=self.filter_icon,
                compound="left",
                command=self.toggle_filter_mode,
            )
        self.filter_button.grid(row=0, column=1)

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=1, column=0, sticky="w", pady=(0, 16))

        all_books_button = ctk.CTkButton(
            actions,
            text="Tous les livres",
            width=150,
            height=58,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
            command=self.show_all_books,
        )
        all_books_button.pack(side="left", padx=(0, 20))

        available_books_button = ctk.CTkButton(
            actions,
            text="Livres disponibles",
            width=150,
            height=58,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
            command=self.show_available_books,
        )
        available_books_button.pack(side="left")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=2, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, minsize=300)
        body.grid_rowconfigure(0, weight=1)

        table_card = make_card(body)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 24))
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        table_title = ctk.CTkLabel(
            table_card,
            text="Liste des livres",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        table_title.grid(row=0, column=0, sticky="ew", padx=12, pady=12)

        self.books_table = ctk.CTkScrollableFrame(
            table_card,
            fg_color="transparent",
            corner_radius=0,
        )
        self.books_table.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.books_table.grid_columnconfigure(0, weight=2)
        self.books_table.grid_columnconfigure(1, weight=2)
        self.books_table.grid_columnconfigure(2, weight=2)
        self.books_table.grid_columnconfigure(3, weight=2)
        self.books_table.grid_columnconfigure(4, weight=1)

        form, self.entries, add_button = build_add_form(
            body,
            "Ajouter livre",
            ("Titre", "Auteur", "ISBN"),
        )
        form.grid(row=0, column=1, sticky="nsew")
        add_button.configure(command=self.add_book)

        self.feedback_label = ctk.CTkLabel(form, text="", wraplength=240)
        self.feedback_label.grid(row=8, column=0, sticky="ew", padx=16, pady=(0, 16))

        self.refresh_books()

    def refresh_books(
        self,
        books=None,
        empty_message: str = "Aucun livre dans la bibliothèque.",
    ) -> None:
        for child in self.books_table.winfo_children():
            child.destroy()

        for column, text in enumerate(("Titre", "Auteur", "ISBN", "Statut", "Action")):
            make_cell(self.books_table, text, 0, column, header=True)

        if books is None:
            books = self.library.get_all_books()
        if not books:
            empty_label = ctk.CTkLabel(
                self.books_table,
                text=empty_message,
                text_color=MUTED_TEXT,
            )
            empty_label.grid(row=1, column=0, columnspan=5, sticky="ew", padx=8, pady=24)
            return

        for row, book in enumerate(books, start=1):
            status = (
                "Disponible"
                if book.is_available
                else f"Emprunté par {book.borrower_id}"
            )
            make_cell(self.books_table, book.title, row, 0)
            make_cell(self.books_table, book.author, row, 1)
            make_cell(self.books_table, book.isbn, row, 2)
            make_cell(self.books_table, status, row, 3)

            action_cell = ctk.CTkFrame(
                self.books_table,
                corner_radius=0,
                border_width=1,
                border_color=CARD_BORDER,
                fg_color=CELL_BG,
            )
            action_cell.grid(row=row, column=4, sticky="nsew", padx=(0, 1), pady=(0, 1))

            if book.is_available:
                action_text = "Emprunter"
                action_command = lambda selected=book: self.borrow_book(selected)
            else:
                action_text = "Retourner"
                action_command = lambda selected=book: self.return_book(selected)

            action_button = ctk.CTkButton(
                action_cell,
                text=action_text,
                height=24,
                width=88,
                font=ctk.CTkFont(size=11),
                command=action_command,
            )
            action_button.pack(pady=(5, 2))

            delete_button = ctk.CTkButton(
                action_cell,
                text="Supprimer",
                height=24,
                width=88,
                font=ctk.CTkFont(size=11),
                fg_color="transparent",
                border_width=1,
                text_color=("gray10", "gray90"),
                command=lambda selected=book: self.delete_book(selected),
            )
            delete_button.pack(pady=(0, 5))

    def show_all_books(self) -> None:
        self.refresh_books(self.library.get_all_books())

    def show_available_books(self) -> None:
        self.refresh_books(
            self.library.get_available_books(),
            empty_message="Aucun livre disponible.",
        )

    def toggle_filter_mode(self) -> None:
        self.filter_mode = "author" if self.filter_mode == "title" else "title"
        mode_label = "Titre" if self.filter_mode == "title" else "Auteur"
        self.filter_button.configure(text=f"Filtre : {mode_label}")
        self.search_entry.configure(
            placeholder_text=f"Rechercher par {mode_label.lower()}",
        )
        self.search_books()

    def search_books(self) -> None:
        query = self.search_entry.get().strip()
        if not query:
            self.refresh_books()
            return

        if self.filter_mode == "title":
            books = self.library.search_books_by_title(query)
        else:
            books = self.library.search_books_by_author(query)

        self.refresh_books(books, empty_message="Aucun livre trouvé.")

    def set_feedback(self, message: str, error: bool = False) -> None:
        color = ("#b00020", "#ff6b6b") if error else ("#1f7a1f", "#6fcf6f")
        self.feedback_label.configure(text=message, text_color=color)

    def add_book(self) -> None:
        title = self.entries["Titre"].get().strip()
        author = self.entries["Auteur"].get().strip()
        isbn = self.entries["ISBN"].get().strip()

        if not title or not author or not isbn:
            self.set_feedback("Tous les champs sont obligatoires.", error=True)
            return

        if not self.library.add_book(title, author, isbn):
            self.set_feedback("Un livre avec cet ISBN existe déjà.", error=True)
            return

        for entry in self.entries.values():
            entry.delete(0, "end")
        self.set_feedback("Livre ajouté.")
        self.refresh_books()

    def delete_book(self, book) -> None:
        if not book.is_available:
            self.set_feedback("Impossible de supprimer un livre emprunté.", error=True)
            return

        if not messagebox.askyesno(
            "Supprimer un livre",
            f"Supprimer « {book.title} » ({book.isbn}) ?",
        ):
            return

        if self.library.remove_book(book.isbn):
            self.set_feedback("Livre supprimé.")
            self.refresh_books()
        else:
            self.set_feedback("Livre introuvable.", error=True)

    def borrow_book(self, book) -> None:
        user_id = simpledialog.askstring(
            "Emprunter un livre",
            f"ID de l'utilisateur pour « {book.title} » :",
            parent=self,
        )
        if user_id is None:
            return

        user_id = user_id.strip()
        if not user_id:
            messagebox.showerror(
                "Emprunt impossible",
                "L'ID utilisateur est obligatoire.",
                parent=self,
            )
            return

        if not self.library.check_out_book(book.isbn, user_id):
            messagebox.showerror(
                "Emprunt impossible",
                "Vérifiez que l'ID utilisateur existe et que le livre est disponible.",
                parent=self,
            )
            return

        self.refresh_books()

    def return_book(self, book) -> None:
        if self.library.return_book(book.isbn):
            self.refresh_books()
            return

        messagebox.showerror(
            "Retour impossible",
            "Ce livre n'est pas emprunté ou est introuvable.",
            parent=self,
        )


class UsersPage(ctk.CTkFrame):
    def __init__(self, master, library):
        super().__init__(master, fg_color="transparent")
        self.library = library
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="Utilisateur",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="w")

        show_all_button = ctk.CTkButton(
            header,
            text="Afficher tous les utilisateurs",
            width=220,
            height=38,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "gray90"),
            command=self.show_all_users,
        )
        show_all_button.grid(row=0, column=1)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, minsize=300)
        body.grid_rowconfigure(0, weight=1)

        table_card = make_card(body)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 24))
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        table_title = ctk.CTkLabel(
            table_card,
            text="Liste des utilisateurs",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        table_title.grid(row=0, column=0, sticky="ew", padx=12, pady=12)

        self.users_table = ctk.CTkScrollableFrame(
            table_card,
            fg_color="transparent",
            corner_radius=0,
        )
        self.users_table.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.users_table.grid_columnconfigure(0, weight=2)
        self.users_table.grid_columnconfigure(1, weight=1)
        self.users_table.grid_columnconfigure(2, weight=2)
        self.users_table.grid_columnconfigure(3, weight=2)

        form, self.entries, add_button = build_add_form(
            body,
            "Ajouter utilisateur",
            ("Nom", "ID"),
        )
        form.grid(row=0, column=1, sticky="nsew")
        add_button.configure(command=self.add_user)

        self.feedback_label = ctk.CTkLabel(form, text="", wraplength=240)
        self.feedback_label.grid(row=8, column=0, sticky="ew", padx=16, pady=(0, 16))

        self.refresh_users()

    def refresh_users(
        self,
        users=None,
        empty_message: str = "Aucun utilisateur dans la bibliothèque.",
    ) -> None:
        for child in self.users_table.winfo_children():
            child.destroy()

        for column, text in enumerate(("Nom", "Id", "Livres empruntés", "ISBNs")):
            make_cell(self.users_table, text, 0, column, header=True)

        if users is None:
            users = self.library.get_all_users()
        if not users:
            empty_label = ctk.CTkLabel(
                self.users_table,
                text=empty_message,
                text_color=MUTED_TEXT,
            )
            empty_label.grid(row=1, column=0, columnspan=4, sticky="ew", padx=8, pady=24)
            return

        for row, user in enumerate(users, start=1):
            isbns = ", ".join(user.borrowed_books) if user.borrowed_books else "—"
            make_cell(self.users_table, user.name, row, 0)
            make_cell(self.users_table, user.user_id, row, 1)
            make_cell(self.users_table, str(user.number_of_borrowed_books), row, 2)
            make_cell(self.users_table, isbns, row, 3)

    def show_all_users(self) -> None:
        self.refresh_users()

    def set_feedback(self, message: str, error: bool = False) -> None:
        color = ("#b00020", "#ff6b6b") if error else ("#1f7a1f", "#6fcf6f")
        self.feedback_label.configure(text=message, text_color=color)

    def add_user(self) -> None:
        name = self.entries["Nom"].get().strip()
        user_id = self.entries["ID"].get().strip()

        if not name or not user_id:
            self.set_feedback("Tous les champs sont obligatoires.", error=True)
            return

        if not self.library.add_user(name, user_id):
            self.set_feedback("Un utilisateur avec cet ID existe déjà.", error=True)
            return

        for entry in self.entries.values():
            entry.delete(0, "end")
        self.set_feedback("Utilisateur ajouté.")
        self.refresh_users()


class SettingsPage(ctk.CTkFrame):
    def __init__(self, master, library):
        super().__init__(master, fg_color="transparent")
        self.library = library
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        title = ctk.CTkLabel(
            self,
            text="Paramètres",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="w")

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=1, column=0)
        content.grid_columnconfigure(0, minsize=640)

        actions = ctk.CTkFrame(content, fg_color="transparent")
        actions.grid(row=0, column=0, pady=(0, 12))

        for text, command in (
            ("Statistiques", self.show_statistics),
            ("Sauvegarder les données", self.save_data),
            ("Créer une sauvegarde", self.create_backup),
        ):
            button = ctk.CTkButton(
                actions,
                text=text,
                width=300,
                height=64,
                corner_radius=32,
                fg_color="transparent",
                border_width=1,
                text_color=("gray10", "gray90"),
                font=ctk.CTkFont(size=16),
                command=command,
            )
            button.pack(pady=12)

        stats_card = make_card(content)
        stats_card.grid(row=1, column=0, sticky="ew")
        for column in range(4):
            stats_card.grid_columnconfigure(column, weight=1)

        stats_title = ctk.CTkLabel(
            stats_card,
            text="Aperçu de la bibliothèque",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        stats_title.grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="ew",
            padx=16,
            pady=(14, 6),
        )

        self.stat_values: dict[str, ctk.CTkLabel] = {}
        for column, (key, caption) in enumerate(
            (
                ("total_books", "Livres"),
                ("available_books", "Disponibles"),
                ("checked_out_books", "Empruntés"),
                ("total_users", "Utilisateurs"),
            )
        ):
            value_label = ctk.CTkLabel(
                stats_card,
                text="0",
                font=ctk.CTkFont(size=28, weight="bold"),
            )
            value_label.grid(row=1, column=column, sticky="ew", pady=(0, 2))
            caption_label = ctk.CTkLabel(
                stats_card,
                text=caption,
                text_color=MUTED_TEXT,
            )
            caption_label.grid(row=2, column=column, sticky="ew", pady=(0, 14))
            self.stat_values[key] = value_label

        self.feedback_label = ctk.CTkLabel(content, text="", wraplength=600)
        self.feedback_label.grid(row=2, column=0, sticky="ew", pady=(10, 0))

        self.refresh_statistics()

    def refresh_statistics(self) -> bool:
        try:
            stats = self.library.statistics()
        except Exception as exc:
            self.set_feedback(f"Erreur : {exc}", error=True)
            return False

        for key, value_label in self.stat_values.items():
            value_label.configure(text=str(stats[key]))
        return True

    def show_statistics(self) -> None:
        if self.refresh_statistics():
            self.set_feedback("Statistiques actualisées.")

    def save_data(self) -> None:
        try:
            saved = self.library.save_data()
        except Exception as exc:
            self.set_feedback(f"Erreur : {exc}", error=True)
            return

        if saved:
            self.set_feedback("Données sauvegardées.")
        else:
            self.set_feedback("Échec de la sauvegarde des données.", error=True)

    def create_backup(self) -> None:
        try:
            if not self.library.save_data():
                self.set_feedback(
                    "Échec de la sauvegarde des données avant la copie.",
                    error=True,
                )
                return

            data_dir = Path(self.library.data_dir)
            for filename in ("books.txt.backup", "users.txt.backup"):
                (data_dir / filename).unlink(missing_ok=True)

            created = self.library.create_backup()
        except Exception as exc:
            self.set_feedback(f"Erreur : {exc}", error=True)
            return

        if created:
            self.set_feedback("Sauvegarde créée.")
        else:
            self.set_feedback("Échec de la création de la sauvegarde.", error=True)

    def set_feedback(self, message: str, error: bool = False) -> None:
        color = ("#b00020", "#ff6b6b") if error else ("#1f7a1f", "#6fcf6f")
        self.feedback_label.configure(text=message, text_color=color)


class BibliothequeApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Bibliothèque personnelle")
        self.geometry("1050x740")
        self.minsize(900, 650)

        self.bindings = bibliotheque_py
        self.library = bibliotheque_py.Library(str(DATA_DIR))
        self.nav_buttons: dict[str, ctk.CTkButton] = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 0))
        header.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(size=32, weight="bold"),
        )
        self.page_title.grid(row=0, column=0, pady=(0, 14))

        separator = ctk.CTkFrame(self, height=1, corner_radius=0, fg_color=CARD_BORDER)
        separator.grid(row=1, column=0, sticky="ew")

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=24, pady=20)
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)

        self.pages = {
            "Livres": BooksPage(content, self.library),
            "Utilisateurs": UsersPage(content, self.library),
            "Paramètres": SettingsPage(content, self.library),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.build_navigation()
        self.show_page("Livres")

    def build_navigation(self) -> None:
        navigation = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        navigation.grid(row=3, column=0, sticky="ew", padx=24, pady=(0, 18))

        for column, page_name in enumerate(PAGES):
            navigation.grid_columnconfigure(column, weight=1)
            button = ctk.CTkButton(
                navigation,
                text=page_name,
                width=160,
                height=36,
                fg_color="transparent",
                border_width=1,
                text_color=("gray10", "gray90"),
                command=lambda name=page_name: self.show_page(name),
            )
            button.grid(row=0, column=column, pady=4)
            self.nav_buttons[page_name] = button

    def show_page(self, page_name: str) -> None:
        if page_name not in self.pages:
            raise ValueError(f"Page inconnue : {page_name}")

        self.page_title.configure(text=PAGE_TITLES[page_name])
        if page_name == "Utilisateurs":
            self.pages[page_name].refresh_users()
        elif page_name == "Paramètres":
            self.pages[page_name].refresh_statistics()
        self.pages[page_name].tkraise()

        for name, button in self.nav_buttons.items():
            if name == page_name:
                button.configure(
                    fg_color=("gray75", "gray30"),
                    border_width=0,
                    text_color=("gray10", "gray95"),
                )
            else:
                button.configure(
                    fg_color="transparent",
                    border_width=1,
                    text_color=("gray10", "gray90"),
                )


def main() -> None:
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")

    app = BibliothequeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
