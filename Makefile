PREFIX ?= /usr/local
BINDIR = $(PREFIX)/bin
APPDIR = $(PREFIX)/share/applications
APP_ID = io.github.PrateekSavanur.FingerprintSettings

install:
	install -Dm755 fingerprint-settings $(DESTDIR)$(BINDIR)/fingerprint-settings
	install -d $(DESTDIR)$(APPDIR)
	sed 's|@BINDIR@|$(BINDIR)|' data/$(APP_ID).desktop.in > $(DESTDIR)$(APPDIR)/$(APP_ID).desktop
	chmod 644 $(DESTDIR)$(APPDIR)/$(APP_ID).desktop

uninstall:
	rm -f $(DESTDIR)$(BINDIR)/fingerprint-settings $(DESTDIR)$(APPDIR)/$(APP_ID).desktop

# Uses a private bus and a fake reader; needs a graphical session.
test:
	GTK_A11Y=none GDK_DEBUG=no-portals FINGERPRINT_SETTINGS_TEST=1 \
		dbus-run-session --config-file=tests/bus.conf -- /usr/bin/python3 tests/test_ui.py

.PHONY: install uninstall test
