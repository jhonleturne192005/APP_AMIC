@echo off
setlocal EnableDelayedExpansion

set "command[0]=gcc --version"
set "command[1]=g++ --version"
set "command[2]=gcc -dumpmachine"
set "command[3]=g++ -dumpmachine"

set "contador=0"
set "total=3"

:LOOP

if %contador% GTR !total! goto :CONTINUE

for /f "tokens=1" %%a in ('!command[%contador%]!') do (
  echo proceso evaluado %%a
  if "%%a"=="gcc" (
    echo Es GCC %contador%
  ) else if "%%a"=="g++" (
    echo Es G++ %contador%
  ) else if "%%a"=="x86_64-w64-mingw32" (
    echo Correcto, !command[%contador%]! es de 64 bits
  ) else if "%%a"=="i686-w64-mingw32" (
    echo Error, !command[%contador%]! es de 32 bits, usar uno de 64 bits
    exit /b
  ) else ( 
    echo Error, no se reconoce !command[%contador%]! %%a
    exit /b
  )
  set /a contador+=1
  GOTO :LOOP
)

:CONTINUE

echo Evaluacion finalizada.

pause

set /p opcion=¿Desea eliminar la compilación anterior? (S/N): 

set value=na
:: ejecuta comando de poweshell para convertir a minusculas
for /f "delims=" %%i in ('powershell -nologo -command "'%opcion%'.ToLower()"') do set "value=%%i"

IF %value% equ s (
  echo Eliminando....
  :: Se pone call caso contrario se ejecuta el script pero no regresa, es decir termina directamente en el otro script
  :: Sin call Reemplaza el proceso actual. El padre muere.
  call encry_build_delete.bat
  pause
)

echo ----Compilando Proyecto----
cd build/windows

echo Construyendo Archivos
cmake ../../encrypted/

echo Compilando....
cmake --build .

echo compilacion finalizada