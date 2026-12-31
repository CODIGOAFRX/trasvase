# Entorno de compilación de Trasvase. Se carga con: source scripts/entorno.sh
# Todo vive en D:\herramientas\blood para no ocupar sitio en C:.
_tv_H=/d/herramientas/blood
_tv_W=D:/herramientas/blood
_tv_LLVM=$(ls -d $_tv_H/llvm/llvm-mingw-* | head -1)
_tv_MSVC_V=$(ls $_tv_H/winsdk/VC/Tools/MSVC | head -1)
_tv_SDK_V=$(ls "$_tv_H/winsdk/Windows Kits/10/Include" | head -1)
_tv_VC="$_tv_W/winsdk/VC/Tools/MSVC/$_tv_MSVC_V"
_tv_KIT="$_tv_W/winsdk/Windows Kits/10"
export PATH="$_tv_H/blood/bin:$_tv_LLVM/bin:$PATH"
export BLOOD_CC="$(cygpath -m "$_tv_LLVM/bin/clang.exe")"
export LIB="$_tv_VC/lib/x64;$_tv_KIT/Lib/$_tv_SDK_V/um/x64;$_tv_KIT/Lib/$_tv_SDK_V/ucrt/x64"
export INCLUDE="$_tv_VC/include;$_tv_KIT/Include/$_tv_SDK_V/ucrt;$_tv_KIT/Include/$_tv_SDK_V/um;$_tv_KIT/Include/$_tv_SDK_V/shared"
export BLOOD_CACHE_DIR="$_tv_W/cache"
export BLOOD_CACHE="$_tv_W/cache"
# Sin esto sólo arranca en procesadores con AVX2.
export BLOOD_CPU=x86-64
