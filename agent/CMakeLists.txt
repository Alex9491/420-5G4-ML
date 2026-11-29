cmake_minimum_required(VERSION 3.21)
project(bibliotheque LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

add_library(bibliotheque_core STATIC
    book.cpp
    user.cpp
    library.cpp
    filemanager.cpp
)
target_include_directories(bibliotheque_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
set_target_properties(bibliotheque_core PROPERTIES POSITION_INDEPENDENT_CODE ON)
target_compile_options(bibliotheque_core PRIVATE -Wall -Wextra -Wpedantic)

add_executable(bibliotheque main.cpp)
target_link_libraries(bibliotheque PRIVATE bibliotheque_core)
target_compile_options(bibliotheque PRIVATE -Wall -Wextra -Wpedantic)

find_package(Python COMPONENTS Interpreter Development.Module REQUIRED)
execute_process(
    COMMAND ${Python_EXECUTABLE} -m pybind11 --cmakedir
    OUTPUT_VARIABLE PYBIND11_CMAKE_DIR
    OUTPUT_STRIP_TRAILING_WHITESPACE
)
if(NOT PYBIND11_CMAKE_DIR)
    message(FATAL_ERROR "pybind11 introuvable. Installez pybind11-dev ou pybind11 via pip.")
endif()
find_package(pybind11 CONFIG REQUIRED HINTS ${PYBIND11_CMAKE_DIR})

pybind11_add_module(bibliotheque_py bindings.cpp)
target_link_libraries(bibliotheque_py PRIVATE bibliotheque_core)
target_compile_options(bibliotheque_py PRIVATE -Wall -Wextra -Wpedantic)
