##################
# Début de l'en-tête.
cmake_minimum_required( VERSION 3.16 ) # Minimum 3.16 requis pour FetchContent + CUDA moderne

project( SAINT_VENANT_GPU VERSION 2026 LANGUAGES CXX CUDA )

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

set(CMAKE_CUDA_STANDARD 17)
set(CMAKE_CUDA_STANDARD_REQUIRED ON)

# Le répertoire dans lequel sont mis les exécutables
set( CMAKE_RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}" )

# Passage des warnings au compilateur C++ hôte uniquement (compatible nvcc)
add_compile_options($<$<COMPILE_LANGUAGE:CXX>:-Wall>)
add_compile_options($<$<COMPILE_LANGUAGE:CUDA>:-Xcompiler=-Wall>)

set( CMAKE_SKIP_INSTALL_RULES True )
# Fin de l'en-tête
##################

##################
# Téléchargement automatique des dépendances (Kokkos & TOML)
include(FetchContent)

# 1. Configuration des options Kokkos avant de le télécharger
set(Kokkos_ENABLE_CUDA ON CACHE BOOL "" FORCE)
set(Kokkos_ENABLE_CUDA_LAMBDA ON CACHE BOOL "" FORCE)
# Sur Colab (T4), passez -DKokkos_ARCH_TURING75=ON dans la ligne de commande cmake

FetchContent_Declare(
  Kokkos
  GIT_REPOSITORY https://github.com
  GIT_TAG 4.4.01
  GIT_SHALLOW TRUE
)

# 2. Bibliothèque TOML (toml11 : #include <toml.hpp>)
FetchContent_Declare(
  toml11
  GIT_REPOSITORY https://github.com
  GIT_TAG v4.2.0
  GIT_SHALLOW TRUE
)

FetchContent_MakeAvailable(Kokkos toml11)
##################

##################
# Options spécifiques à ce projet.

if(NOT CMAKE_BUILD_TYPE)
  set( CMAKE_BUILD_TYPE "Release" ) # Release conseillé pour le GPU
endif()

set( TARGET_NAME "saint_venant_${CMAKE_BUILD_TYPE}" )

# Recherche automatique des fichiers '.cpp' et '.cu' dans src/
file( GLOB PROJECT_COMPILATION_FILE_LIST "src/*.cpp" "src/*.cu" )

add_executable( ${TARGET_NAME} ${PROJECT_COMPILATION_FILE_LIST} )

# Ajoute les répertoires d'en-têtes locaux si vous avez un dossier include/
target_include_directories( ${TARGET_NAME} PUBLIC "include" )

# Liaison avec Kokkos et toml11
target_link_libraries( ${TARGET_NAME} PUBLIC Kokkos::kokkos toml11::toml11 )

# Fin des options spécifiques à ce projet.
##################
