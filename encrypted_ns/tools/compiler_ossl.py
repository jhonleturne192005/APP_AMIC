import os
import sys
import subprocess
from pathlib import Path

"""
command: 
    Pasa el comando a ejecutar.
env: 
    Diccionario con las variables de entorno que usará el subproceso (por ejemplo, PATH, MSYSTEM, CHERE_INVOKING). Si es None, hereda el entorno actual de Python.
    en pocas palabras permite pasar variables de entorno a la consola.
cwd:
    cwd significa Current Working Directory (directorio de trabajo actual). Sirve para indicarle a subprocess.run en qué carpeta debe ubicarse antes de ejecutar el comando.
    Es el equivalente a hacer un cd a esa carpeta justo antes de lanzar command, pero sin cambiar la carpeta donde está corriendo tu script de Python.
    Si omites cwd (o es None): El comando se ejecutará en la misma carpeta desde donde lanzaste tu script de Python, y perl Configure fallará porque no encontrará el archivo Configure ahí.
capture_output: 
    Si es True, captura la salida estándar (stdout) y de error (stderr) en el objeto devuelto en lugar de imprimirlas en consola.
    Imprime el progreso en vivo en la consola
text: 
    Si es True, devuelve stdout y stderr como cadenas de texto (str) en lugar de bytes.
check: 
    Si es True, lanza una excepción subprocess.CalledProcessError automáticamente si el comando termina con un código de error distinto de 0.
"""
def run_bash(command,env,check=False,capture=False,text=False,cwd=None):
    result_sp=subprocess.run(
        [
            BASH,
            "-lc",
            command
        ],
        cwd=cwd,
        env=env,
        capture_output=capture,
        text=text,
        check=check
    )
    
    return result_sp

# ------------------------------------------------------------------------------------------------

PROJECT = Path(__file__).resolve().parent.parent
print("Ruta del proyecto: ", PROJECT)
PERL_BIN = PROJECT / "tools" / "perl" / "strawberry-perl-5.42.3.1-64bit-portable" / "perl" / "bin"
NASM_BIN = PROJECT / "tools" / "nasm"

rxx={
    "perl": PERL_BIN,
    "nasm": NASM_BIN
}

for key in rxx:
    if os.path.exists(rxx[key]):
        print("La ruta de {0} existe".format(key))
    else:
        print("La ruta {0} no existe".format(key))
        sys.exit(1) 


# ***********************************************

MSYS = Path(r"E:/ProgramData/msys64")
BASH = MSYS / "usr" / "bin" / "bash.exe"

# https://www.msys2.org/docs/environments/
"""
    se encuentran variables como:
    "MSYSTEM": "UCRT64", #Indica a MSYS2 que queremos trabajar en el entorno UCRT64.
    "CHERE_INVOKING": "yes" #Indica al entorno de inicio de MSYS2 que debe respetar el directorio de trabajo establecido por el proceso que lo invoca, en lugar de cambiar automáticamente al directorio personal.
    -----
    **__import__("os").environ, --> Copia las variables de entorno actuales de Windows y El operador ** desempaqueta esas variables dentro del diccionario.
"""
result_sp1=run_bash(
    "echo $MSYSTEM && gcc --version && g++ --version && make --version",
    {
        **__import__("os").environ,
        "MSYSTEM": "UCRT64", 
        "CHERE_INVOKING": "yes" 
    },
    capture=True,
    text=True
)


"""
Propiedad	           | Contenido
result_sp1.stdout	   | Salida normal de los comandos.
result_sp1.stderr	   | Mensajes de error o advertencias.
result_sp1.returncode  | Código de salida del proceso.
"""
print("******************** result_sp1 *********************")
# El error 127 en una consola de comandos (como Bash en Linux o macOS) significa "command not found" (comando no encontrado). Este código indica que el sistema intentó ejecutar una instrucción o programa pero no pudo localizarlo en el sistema.
# MSYS2 retorna el código 127 porque utiliza Bash (un intérprete de comandos tipo Unix) y emula un entorno POSIX sobre Windows. Aunque tu sistema operativo sea Windows, la consola de MSYS2 no funciona como el Símbolo del sistema tradicional (cmd), sino que traduce las reglas y códigos de salida de Linux para que las herramientas funcionen igual.
if(result_sp1.returncode==127):
    print("stdout: ",result_sp1.stdout.strip())
    print("------------------------------------------------------------")
    print("stderr: ",result_sp1.stderr.strip())
    print("------------------------------------------------------------")
    print("returncode: ",str(result_sp1.returncode).strip())
    sys.exit(1) 
else:
    print("Complementos encontrados correctamente")
    print("stdout: ",result_sp1.stdout.strip())
print("*****************************************************")

# --------------------------------------------------------------------------------------------

PERL_BIN = PROJECT / "tools" / "perl" / "strawberry-perl-5.42.3.1-64bit-portable" / "perl" / "bin"
NASM_BIN = PROJECT / "tools" / "nasm" / "nasm-3.02rc13-win64" / "nasm-3.02rc13"


# Verificación rápida en Python de que los ejecutables existen en esas carpetas
assert (PERL_BIN / "perl.exe").is_file(), f"No existe perl.exe en: {PERL_BIN}"
assert (NASM_BIN / "nasm.exe").is_file(), f"No existe nasm.exe en: {NASM_BIN}"

print(f"perl.exe detectado en la ruta {PERL_BIN}")
print(f"nasm.exe detectado en la ruta {NASM_BIN}")


env = os.environ.copy()

env["MSYSTEM"] = "UCRT64"
env["CHERE_INVOKING"] = "1"

#env["CUSTOM_PERL"] = str(PERL_BIN.resolve())
env["CUSTOM_NASM"] = str(NASM_BIN.resolve())

#print(env)

# Se elimina con env.pop("PERL5LIB", None) por dos razones:
# Evitar choque entre versiones de Perl: Si tu Windows o MSYS2 tiene PERL5LIB apuntando a otro Perl (por ejemplo, el de MSYS2 o una versión vieja), tu Strawberry Perl portable intentará cargar módulos de esa otra instalación y fallará con errores de compatibilidad al ejecutar perl Configure. Al borrarla, obligas a Strawberry Perl a usar solo sus propios módulos internos.
# El , None evita errores en Python: Si PERL5LIB no existe en el diccionario env, un env.pop("PERL5LIB") simple lanzaría un KeyError y detendría tu script. Pasar None como segundo argumento hace que simplemente la ignore si no está definida.
#env.pop("PERL5LIB", None)

print("888888888888888888888888")
print("PERL5LIB" in env) 
print("888888888888888888888888")

# Añadir Perl y NASM portables
# esta forma no se usa porque bash.exe -lc borra por completo tu env["PATH"] de Windows. Al iniciarse con -l (login shell), MSYS2 ejecuta /etc/profile y reemplaza PATH únicamente con sus rutas internas (/ucrt64/bin:/usr/bin:/bin), descartando PERL_BIN y NASM_BIN.
# Para que bash.exe no borre tus rutas, no las metas en env["PATH"]; pásalas en variables propias y agrégalas al PATH dentro del comando de Bash usando cygpath -u
#env["PATH"] = os.pathsep.join([
#    str(PERL_BIN),
#    str(NASM_BIN),
#    env.get("PATH", "") # si path ta vacio devuelve cadena vacia
#])

#cygpath es una utilidad de MSYS2/Cygwin que convierte rutas entre el formato Windows (C:\carpeta\bin) y el formato POSIX/Unix (/c/carpeta/bin).
#-u significa Unix: convierte una ruta estilo Windows a una ruta estilo Unix.
#$(cygpath -u  ruta1):$(cygpath -u ruta2):$(cygpath -u ruta3)
# printf es un comando estándar de Unix/POSIX que viene integrado (builtin) en Bash (y también existe como programa en /usr/bin/printf). Su nombre y sintaxis provienen directamente de la función printf() del lenguaje C.
# Se recomienda usar printf en lugar de echo por tres razones prácticas: 
#   1.Saltos de línea predecibles (\n): echo cambia de comportamiento según el sistema.
#   2. No se confunde con guiones (-): Si quieres imprimir un texto que empieza por guion (como -n, -e o --- titulo ---), echo puede creer que le estás pasando una opción del comando y fallar o comerse el texto. printf evita esto por completo.
#   3. Control exacto del formato: echo siempre agrega un salto de línea al final por defecto. Con printf tú decides exactamente dónde van los saltos de línea y puedes insertar

#'export PATH="$(cygpath -u "$CUSTOM_PERL"):$(cygpath -u "$CUSTOM_NASM"):$PATH" && '

cmd = (
    'export PATH="$(cygpath -u "$CUSTOM_NASM"):$PATH" && '
    'echo "$PATH" &&'
    'printf "\\n--- entorno de perl, nasm, gcc, g++ ---\\n" && '
    'which perl nasm gcc g++'
)

result_sp2=run_bash(
    cmd,
    env,
    capture=True,
    text=True
)

if(result_sp2.returncode==127):
    print("stdout: ",result_sp2.stdout.strip())
    print("------------------------------------------------------------")
    print("stderr: ",result_sp2.stderr.strip())
    print("------------------------------------------------------------")
    print("returncode: ",str(result_sp2.returncode).strip())
    sys.exit(1) 
else:
    print("Recursos encontrados correctamente")
    print("stdout: ",result_sp2.stdout.strip())
print("*****************************************************")

# **************************************** compilacion **************************************

# Ruta de salida donde se guardará la compilación (winwdows)
INSTALL_DIR_WINDOWS = PROJECT / "openssl" / "windows"

# Ruta de salida donde se guardará la compilación (android)
INSTALL_DIR_ANDROID = PROJECT / "openssl" / "android"

# ESTA RUTA es el código fuente de OpenSSL (la que contiene el archivo "Configure")
OPENSSL= PROJECT / "openssl_compiler" / "openssl-openssl-4.1.0" / "openssl-openssl-4.1.0"
OPENSSL_SRC = OPENSSL.resolve()

#verificacion del archivo configure de openssl
assert (OPENSSL_SRC / "Configure").is_file(), f"No se encontró el archivo 'Configure' en: {OPENSSL_SRC}"

env["INSTALL_DIR"] = str(INSTALL_DIR_WINDOWS)
#'make -j$(nproc) && '

makefile = OPENSSL_SRC / "Makefile"
final_bin = INSTALL_DIR_WINDOWS / "bin" / "openssl.exe"

print("Detectando número de unidades de procesamiento (núcleos/hilos lógicos de CPU) disponibles para el proceso actual")

result_sp3=run_bash(
    "nproc",
    env,
    capture=True,
    text=True,
)

if(result_sp3.returncode==127):
    print("stdout: ",result_sp3.stdout.strip())
    print("------------------------------------------------------------")
    print("stderr: ",result_sp3.stderr.strip())
    print("------------------------------------------------------------")
    print("returncode: ",str(result_sp3.returncode).strip())
    sys.exit(1) 
else:
    print("Unidades detectadas correctamente")
    print("stdout: ",result_sp3.stdout.strip())

print(f"El equipo cuenta con {result_sp3.stdout.strip()} núcleos/hilos lógicos de CPU")
cores=int(result_sp3.stdout.strip())

while(True):
    input_data = input("¿Desea utilizar todos los nucleos disponibles (s/n): ")
    lower_data=input_data.lower()
    if lower_data=='s' or lower_data=='n':
        if lower_data=='s':
            break
        else:
            while(True):
                try:
                    input_cores = int(input("Ingrese cuantos cores desea utilizar: "))
                    if input_cores<=cores:
                        cores=input_cores
                        break
                    else:
                        print(f"Error los cores a utilizar es mayor a los {cores} disponibles")
                        continue
                except ValueError:
                    print("Error: Debes ingresar solo números enteros.")
                    continue
            break
    else:
        print("Opción no válida")
        continue

env["ACTIVE_CORES"] = str(cores)

# --------------------------------------------------------------------------------

"""
cmd = (
    'export PATH="$(cygpath -u "$CUSTOM_NASM"):$PATH" && '
    'PREFIX="$(cygpath -u "$INSTALL_DIR")" && '
    'printf "\\n=== 1. Configurando ===\\n" && '
    'perl Configure mingw64 --prefix="$PREFIX" --openssldir="$PREFIX/ssl" no-makedepend && '
    'printf "\\n=== 2. Compilando ===\\n" && '
    'make -j$(nproc) && '
    'printf "\\n=== 3. Instalando ===\\n" && '
    'make install_sw'
)
"""


command_cmd=[
    (
        'export PATH="$(cygpath -u "$CUSTOM_NASM"):$PATH" && '
        'PREFIX="$(cygpath -u "$INSTALL_DIR")" && '
        'printf "\\n=== 0. Limpiando compilación previa ===\\n" && '
        'make distclean || true && '
        'printf "\\n=== 1. Configurando ===\\n" && '
        'perl Configure mingw64 --prefix="$PREFIX" --openssldir="$PREFIX/ssl" no-makedepend && '
        'printf "\\n=== 2. Compilando ===\\n" && '
        'make -j"$ACTIVE_CORES" && '
        'printf "\\n=== 3. Instalando ===\\n" && '
        'make install_sw'
    ),
    (
        'export PATH="$(cygpath -u "$CUSTOM_NASM"):$PATH" && '
        'PREFIX="$(cygpath -u "$INSTALL_DIR")" && '
        'printf "\\n=== 1. Compilando ===\\n" && '
        'make -j"$ACTIVE_CORES" && '
        'printf "\\n=== 2. Instalando ===\\n" && '
        'make install_sw'
    )
]

cmd=command_cmd[0]

if final_bin.is_file():
    print("OpenSSL ya está compilado e instalado.")
    
    while(True):
        print("[1] Compilar regenerando el Makefile")
        print("[2] Compilar sin regenerar el Makefile")
        print("[3] Salir")
        input_data = input("Seleccione una opcion: ")
        
        # python 3.10 o superior
        match input_data:
            case "1":
                break
            case "2":
                cmd=command_cmd[1]
                break
            case "3":
                sys.exit(1) 
            case _: 
                print("Opción no válida")
else:
    # Solo ejecuta Configure si NO existe el Makefile
    if makefile.is_file():
        while True:   
            input_data = input("Makefile detectado ¿Desea empezar desde el inicio? (s/n) ")
            lower_data=input_data.lower()
            if lower_data=='s' or lower_data=='n':
                if lower_data=='s':
                    cmd=command_cmd[0]
                    break
                else:
                    print("omitiendo Configure y retomando make...")
                    cmd=command_cmd[1]
                    break
            else:
                print("Opción no válida")
                continue
    else:
        print("Primera copilación")

result_sp4=run_bash(
    cmd,
    env,
    cwd=OPENSSL_SRC,
    capture=False,
    text=True,
    check=True
)
