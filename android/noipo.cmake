# Passed as CMAKE_PROJECT_INCLUDE to every Android build: it runs after each project() and empties the link-time
# optimisation flags. armGBA asks for LTO (INTERPROCEDURAL_OPTIMIZATION), and LTO bitcode loses Android's emulated
# TLS below API 29, the app's floor being 26: the link then fails on __emutls_v.videoDrawSkipped. The cores lose only
# cross-file inlining.
set(CMAKE_C_COMPILE_OPTIONS_IPO "")
set(CMAKE_C_LINK_OPTIONS_IPO "")
set(CMAKE_CXX_COMPILE_OPTIONS_IPO "")
set(CMAKE_CXX_LINK_OPTIONS_IPO "")
