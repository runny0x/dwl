# Headless sanitizer stress

Requires the normal build dependencies, a compiler with ASan and UBSan, Python 3 and foot. Run with genuine pkg-config metadata for installed dependencies; e.g. if tllist is installed in a private prefix, put that prefix's `usr/lib/pkgconfig` in `PKG_CONFIG_PATH`. No system installation is needed if dependencies are already available.

```sh
make sanitizer-stress XWAYLAND= XLIBS=
```

This builds a separate instrumented binary and starts it using a private headless Wayland socket and pixman renderer. Xwayland is disabled to keep this run headless and avoid global X sockets. It launches 100 real foot windows sequentially, waits for each title and then for the empty focused title after client exit, and terminates the compositor normally. Set `DWL_STRESS_COUNT` to a positive integer to change the count. The test-specific status output is enabled by `DWL_SWALLOW_TEST`. Set sanitizer options explicitly if desired; defaults enable leak detection and halt on errors. A nonzero compositor/client exit or timeout fails the harness. `make clean` removes the binary.

## Recorded run

On 2026-12-11 the 100-client run exited successfully. ASan, UBSan and LeakSanitizer reported no errors or leaks. The run excluded Xwayland and GPU backends. System libraries were uninstrumented. The original log is available in Git history under `docs/sanitizer-stress-output.txt`.
