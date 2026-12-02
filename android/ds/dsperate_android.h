// Forced into every source of the Android DS core (CMakeLists.txt): what bionic lacks or spells differently from
// glibc. The same answers as PokeDaisy's Android app (app/src/main/cpp/nds/dsperate_android.h upstream).
#pragma once

// bionic's <sys/user.h> defines PAGE_SIZE / PAGE_MASK as macros, which turn DSperate's own constants of those names
// (mem/page_table.h, its 2 KB guest page) into numbers. Included first, then undefined: the include guards keep
// them from coming back.
#include <limits.h>
#include <sys/user.h>
#undef PAGE_SIZE
#undef PAGE_MASK

#include <stddef.h>
// aligned_alloc is API 28; the app runs from 26. aligned_alloc.c defines it.
#if defined(__ANDROID__) && __ANDROID_API__ < 28
#ifdef __cplusplus
extern "C"
#endif
void* aligned_alloc(size_t alignment, size_t size);
#endif
