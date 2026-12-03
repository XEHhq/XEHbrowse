"""Password vault — Search's keychain equivalent on Linux.

Search offered to save sign-ins to the macOS keychain, encrypted by the
system and readable only by Search. On Linux the equivalent is the
Secret Service API (libsecret), which stores secrets per-user in the
session's secret service, locked by the login session.

This module defines the password vault interface and a Secret Service
(Gio.DBus) implementation. It is dependency-free beyond PyGObject (which
the port already requires) and degrades gracefully if libsecret is not
running, so the browser never crashes because passwords are unavailable.
"""

try:
    from xeHbrowse.gi_versions import require_version

    require_version("Gio", ["2.0"])
    require_version("GLib", ["2.0"])

    from gi.repository import Gio, GLib  # type: ignore[import-not-found]

    _GI_AVAILABLE = True
except Exception:  # pragma: no cover - GI not installed in test env
    Gio = None  # type: ignore[assignment]
    GLib = None  # type: ignore[assignment]
    _GI_AVAILABLE = False

SECRET_SERVICE_BUS_NAME = "org.freedesktop.secrets"
SECRET_SERVICE_OBJECT_PATH = "/org/freedesktop/secrets"
COLLECTION_OBJECT_PATH = "/org/freedesktop/secrets/collection/default"
COLLECTION_INTERFACE = "org.freedesktop.Secret.Collection"
SERVICE_INTERFACE = "org.freedesktop.Secret.Service"
ITEM_INTERFACE = "org.freedesktop.Secret.Item"


class Vault:
    """In-memory vault used when libsecret is unavailable."""

    def __init__(self):
        self._store = {}  # service -> {account: password}

    def save(self, service, account, password):
        self._store.setdefault(service, {})[account] = password

    def get(self, service, account):
        return self._store.get(service, {}).get(account)

    def delete(self, service, account):
        self._store.get(service, {}).pop(account, None)

    def available(self):
        return False


class SecretServiceVault(Vault):
    """libsecret/Secret Service-backed vault. Falls back to in-memory."""

    def __init__(self):
        super().__init__()
        self._available = False
        self._proxy = None
        if not _GI_AVAILABLE:
            return
        try:
            bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
            self._proxy = Gio.DBusProxy.new_sync(
                bus,
                Gio.DBusProxyFlags.NONE,
                None,
                SECRET_SERVICE_BUS_NAME,
                SECRET_SERVICE_OBJECT_PATH,
                SERVICE_INTERFACE,
                None,
            )
            self._available = True
        except Exception:
            self._proxy = None
            self._available = False

    def available(self):
        return self._available

    def save(self, service, account, password):
        if not self._available:
            return super().save(service, account, password)
        try:
            attributes = {"service": service, "account": account}
            label = f"XEHbrowse: {service} / {account}"
            self._proxy.call_sync(
                "Store",
                GLib.Variant("(a{ss}s)", (attributes, label)),
                Gio.DBusCallFlags.NONE,
                -1,
                None,
            )
        except Exception:
            return super().save(service, account, password)

    def get(self, service, account):
        if not self._available:
            return super().get(service, account)
        try:
            items = self._lookup_items(service, account)
            if items:
                return items[0]
        except Exception:
            pass
        return super().get(service, account)

    def delete(self, service, account):
        if not self._available:
            return super().delete(service, account)
        try:
            items = self._lookup_items(service, account)
            for item_path in items:
                self._proxy.call_sync(
                    "Delete",
                    GLib.Variant("(o)", (item_path,)),
                    Gio.DBusCallFlags.NONE,
                    -1,
                    None,
                )
        except Exception:
            pass
        super().delete(service, account)

    def _lookup_items(self, service, account):
        # Secret Service search: find items with matching attributes.
        try:
            search_attrs = {"service": service, "account": account}
            result = self._proxy.call_sync(
                "SearchItems",
                GLib.Variant("(a{ss})", (search_attrs,)),
                Gio.DBusCallFlags.NONE,
                -1,
                None,
            )
            paths = result.unpack()[0]
            passwords = []
            for path in paths:
                item = Gio.DBusProxy.new_sync(
                    Gio.bus_get_sync(Gio.BusType.SESSION, None),
                    Gio.DBusProxyFlags.NONE,
                    None,
                    SECRET_SERVICE_BUS_NAME,
                    path,
                    ITEM_INTERFACE,
                    None,
                )
                secrets = item.call_sync(
                    "GetSecret",
                    GLib.Variant("(o)", (COLLECTION_OBJECT_PATH,)),
                    Gio.DBusCallFlags.NONE,
                    -1,
                    None,
                )
                secret = secrets.unpack()[0]
                passwords.append(secret.get_string())
            return passwords
        except Exception:
            return []


def open_vault():
    """Open the best available vault (Secret Service, then in-memory)."""
    try:
        return SecretServiceVault()
    except Exception:
        return Vault()
