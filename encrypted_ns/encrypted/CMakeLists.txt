cmake_minimum_required(VERSION 3.13)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
enable_language(CXX)
project(encrypted)

if(CMAKE_SIZEOF_VOID_P EQUAL 8)
    message(STATUS "Arquitectura de destino: 64 bits")
elseif(CMAKE_SIZEOF_VOID_P EQUAL 4)
    message(STATUS "Arquitectura de destino: 32 bits")
    message(FATAL_ERROR "Este proyecto no soporta arquitecturas de 32 bits. Por favor, compila para 64 bits.")
endif()

#file(GLOB_RECURSE SOURCE_FILES CONFIGURE_DEPENDS src/*.c src/*.cpp)

set(SOURCE_FILES
    src/b64/b64ossl.cpp
    src/encrypted/methods_encrypted.cpp
    src/file_manager/file_manager.cpp
    src/utils/data_structs.cpp
    src/utils/methods_globals.cpp
    src/utils/process_trim.cpp
    encrypted.cpp
)

# Creamos tu ejecutable a partir de tu archivo main.c
add_executable(${PROJECT_NAME} ${SOURCE_FILES})

# incluimos los headers
# la variable ${PROJECT_SOURCE_DIR} apunta al directorio que contiene el archivo CMakeLists.txt donde se ejecutó el comando project()
target_include_directories(${PROJECT_NAME} PUBLIC ${PROJECT_SOURCE_DIR}/includes/)

# openSSL

# Resuelve D:/recurso/.../encrypted_ns/openssl/windows de forma relativa y portable
# función de CMake que sirve para extraer o transformar partes de una ruta de archivo o carpeta (por ejemplo: sacar solo el nombre del archivo, su extensión, o convertir una ruta relativa en absoluta).
get_filename_component(OPENSSL_ROOT_DIR
    "${CMAKE_CURRENT_SOURCE_DIR}/../openssl/windows"
    ABSOLUTE
)

# Le indica al buscador de CMake que prefiera enlazar con las librerías dinámicas (.dll en Windows, .so en Linux) en lugar de las estáticas (.lib puras o .a).
# Tu ejecutable final (.exe) será más ligero, pero necesitarás copiar los archivos .dll de OpenSSL (como libssl-3-x64.dll y libcrypto-3-x64.dll) junto a tu programa cuando lo distribuyas o ejecutes.
set(OPENSSL_USE_STATIC_LIBS FALSE)

# Ejecuta el script interno FindOpenSSL de CMake. Este script utiliza la variable OPENSSL_ROOT_DIR (que definiste en el paso anterior) para localizar los encabezados (.h) y los archivos binarios/librerías compiladas.
find_package(OpenSSL REQUIRED)

# Vincula headers (include/) y librerías (libcrypto y libssl)
# Es el target (objetivo) de tu proyecto, es decir, el ejecutable o librería que estás construyendo.

target_link_libraries(encrypted PRIVATE OpenSSL::SSL OpenSSL::Crypto)

# Copia automáticamente libcrypto-*.dll y libssl-*.dll junto a encrypted.exe al compilar
if(WIN32 AND NOT OPENSSL_USE_STATIC_LIBS)
    
    # Busca todos los archivos .dll (libcrypto-*.dll y libssl-*.dll) dentro de la carpeta bin/ de tu OpenSSL compilado y guarda sus rutas en la variable OPENSSL_DLLS
    file(GLOB OPENSSL_DLLS "${OPENSSL_ROOT_DIR}/bin/*.dll")

    # Engancha una tarea automática en el proceso de construcción que se dispara justo después (POST_BUILD) de que encrypted.exe termina de compilarse y enlazarse con éxito.
    add_custom_command(TARGET encrypted POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_if_different # Invoca la herramienta interna de CMake en modo comando (-E) para copiar los archivos de forma portable, transfiriendo las .dll únicamente si no existen en el destino o si cambiaron de versión (evita copias redundantes en compilaciones incrementales).

            ${OPENSSL_DLLS}
            $<TARGET_FILE_DIR:encrypted> #la carpeta exacta donde cayó encrypted.exe al terminar de compilar
    )
endif()
