# Headless sanitizer stress

Requires the normal build dependencies, a compiler with ASan and UBSan, Python 3 and foot. Run with genuine pkg-config metadata for installed dependencies; e.g. if tllist is installed in a private prefix, put that prefix's `usr/lib/pkgconfig` in `PKG_CONFIG_PATH`. No system installation is needed if dependencies are already available.

```sh
PKG_CONFIG_PATH="$HOME/.hermes/cache/scratch/dwl-p2-real-tllist/usr/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}" \
  make sanitizer-stress XWAYLAND= XLIBS=
```

This builds a separate instrumented binary and starts it using a private headless Wayland socket and pixman renderer. Xwayland is disabled to keep this run headless and avoid global X sockets. It launches 100 real foot windows sequentially, waits for each title and then for the empty focused title after client exit, and terminates the compositor normally. Set `DWL_STRESS_COUNT` to a positive integer to change the count. The test-specific status output is enabled by `DWL_SWALLOW_TEST`. Set sanitizer options explicitly if desired; defaults enable leak detection and halt on errors. A nonzero compositor/client exit or timeout fails the harness. `make clean` removes the binary.

## Recorded run

See `sanitizer-stress-output.txt` for the exact combined output of the command above on 2026-12-11. Exit status was 0. ASan, UBSan and LeakSanitizer reported no errors or leaks for this run; no leak suppression was used. This is not proof of no leaks in other configurations: wlroots and other system libraries were not rebuilt with sanitizer instrumentation, Xwayland and GPU backends were not exercised, and reachable allocations may not be reported as leaks. The repeated foot xdg-toplevel-icon messages are client protocol warnings, not leak reports. The compiler's `util.h` null-format warning is a separate compile warning, not a sanitizer finding.
