#!/usr/bin/python3 -I
"""Screenshot of the whole desktop on GNOME Wayland, through Mutter's ScreenCast D-Bus API.

No prompt and no install: the API is on the user session bus, and one frame is read with
GStreamer. At monitor scale 1, a pixel in the PNG is the global point `wl-input.py` takes
(measured from the top-left of the monitor layout). The mouse pointer is not drawn.

Run it with the system Python, which has `gi`; another `python3` on PATH may not:

  /usr/bin/python3 -I wl-screenshot.py FILE.png
"""
import signal
import sys
from pathlib import Path

import gi

gi.require_version("Gst", "1.0")
from gi.repository import Gio, GLib, Gst

SC = "org.gnome.Mutter.ScreenCast"
DC = "org.gnome.Mutter.DisplayConfig"
# Hard limit for the whole run. SIGALRM kills the process even inside a blocked C call, and
# Mutter closes the session of a client that leaves the bus.
signal.alarm(15)
bus = Gio.bus_get_sync(Gio.BusType.SESSION)


def call(dest, path, iface, method, args=None):
    return bus.call_sync(dest, path, iface, method, args, None, Gio.DBusCallFlags.NONE, 5000, None).unpack()


def desktop_area():
    """Return (x, y, width, height) of the box around every logical monitor, from the live layout."""
    state = call(DC, "/org/gnome/Mutter/DisplayConfig", DC, "GetCurrentState")
    sizes = {}
    for (connector, *_), mode_list, _props in state[1]:
        sizes[connector] = next((m[1:3] for m in mode_list if m[6].get("is-current")), None)

    boxes = []
    for x, y, scale, transform, _primary, members, _props in state[2]:
        width, height = sizes[members[0][0]]
        if transform % 2:  # rotated by 90 or 270 degrees
            width, height = height, width
        boxes.append((x, y, x + round(width / scale), y + round(height / scale)))

    lefts, tops, rights, bottoms = zip(*boxes)
    return min(lefts), min(tops), max(rights) - min(lefts), max(bottoms) - min(tops)


def encode_png(node_id):
    """Return one frame of a PipeWire video node as PNG bytes."""
    # `path` is deprecated but takes the node id Mutter announces. dont-fallback makes a vanished
    # node an error, so PipeWire never links a default video source (a camera) instead.
    pipeline = Gst.parse_launch(
        f'pipewiresrc path={node_id} stream-properties="p,node.dont-fallback=true"'
        " ! video/x-raw ! videoconvert ! video/x-raw,format=RGB ! pngenc ! appsink name=sink"
    )
    try:
        pipeline.set_state(Gst.State.PLAYING)
        sample = pipeline.get_by_name("sink").emit("try-pull-sample", 5 * Gst.SECOND)
        if sample is None:
            error = pipeline.get_bus().pop_filtered(Gst.MessageType.ERROR)
            raise RuntimeError(error.parse_error()[0].message if error else "no frame arrived")
        buffer = sample.get_buffer()
        return buffer.extract_dup(0, buffer.get_size())
    finally:
        pipeline.set_state(Gst.State.NULL)


def capture(area):
    """Return PNG bytes of a desktop area, from a ScreenCast session that is stopped on exit."""
    session = call(SC, "/org/gnome/Mutter/ScreenCast", SC, "CreateSession", GLib.Variant("(a{sv})", ({},)))[0]
    try:
        stream = call(SC, session, SC + ".Session", "RecordArea", GLib.Variant("(iiiia{sv})", (*area, {})))[0]
        loop = GLib.MainLoop()
        node_ids = []

        def on_stream_added(*signal_args):
            node_ids.append(signal_args[5].unpack()[0])
            loop.quit()

        # Subscribe before Start, which is what makes Mutter announce the PipeWire node.
        bus.signal_subscribe(SC, SC + ".Stream", "PipeWireStreamAdded", stream, None,
                             Gio.DBusSignalFlags.NONE, on_stream_added)
        call(SC, session, SC + ".Session", "Start")
        loop.run()
        return encode_png(node_ids[0])
    finally:
        call(SC, session, SC + ".Session", "Stop")


def main(argv):
    if argv in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(argv) != 1:
        sys.exit(__doc__)

    Gst.init(None)
    try:
        Path(argv[0]).write_bytes(capture(desktop_area()))
    except (GLib.Error, RuntimeError, OSError) as error:
        sys.exit(f"wl-screenshot.py: {error}")


if __name__ == "__main__":
    main(sys.argv[1:])
