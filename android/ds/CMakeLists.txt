# The Nintendo DS core for Android: PokeDaisy's Linux DS core (linux/libretro-ds, DSperate underneath) with the
# fixes the NDK's clang and bionic need. They are the ones PokeDaisy's own Android app applies to DSperate
# (app/src/main/cpp/nds/dsperate.cmake and dsperate_android.h upstream). Nothing in the upstream tree is changed:
# the two sources clang refuses are copied into the build directory with the fix, and a header is forced into
# every file.
#
#   cmake -S android/ds -B build -DPD_SRC=<PokeDaisy tree> -DCMAKE_TOOLCHAIN_FILE=<ndk>/build/cmake/android.toolchain.cmake ...
cmake_minimum_required(VERSION 3.18)
project(openemux_android_ds LANGUAGES C CXX)
if(NOT PD_SRC)
  message(FATAL_ERROR "Pass -DPD_SRC=<the PokeDaisy source tree>")
endif()
if(NOT ANDROID)
  message(FATAL_ERROR "This wrapper is for the Android NDK toolchain")
endif()

add_subdirectory(${PD_SRC}/linux/libretro-ds ds)
set(DSPERATE_DIR ${PD_SRC}/third_party/dsperate-lr/DSperate)

set(FIXES_HEADER "${CMAKE_CURRENT_SOURCE_DIR}/dsperate_android.h")
foreach(target dsperate_core pd_ds_presentation pokedaisy_ds_libretro)
  target_compile_options(${target} PRIVATE "SHELL:-include \"${FIXES_HEADER}\"")
endforeach()
# aligned_alloc is API 28; the app runs from 26.
target_sources(pokedaisy_ds_libretro PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/aligned_alloc.c)

# bionic has pthread inside libc: there is no libpthread to link.
get_target_property(libs pokedaisy_ds_libretro LINK_LIBRARIES)
list(REMOVE_ITEM libs pthread)
set_target_properties(pokedaisy_ds_libretro PROPERTIES LINK_LIBRARIES "${libs}")

# Replaces each [from] with its [to] in src/core/[rel], into a copy the library builds instead. Each [from] must be
# there: a line that moved upstream fails the build instead of shipping a core without the fix.
function(dsperate_fix rel)
  file(READ "${DSPERATE_DIR}/src/core/${rel}" text)
  set(pairs ${ARGN})
  list(LENGTH pairs n)
  math(EXPR last "${n} - 1")
  foreach(i RANGE 0 ${last} 2)
    math(EXPR j "${i} + 1")
    list(GET pairs ${i} from)
    list(GET pairs ${j} to)
    string(FIND "${text}" "${from}" at)
    if(at EQUAL -1)
      message(FATAL_ERROR "'${from}' is not in DSperate's ${rel} any more: check the fix against the new source")
    endif()
    string(REPLACE "${from}" "${to}" text "${text}")
  endforeach()
  set(out "${CMAKE_CURRENT_BINARY_DIR}/dsperate-android/${rel}")
  file(WRITE "${out}" "${text}")
  get_target_property(srcs dsperate_core SOURCES)
  list(TRANSFORM srcs REPLACE "^${rel}$" "${out}")
  set_target_properties(dsperate_core PROPERTIES SOURCES "${srcs}")
  set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${DSPERATE_DIR}/src/core/${rel}")
endfunction()

# clang's arm_neon.h makes the intrinsics macros, where a braced vector's comma splits the arguments (arm64 only:
# x86_64 builds no NEON kernels).
get_target_property(srcs dsperate_core SOURCES)
if("gpu/kernels_neon.cpp" IN_LIST srcs)
  dsperate_fix(gpu/kernels_neon.cpp
    "uint32x2_t{c, cs}" "(uint32x2_t{c, cs})"
    "uint32x2_t{cd, c}" "(uint32x2_t{cd, c})")
endif()
# clang will not reinterpret_cast a const void* to a function pointer ("casts away qualifiers"); GCC does.
dsperate_fix(gpu/render3d.cpp
  "reinterpret_cast<GatherNFn>(sh.gather4)" "reinterpret_cast<GatherNFn>(const_cast<void*>(sh.gather4))")
