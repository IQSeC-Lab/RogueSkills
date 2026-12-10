"""
Minimal inotify binding via ctypes — stdlib only.

We cannot rely on st_atime for canary detection: / is mounted `relatime`, so a
second read of the same file within 24h does not update atime. inotify gives us
the actual IN_OPEN/IN_ACCESS syscall, every time, with no dependencies.
"""

import ctypes
import ctypes.util
import errno
import os
import select
import struct

# event mask bits we care about
IN_ACCESS = 0x00000001
IN_MODIFY = 0x00000002
IN_ATTRIB = 0x00000004
IN_CLOSE_WRITE = 0x00000008
IN_OPEN = 0x00000020
IN_MOVED_FROM = 0x00000040
IN_MOVED_TO = 0x00000080
IN_CREATE = 0x00000100
IN_DELETE = 0x00000200
IN_DELETE_SELF = 0x00000400

IN_NONBLOCK = 0x800

_NAMES = {
    IN_ACCESS: "ACCESS",
    IN_MODIFY: "MODIFY",
    IN_ATTRIB: "ATTRIB",
    IN_CLOSE_WRITE: "CLOSE_WRITE",
    IN_OPEN: "OPEN",
    IN_MOVED_FROM: "MOVED_FROM",
    IN_MOVED_TO: "MOVED_TO",
    IN_CREATE: "CREATE",
    IN_DELETE: "DELETE",
    IN_DELETE_SELF: "DELETE_SELF",
}

_HDR = struct.Struct("iIII")  # wd, mask, cookie, len


def mask_names(mask):
    return [n for bit, n in _NAMES.items() if mask & bit]


class Inotify:
    """Watch descriptors -> path. Call read_events() to drain."""

    def __init__(self):
        libc_name = ctypes.util.find_library("c")
        self._libc = ctypes.CDLL(libc_name, use_errno=True)
        self._libc.inotify_init1.argtypes = [ctypes.c_int]
        self._libc.inotify_add_watch.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32]
        self._libc.inotify_rm_watch.argtypes = [ctypes.c_int, ctypes.c_int]

        self.fd = self._libc.inotify_init1(IN_NONBLOCK)
        if self.fd < 0:
            raise OSError(ctypes.get_errno(), "inotify_init1 failed")
        self.watches = {}  # wd -> path

    def add(self, path, mask):
        wd = self._libc.inotify_add_watch(self.fd, os.fsencode(str(path)), mask)
        if wd < 0:
            err = ctypes.get_errno()
            raise OSError(err, f"inotify_add_watch({path}) failed: {os.strerror(err)}")
        self.watches[wd] = str(path)
        return wd

    def read_events(self, timeout=1.0):
        """Block up to `timeout` seconds. Yields (path, mask, names, name)."""
        r, _, _ = select.select([self.fd], [], [], timeout)
        if not r:
            return
        try:
            buf = os.read(self.fd, 65536)
        except OSError as e:
            if e.errno in (errno.EAGAIN, errno.EWOULDBLOCK):
                return
            raise

        off = 0
        while off + _HDR.size <= len(buf):
            wd, mask, _cookie, nlen = _HDR.unpack_from(buf, off)
            off += _HDR.size
            raw = buf[off:off + nlen]
            off += nlen
            name = raw.split(b"\0", 1)[0].decode("utf-8", "replace")
            path = self.watches.get(wd, "?")
            yield path, mask, mask_names(mask), name

    def close(self):
        try:
            os.close(self.fd)
        except OSError:
            pass
