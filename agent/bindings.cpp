#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <filesystem>
#include <stdexcept>
#include <string>
#include <vector>

#include "book.h"
#include "filemanager.h"
#include "library.h"
#include "user.h"

namespace py = pybind11;

namespace {

std::filesystem::path requireDataDirectory(const std::string& dataDir) {
    if (dataDir.empty() || !std::filesystem::is_directory(dataDir)) {
        throw std::runtime_error("Répertoire de données invalide : " + dataDir);
    }
    return std::filesystem::path(dataDir);
}

std::vector<Book> copyBooks(const std::vector<Book*>& books) {
    std::vector<Book> result;
    result.reserve(books.size());
    for (const Book* book : books) {
        if (book != nullptr) {
            result.push_back(*book);
        }
    }
    return result;
}

std::vector<User> copyUsers(const std::vector<User*>& users) {
    std::vector<User> result;
    result.reserve(users.size());
    for (const User* user : users) {
        if (user != nullptr) {
            result.push_back(*user);
        }
    }
    return result;
}

class PyLibrary {
public:
    explicit PyLibrary(const std::string& dataDir)
        : dataDir_(requireDataDirectory(dataDir)),
          fileManager_((dataDir_ / "books.txt").string(), (dataDir_ / "users.txt").string()) {
        fileManager_.loadLibraryData(library_);
    }

    std::string dataDir() const { return dataDir_.string(); }

    bool addBook(const std::string& title, const std::string& author, const std::string& isbn) {
        if (library_.findBookByISBN(isbn) != nullptr) {
            return false;
        }
        library_.addBook(Book(title, author, isbn));
        return true;
    }

    bool removeBook(const std::string& isbn) {
        return library_.removeBook(isbn);
    }

    std::vector<Book> searchBooksByTitle(const std::string& title) {
        return copyBooks(library_.searchBooksByTitle(title));
    }

    std::vector<Book> searchBooksByAuthor(const std::string& author) {
        return copyBooks(library_.searchBooksByAuthor(author));
    }

    std::vector<Book> getAllBooks() {
        return copyBooks(library_.getAllBooks());
    }

    std::vector<Book> getAvailableBooks() {
        return copyBooks(library_.getAvailableBooks());
    }

    bool addUser(const std::string& name, const std::string& userId) {
        if (library_.findUserById(userId) != nullptr) {
            return false;
        }
        library_.addUser(User(name, userId));
        return true;
    }

    std::vector<User> getAllUsers() {
        return copyUsers(library_.getAllUsers());
    }

    bool checkOutBook(const std::string& isbn, const std::string& userId) {
        return library_.checkOutBook(isbn, userId);
    }

    bool returnBook(const std::string& isbn) {
        return library_.returnBook(isbn);
    }

    py::dict statistics() {
        py::dict stats;
        stats["total_books"] = library_.getTotalBooks();
        stats["available_books"] = library_.getAvailableBookCount();
        stats["checked_out_books"] = library_.getCheckedOutBookCount();
        stats["total_users"] = static_cast<int>(library_.getAllUsers().size());
        return stats;
    }

    bool saveData() {
        return fileManager_.saveLibraryData(library_);
    }

    bool createBackup() {
        try {
            fileManager_.createBackup();
            return true;
        } catch (const std::exception&) {
            return false;
        }
    }

private:
    std::filesystem::path dataDir_;
    FileManager fileManager_;
    Library library_;
};

}  // namespace

PYBIND11_MODULE(bibliotheque_py, m) {
    m.doc() = "Bindings Python pour le système de gestion de bibliothèque.";

    py::class_<Book>(m, "Book")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&, const std::string&>(),
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def_property_readonly("title", &Book::getTitle)
        .def_property_readonly("author", &Book::getAuthor)
        .def_property_readonly("isbn", &Book::getISBN)
        .def_property_readonly("is_available", &Book::getAvailability)
        .def_property_readonly("borrower_id", &Book::getBorrowerId)
        .def("to_string", &Book::toString)
        .def("to_file_format", &Book::toFileFormat)
        .def("__str__", &Book::toString)
        .def("__repr__", [](const Book& book) {
            return "Book(title=" + book.getTitle() + ", author=" + book.getAuthor() +
                   ", isbn=" + book.getISBN() + ", available=" +
                   (book.getAvailability() ? "True" : "False") + ")";
        });

    py::class_<User>(m, "User")
        .def(py::init<>())
        .def(py::init<const std::string&, const std::string&>(),
             py::arg("name"), py::arg("user_id"))
        .def_property_readonly("name", &User::getName)
        .def_property_readonly("user_id", &User::getUserId)
        .def_property_readonly("borrowed_books", &User::getBorrowedBooks)
        .def_property_readonly("number_of_borrowed_books", &User::getNumberOfBorrowedBooks)
        .def("to_string", &User::toString)
        .def("to_file_format", &User::toFileFormat)
        .def("__str__", &User::toString)
        .def("__repr__", [](const User& user) {
            return "User(name=" + user.getName() + ", user_id=" + user.getUserId() + ")";
        });

    py::class_<PyLibrary>(m, "Library")
        .def(py::init<const std::string&>(), py::arg("data_dir"))
        .def_property_readonly("data_dir", &PyLibrary::dataDir)
        .def("add_book", &PyLibrary::addBook,
             py::arg("title"), py::arg("author"), py::arg("isbn"))
        .def("remove_book", &PyLibrary::removeBook, py::arg("isbn"))
        .def("search_books_by_title", &PyLibrary::searchBooksByTitle, py::arg("title"))
        .def("search_books_by_author", &PyLibrary::searchBooksByAuthor, py::arg("author"))
        .def("get_all_books", &PyLibrary::getAllBooks)
        .def("get_available_books", &PyLibrary::getAvailableBooks)
        .def("add_user", &PyLibrary::addUser, py::arg("name"), py::arg("user_id"))
        .def("get_all_users", &PyLibrary::getAllUsers)
        .def("check_out_book", &PyLibrary::checkOutBook,
             py::arg("isbn"), py::arg("user_id"))
        .def("return_book", &PyLibrary::returnBook, py::arg("isbn"))
        .def("statistics", &PyLibrary::statistics)
        .def("save_data", &PyLibrary::saveData)
        .def("create_backup", &PyLibrary::createBackup)
        .def("__repr__", [](const PyLibrary& library) {
            return "Library(data_dir=" + library.dataDir() + ")";
        });
}
