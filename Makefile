.POSIX:
.SUFFIXES:

include config.mk

# flags for compiling
DWLCPPFLAGS = -I. -DWLR_USE_UNSTABLE -D_POSIX_C_SOURCE=200809L \
	-DVERSION=\"$(VERSION)\" $(XWAYLAND) $(CPPFLAGS)
DWLDEVCFLAGS = -g -Wpedantic -Wall -Wextra -Wdeclaration-after-statement \
	-Wno-unused-parameter -Wshadow -Wunused-macros -Werror=strict-prototypes \
	-Werror=implicit -Werror=return-type -Werror=incompatible-pointer-types \
	-Wfloat-conversion

# CFLAGS / LDFLAGS
PKGS      = wayland-server xkbcommon libinput pixman-1 fcft $(XLIBS)
DWLCFLAGS = `$(PKG_CONFIG) --cflags $(PKGS)` $(WLR_INCS) $(DWLCPPFLAGS) $(DWLDEVCFLAGS) $(CFLAGS)
LDLIBS    = `$(PKG_CONFIG) --libs $(PKGS)` $(WLR_LIBS) -lm $(LIBS)

all: dwl

check-deps:
	$(PKG_CONFIG) --print-errors --exists $(PKGS) wlroots-0.20 wayland-scanner wayland-protocols

# Keep the selected profile across rebuilds and make clean.
.dwl-profile.h:
	printf '%s\n' '/* Desktop */' > $@

dwl: .dwl-profile.h dwl.c client.h config.h config/machine.h config/machine-desktop.h config/machine-laptop.h tag-shift.h ime.h util.h wm-layout.h drwl.h bar_logic.h swallow.h config.mk cursor-shape-v1-protocol.h \
	ext-image-copy-capture-v1-protocol.h \
	pointer-constraints-unstable-v1-protocol.h wlr-layer-shell-unstable-v1-protocol.h \
	wlr-output-power-management-unstable-v1-protocol.h xdg-shell-protocol.h
	$(CC) dwl.c $(DWLCFLAGS) $(LDFLAGS) $(LDLIBS) -o $@

# wayland-scanner is a tool which generates C headers and rigging for Wayland
# protocols, which are specified in XML. wlroots requires you to rig these up
# to your build system yourself and provide them in the include path.
WAYLAND_SCANNER   = `$(PKG_CONFIG) --variable=wayland_scanner wayland-scanner`
WAYLAND_PROTOCOLS = `$(PKG_CONFIG) --variable=pkgdatadir wayland-protocols`

cursor-shape-v1-protocol.h:
	$(WAYLAND_SCANNER) enum-header \
		$(WAYLAND_PROTOCOLS)/staging/cursor-shape/cursor-shape-v1.xml $@
ext-image-copy-capture-v1-protocol.h:
	$(WAYLAND_SCANNER) enum-header \
		$(WAYLAND_PROTOCOLS)/staging/ext-image-copy-capture/ext-image-copy-capture-v1.xml $@
pointer-constraints-unstable-v1-protocol.h:
	$(WAYLAND_SCANNER) enum-header \
		$(WAYLAND_PROTOCOLS)/unstable/pointer-constraints/pointer-constraints-unstable-v1.xml $@
wlr-layer-shell-unstable-v1-protocol.h:
	$(WAYLAND_SCANNER) enum-header \
		protocols/wlr-layer-shell-unstable-v1.xml $@
wlr-output-power-management-unstable-v1-protocol.h:
	$(WAYLAND_SCANNER) server-header \
		protocols/wlr-output-power-management-unstable-v1.xml $@
xdg-shell-protocol.h:
	$(WAYLAND_SCANNER) server-header \
		$(WAYLAND_PROTOCOLS)/stable/xdg-shell/xdg-shell.xml $@

clean:
	rm -f dwl *.o *-protocol.h tests/renderer-lost-test tests/tile_test tests/tag-shift_test tests/bar_logic_test tests/drwl-test tests/ancestry-test tests/swallow-test tests/stack-test tests/monitor-test tests/dwl-headless tests/dwl-sanitizer tests/scratch-instrument tests/pinentry-instrument

test: dwl renderer-lost-test
	$(CC) -std=c99 -Wall -Wextra -Werror tests/tile.c -o tests/tile_test
	./tests/tile_test
	$(CC) -std=c99 -Wall -Wextra -Werror tests/tag-shift.c -o tests/tag-shift_test
	./tests/tag-shift_test
	$(CC) -std=c99 -Wall -Wextra -Werror -I. tests/bar_logic.c -o tests/bar_logic_test
	./tests/bar_logic_test
	$(CC) -std=c99 -Wall -Wextra -Wno-unused-parameter -Wno-unused-function tests/drwl.c `$(PKG_CONFIG) --cflags --libs fcft pixman-1` -o tests/drwl-test
	./tests/drwl-test
	rm -f tests/drwl-test
	rm -f tests/tile_test tests/tag-shift_test tests/bar_logic_test
	python3 -m unittest discover -s tests -p 'test_*.py'
	$(CC) -std=c99 -Wall -Wextra -Werror tests/ancestry.c -o tests/ancestry-test
	./tests/ancestry-test
	$(CC) tests/swallow.c $(DWLCFLAGS) $(LDFLAGS) $(LDLIBS) -o tests/swallow-test
	./tests/swallow-test
	$(CC) tests/stack.c $(DWLCFLAGS) $(LDFLAGS) $(LDLIBS) -o tests/stack-test
	./tests/stack-test
	$(CC) tests/monitor.c $(DWLCFLAGS) -O0 -Wno-pedantic -finstrument-functions $(LDFLAGS) $(LDLIBS) -o tests/monitor-test
	./tests/monitor-test
	rm -f tests/ancestry-test tests/swallow-test tests/stack-test tests/monitor-test

tests/dwl-headless: dwl
	$(CC) dwl.c $(DWLCFLAGS) -DDWL_SWALLOW_TEST $(LDFLAGS) $(LDLIBS) -o $@

# Compile and link a separate instrumented executable; never reuse normal objects.
sanitizer-build: dwl
	$(CC) dwl.c $(DWLCFLAGS) -O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined -DDWL_SWALLOW_TEST $(LDFLAGS) -fsanitize=address,undefined $(LDLIBS) -o tests/dwl-sanitizer

sanitizer-stress: sanitizer-build
	python3 tests/stress.py

# Real-client scratchpad regression; requires foot and the headless backend.
tests/scratch-instrument: tests/scratch-instrument.c dwl
	$(CC) tests/scratch-instrument.c $(DWLCFLAGS) -O0 -Wno-pedantic -finstrument-functions $(LDFLAGS) $(LDLIBS) -o $@

scratch-geometry-test: tests/scratch-instrument
	python3 tests/scratch-geometry.py
	DWL_TEST_SIZE=800x500 python3 tests/scratch-geometry.py
	DWL_TEST_SIZE=4000x3000 python3 tests/scratch-geometry.py
	DWL_TEST_SCALE=2 DWL_TEST_SIZE=4000x3000 python3 tests/scratch-geometry.py

# Real GTK pinentry on native Wayland and Xwayland, as a foot child.
tests/pinentry-instrument: tests/pinentry-instrument.c dwl
	$(CC) tests/pinentry-instrument.c $(DWLCFLAGS) -O0 -Wno-pedantic -finstrument-functions $(LDFLAGS) $(LDLIBS) -o $@

pinentry-headless-test: tests/pinentry-instrument
	python3 tests/pinentry-headless.py

# Exercises actual Wayland signals and a pixman renderer, no backend/session.
renderer-lost-test: dwl
	$(CC) tests/renderer-lost.c $(DWLCFLAGS) $(LDFLAGS) $(LDLIBS) -o tests/renderer-lost-test
	./tests/renderer-lost-test
	rm -f tests/renderer-lost-test

.PHONY: renderer-lost-test sanitizer-build sanitizer-stress scratch-geometry-test pinentry-headless-test

dist: clean
	mkdir -p dwl-$(VERSION)/tests
	cp tests/renderer-lost.c tests/tile.c tests/tag-shift.c tests/bar_logic.c tests/drwl.c tests/ancestry.c tests/swallow.c tests/stack.c tests/monitor.c tests/headless.py tests/stress.py tests/scratch-geometry.py tests/scratch-instrument.c tests/pinentry-headless.py tests/pinentry-instrument.c tests/test_*.py dwl-$(VERSION)/tests/
	cp -R config session docs dwl-$(VERSION)/
	cp -R LICENSE* Makefile CHANGELOG.md README.md client.h config.h \
		config.mk protocols dwl.1 dwl.c startdwl install.sh ime.h util.h wm-layout.h tag-shift.h drwl.h bar_logic.h swallow.h SWALLOW.md dwl.desktop \
		dwl-$(VERSION)
	tar -caf dwl-$(VERSION).tar.gz dwl-$(VERSION)
	rm -rf dwl-$(VERSION)

# Install only shipped commands, never local files or editor backups.
HELPERS = bemoji dwl-screenshot my-menu-run notesmenu otpmenu passmenu powermenu

install: dwl
	mkdir -p "$(DESTDIR)$(PREFIX)/bin" "$(DESTDIR)$(MANDIR)/man1" \
		"$(DESTDIR)$(DATADIR)/wayland-sessions" "$(DESTDIR)$(PREFIX)/share/dwl" \
		"$(DESTDIR)$(PREFIX)/share/dwl/xdg/foot" "$(DESTDIR)$(PREFIX)/share/fish/vendor_conf.d"
	install -m 755 dwl startdwl "$(DESTDIR)$(PREFIX)/bin/"
	install -m 755 session/bin/dwl-session-start "$(DESTDIR)$(PREFIX)/share/dwl/autostart"
	install -m 644 session/wall.png "$(DESTDIR)$(PREFIX)/share/dwl/"
	install -m 644 config/foot.ini "$(DESTDIR)$(PREFIX)/share/dwl/xdg/foot/foot.ini"
	install -m 644 session/templates/foot-osc133.fish "$(DESTDIR)$(PREFIX)/share/fish/vendor_conf.d/dwl-foot.fish"
	@set -e; for f in $(HELPERS); do install -m 755 "session/bin/$$f" "$(DESTDIR)$(PREFIX)/bin/"; done
	install -m 644 dwl.1 "$(DESTDIR)$(MANDIR)/man1/dwl.1"
	install -m 644 dwl.desktop "$(DESTDIR)$(DATADIR)/wayland-sessions/dwl.desktop"
uninstall:
	@set -e; for f in $(HELPERS); do rm -f "$(DESTDIR)$(PREFIX)/bin/$$f"; done
	rm -f "$(DESTDIR)$(PREFIX)/bin/dwl" "$(DESTDIR)$(PREFIX)/bin/startdwl" \
		"$(DESTDIR)$(PREFIX)/share/dwl/autostart" "$(DESTDIR)$(PREFIX)/share/dwl/xdg/foot/foot.ini" \
		"$(DESTDIR)$(PREFIX)/share/fish/vendor_conf.d/dwl-foot.fish" "$(DESTDIR)$(PREFIX)/share/dwl/wall.png" \
		"$(DESTDIR)$(MANDIR)/man1/dwl.1" "$(DESTDIR)$(DATADIR)/wayland-sessions/dwl.desktop"

.PHONY: all check-deps clean test dist install uninstall
