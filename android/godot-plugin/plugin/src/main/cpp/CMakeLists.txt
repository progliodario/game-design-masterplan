cmake_minimum_required(VERSION 3.22.1)
project(lifesim_android_kernel LANGUAGES CXX)

if(NOT ANDROID_ABI STREQUAL "arm64-v8a")
    message(FATAL_ERROR "LIFE SIMULATION WORLD Android kernel host currently supports arm64-v8a only")
endif()

set(PYTHON_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../jniLibs/${ANDROID_ABI}")
set(PYTHON_LIBRARY "${PYTHON_ROOT}/libpython3.13.so")
set(PYTHON_HEADERS "${CMAKE_CURRENT_SOURCE_DIR}/include/python3.13")

if(NOT EXISTS "${PYTHON_LIBRARY}")
    message(FATAL_ERROR "Embedded CPython shared library is missing: ${PYTHON_LIBRARY}")
endif()
if(NOT EXISTS "${PYTHON_HEADERS}/Python.h")
    message(FATAL_ERROR "Embedded CPython headers are missing: ${PYTHON_HEADERS}/Python.h")
endif()

add_library(python3.13 SHARED IMPORTED GLOBAL)
set_target_properties(python3.13 PROPERTIES IMPORTED_LOCATION "${PYTHON_LIBRARY}")

add_library(lifesim_android SHARED simulation_bridge_jni.cpp)
target_include_directories(lifesim_android PRIVATE "${PYTHON_HEADERS}")
target_compile_features(lifesim_android PRIVATE cxx_std_17)
target_compile_options(lifesim_android PRIVATE -Wall -Wextra -Werror=return-type -fvisibility=hidden)
target_link_options(lifesim_android PRIVATE "-Wl,--no-undefined")

find_library(android-log log)
target_link_libraries(lifesim_android PRIVATE python3.13 ${android-log} android)
