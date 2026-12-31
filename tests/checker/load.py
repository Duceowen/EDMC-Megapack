"""A plugin that tests the others from inside EDMC: plays a short flight, opens every window, then quits.

Only used by tests/linux.py, never part of the Megapack.
"""
import json
import os
import subprocess
import sys
import time
import tkinter as tk
import traceback

import plug
import prefs

OUT = os.environ["MEGAPACK_OUT"]
JOURNAL = os.environ["MEGAPACK_JOURNAL"]
NAMES = ("Docking Bay UI", "Beep Beep", "Side-Kick", "Salty", "Kill Spots")
problems = []
root = None


def plugin_start3(_plugin_dir):
    return "Checker"


def plugin_app(parent):
    global root
    root = parent.winfo_toplevel()
    root.after(6000, run)
    return tk.Label(parent, text="")


def check(good, what):
    print(("ok    " if good else "FAIL  ") + what, flush=True)
    if not good:
        problems.append(what)


def wait(seconds):
    done = tk.BooleanVar(root)
    root.after(int(seconds * 1000), done.set, True)
    root.wait_variable(done)


def picture(name):
    subprocess.run(["import", "-window", "root", os.path.join(OUT, name + ".png")], timeout=20, check=False)


def windows(widget):
    for child in widget.winfo_children():
        if isinstance(child, tk.Toplevel) and child.winfo_viewable():
            yield child
        yield from windows(child)


def write(*events):
    """Add events to the made-up journal, the way the game does."""
    with open(JOURNAL, "a", encoding="utf-8") as handle:
        for event in events:
            stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            handle.write(json.dumps({"timestamp": stamp, **event}, separators=(",", ":")) + "\n")
    wait(3)


def opens(name, action):
    """The action must put a new window on the screen."""
    before = set(map(str, windows(root)))
    action()
    wait(2)
    new = [w for w in windows(root) if str(w) not in before]
    check(bool(new), f"{name} opens")
    picture(name.replace(" ", "_"))
    return new


def step(function, *args):
    try:
        return function(*args)
    except Exception:
        traceback.print_exc()
        problems.append(f"{function.__name__}: {traceback.format_exc().splitlines()[-1]}")


def flight(on):
    side = on["Side-Kick"]._plugin
    from sidekick.route import Route
    stops = ("Shinrarta Dezhra", "LHS 3447", "Deciat")
    side._start_route(Route.from_records([
        {"System Name": name, "Distance To Arrival": 40.0, "Distance Remaining": 80 - 40 * i,
         "Neutron Star": "No", "Jumps": 1, "Refuel": "No"} for i, name in enumerate(stops)]))
    write({"event": "Undocked", "StationName": "Jameson Memorial", "StationType": "Orbis", "MarketID": 128666762},
          {"event": "ReceiveText", "From": "Tess Arden", "Message": "you around?", "Channel": "player"},
          {"event": "ReceiveText", "From": "Halloran", "Message": "o7", "Channel": "local"},
          {"event": "StartJump", "JumpType": "Hyperspace", "StarSystem": "LHS 3447", "SystemAddress": 5306465653474,
           "StarClass": "M"})
    write({"event": "FSDJump", "StarSystem": "LHS 3447", "SystemAddress": 5306465653474,
           "StarPos": [-43.1875, -5.28125, 56.15625], "SystemAllegiance": "Federation", "SystemEconomy": "$economy_Refinery;",
           "SystemGovernment": "$government_Corporate;", "SystemSecurity": "$SYSTEM_SECURITY_high;", "Population": 9000000,
           "Body": "LHS 3447 A", "BodyID": 1, "BodyType": "Star", "JumpDist": 40.0, "FuelUsed": 2.0, "FuelLevel": 14.0})
    texts = [m.get("text") or m.get("message") for m in on["Salty"]._messages]
    check(any("you around?" in str(t) for t in texts), f"Salty shows the chat ({len(texts)} messages)")
    check(side.route.current.system == "Deciat", f"Side-Kick moves to the next stop ({side.route.current.system})")
    side.copy_waypoint()
    wait(1)
    check(root.clipboard_get() == "Deciat", f"Side-Kick copies it ({root.clipboard_get()})")


def layout(on, frames):
    bay = on["Docking Bay UI"]
    bay.ENGINE.set_side_by_side(True)
    bay.ENGINE.set_panel(True)
    wait(3)
    picture("side_by_side")
    for name, frame in frames.items():
        if name != "Docking Bay UI":
            check(frame.winfo_viewable() and frame.winfo_height() > 20, f"{name} is on screen, side by side")
    opens("Docking Bay edit layout", lambda: bay._open_edit(frames["Docking Bay UI"]))
    bay.EDITOR.close()
    bay.ENGINE.set_side_by_side(False)
    wait(2)
    for name, frame in frames.items():
        if name != "Docking Bay UI":
            check(frame.winfo_viewable() and frame.winfo_height() > 20, f"{name} is on screen, one column")
    picture("one_column")


def other_windows(on):
    from gui import gui_inst
    opens("Beep Beep commanders", lambda: gui_inst.open(gui_inst.parent))
    opens("Beep Beep options", gui_inst.open_options_popup)
    opens("Salty pop-out", on["Salty"]._open_popout)
    opens("Salty settings", on["Salty"]._open_settings)
    opens("Side-Kick route", on["Side-Kick"]._plugin.show_route_window)
    opens("Side-Kick options", on["Side-Kick"]._plugin.open_options)


def settings():
    """EDMC's own settings window, with a tab from every plugin, closed with OK."""
    found = opens("EDMC settings", lambda: prefs.PreferencesDialog(root, None))
    dialog = next(w for w in found if isinstance(w, prefs.PreferencesDialog))
    tabs = []

    def look(widget):
        if widget.winfo_class() == "TNotebook":
            tabs.extend(widget.tab(t, "text") for t in widget.tabs())
        for child in widget.winfo_children():
            look(child)
    look(dialog)
    for name in NAMES:
        check(name in tabs, f"{name} has a settings tab")
    dialog.apply()
    wait(2)


def run():
    on = {p.name: p.module for p in plug.PLUGINS if p.module}
    print("loaded:", sorted(on), flush=True)
    for name in NAMES:
        check(name in on, f"{name} loads")
    check(not plug.PLUGINS_broken, f"no broken plugins {[p.name for p in plug.PLUGINS_broken]}")
    if not problems:
        picture("start")
        frames = find_frames()
        step(flight, on)
        step(layout, on, frames)
        step(other_windows, on)
        step(settings)
        picture("end")
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8") as handle:
        json.dump(problems, handle)
    sys.stdout.flush()
    root.event_generate("<<Quit>>")


def find_frames():
    """EDMC puts each plugin in a frame called plugin_<its place in the list>."""
    everything = {}

    def look(widget):
        everything[widget.winfo_name()] = widget
        for child in widget.winfo_children():
            look(child)
    look(root)
    return {p.name: everything[f"plugin_{i}"] for i, p in enumerate(plug.PLUGINS, 1) if p.name in NAMES}
