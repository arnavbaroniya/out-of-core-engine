cmake_minimum_required(VERSION 3.16)
project(out_of_core_engine LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

option(ENABLE_ASAN "Enable AddressSanitizer and UndefinedBehaviorSanitizer" OFF)
option(ENABLE_TSAN "Enable ThreadSanitizer" OFF)

if (ENABLE_ASAN and ENABLE_TSAN):
    message(FATAL_ERROR "ENABLE_ASAN and ENABLE_TSAN cannot be enabled at the same time.")
endif()

find_package(Threads REQUIRED)

add_executable(ooc_engine
    src/main.cpp
)

target_include_directories(ooc_engine PRIVATE src)
target_compile_options(ooc_engine PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(ooc_engine PRIVATE Threads::Threads)

if (ENABLE_ASAN)
    target_compile_options(ooc_engine PRIVATE -fsanitize=address,undefined -fno-omit-frame-pointer -O1 -g)
    target_link_options(ooc_engine PRIVATE -fsanitize=address,undefined)
elseif(ENABLE_TSAN)
    target_compile_options(ooc_engine PRIVATE -fsanitize=thread -fno-omit-frame-pointer -O1 -g)
    target_link_options(ooc_engine PRIVATE -fsanitize=thread)
endif()