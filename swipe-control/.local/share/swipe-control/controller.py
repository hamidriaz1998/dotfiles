import os, subprocess as sp, time, traceback, json
from pathlib import Path
import dbus, pulsectl
from inotify_simple import INotify, flags

def query(*args):
    return sp.check_output(args, text=True, timeout=3).strip()

pulse = None
def begin(axis):
    global pulse, sink, ratios, monitor, panel, maximum, session
    if axis == 3:
        if pulse is None or not pulse.connected:
            pulse = pulsectl.Pulse("swipe-control")
        sink = pulse.get_sink_by_name(query("omarchy-audio-output-sink"))
        peak = max(sink.volume.values)
        ratios = [v / peak if peak else 1 for v in sink.volume.values]
        return peak * 100
    monitor = query("omarchy-hyprland-monitor-focused")
    if not monitor:
        raise ValueError("No focused display")
    panel = monitor.startswith(("eDP-", "LVDS-", "DSI-"))
    if not panel:
        return float(query("omarchy-brightness-display", "--monitor", monitor).rstrip("%"))
    panel = Path("/sys/class/backlight") / query("omarchy-hw-display")
    maximum = int((panel / "max_brightness").read_text())
    session = dbus.Interface(dbus.SystemBus().get_object("org.freedesktop.login1",
        "/org/freedesktop/login1/session/auto"), "org.freedesktop.login1.Session")
    return int((panel / "brightness").read_text()) * 100 / maximum

def apply(axis, value):
    if axis == 3:
        sink.volume.values = [r * value / 100 for r in ratios]
        pulse.volume_set(sink, sink.volume)
        if sink.mute:
            pulse.mute(sink, False)
            sink.mute = False
    elif panel:
        session.SetBrightness("backlight", panel.name, dbus.UInt32(round(value * maximum / 100)))
    else:
        query("omarchy-brightness-display", "--monitor", monitor, f"{round(value)}%")

def show(axis, value):
    icon = ("volume-high" if value else "volume-muted") if axis == 3 else "brightness"
    payload = dict(icon=icon, value=str(value), progressText=f"{value}%", max="100",
                   message="", duration="", audioSink=sink.name if axis == 3 else "")
    return sp.Popen(["omarchy-shell", "-q", "osd", "show", json.dumps(payload)])

def run():
    path = Path(os.environ["XDG_RUNTIME_DIR"]) / "swipe-control"
    path.touch(mode=0o600)
    watch = INotify()
    watch.add_watch(path, flags.CLOSE_WRITE)
    key = pending = proc = None
    osd_time = 0
    while True:
        events = watch.read(timeout=15 if pending else None)
        if events:
            time.sleep(.008)
            fields = path.read_text().split()
            if len(fields) != 3:
                continue
            gesture, axis, pos = fields
            axis, pos = int(axis), float(pos)
            if gesture != key:
                value = begin(axis)
                key, previous, pending = gesture, 0, None
            target = min(100, max(0 if axis == 3 else 1, value + (pos - previous)))
            previous = pos
            if target != value:
                if axis == 3 or panel or round(target) != round(value):
                    apply(axis, target)
                value = target
            if axis == 3 or panel:
                pending = axis, round(value)
        if pending and time.monotonic() >= osd_time and (not proc or proc.poll() is not None):
            proc = show(*pending)
            pending = None
            osd_time = time.monotonic() + .04

if __name__ == "__main__":
    run()
