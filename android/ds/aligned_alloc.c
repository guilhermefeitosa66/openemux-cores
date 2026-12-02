// aligned_alloc for Android below API 28 (dsperate_android.h declares it). posix_memalign's memory is released by
// free(), as aligned_alloc's is.
#include <stdlib.h>

#if defined(__ANDROID__) && __ANDROID_API__ < 28
void* aligned_alloc(size_t alignment, size_t size) {
  void* p = NULL;
  if (alignment < sizeof(void*)) alignment = sizeof(void*);
  return posix_memalign(&p, alignment, size) == 0 ? p : NULL;
}
#endif
