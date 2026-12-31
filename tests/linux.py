"""Runs the real EDMC on Linux with the whole Megapack in it.

python tests/linux.py <EDMC source folder> <EDMC-Megapack.zip> <folder for logs and pictures>

It has to run without internet (see the workflow), so the made-up flight can't be uploaded anywhere.
"""
import json
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
import time
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
START = [
    {"event": "Fileheader", "part": 1, "language": "English/UK", "Odyssey": True, "gameversion": "4.3.0.0", "build": "r1/r0 "},
    {"event": "Commander", "FID": "F0", "Name": "Nova Reyes"},
    {"event": "Rank", "Combat": 8, "Trade": 5, "Explore": 6, "Soldier": 0, "Exobiologist": 0, "Empire": 0, "Federation": 0, "CQC": 0},
    {"event": "Progress", "Combat": 0, "Trade": 10, "Explore": 20, "Soldier": 0, "Exobiologist": 0, "Empire": 0, "Federation": 0, "CQC": 0},
    {"event": "LoadGame", "FID": "F0", "Commander": "Nova Reyes", "Horizons": True, "Odyssey": True, "Ship": "Mandalay",
     "Ship_Localised": "Mandalay", "ShipID": 4, "ShipName": "Quiet Riot", "ShipIdent": "NR-01", "FuelLevel": 16.0,
     "FuelCapacity": 16.0, "GameMode": "Open", "Credits": 1000, "Loan": 0, "language": "English/UK",
     "gameversion": "4.3.0.0", "build": "r1/r0 "},
    {"event": "Loadout", "Ship": "mandalay", "ShipID": 4, "ShipName": "Quiet Riot", "ShipIdent": "NR-01", "HullValue": 1,
     "ModulesValue": 1, "HullHealth": 1.0, "UnladenMass": 300.0, "CargoCapacity": 0, "MaxJumpRange": 72.4,
     "FuelCapacity": {"Main": 16.0, "Reserve": 0.63}, "Rebuy": 1, "Modules": [
         {"Slot": "FrameShiftDrive", "Item": "int_hyperdrive_overcharge_size5_class5", "On": True, "Priority": 0, "Health": 1.0},
         {"Slot": "FuelTank", "Item": "int_fueltank_size4_class3", "On": True, "Priority": 1, "Health": 1.0},
         {"Slot": "Slot01_Size6", "Item": "int_fuelscoop_size6_class5", "On": True, "Priority": 0, "Health": 1.0}]},
    {"event": "Location", "Docked": True, "StationName": "Jameson Memorial", "StationType": "Orbis", "MarketID": 128666762,
     "StarSystem": "Shinrarta Dezhra", "SystemAddress": 3932277478106, "StarPos": [55.71875, 17.59375, 27.15625],
     "Body": "Jameson Memorial", "BodyID": 69, "BodyType": "Station", "Population": 85206935},
]
STATUS = {"event": "Status", "Flags": 16777240, "Flags2": 0, "Pips": [4, 4, 4], "FireGroup": 0, "GuiFocus": 0,
          "Fuel": {"FuelMain": 2.0, "FuelReservoir": 0.5}, "Cargo": 0.0, "LegalState": "Clean"}

# expected here, because the test runs without internet
OFFLINE = re.compile(r"ConnectionError|NameResolution|name resolution|Network is unreachable")


def online():
    try:
        socket.create_connection(("1.1.1.1", 443), 3).close()
        return True
    except OSError:
        return False


def trouble(log, plugins):
    """Errors in EDMC's output that come from one of the plugins."""
    names = "|".join(re.escape(p) for p in plugins)
    blocks = re.split(r"\n(?=\S)", log)
    found = [b for b in re.findall(r"Traceback \(most recent call last\):\n(?:[ \t].*\n|\n)*\S.*", log)
             if re.search(rf"/plugins/(?:{names})/", b) and not OFFLINE.search(b.splitlines()[-1])]
    found += [b for b in blocks if re.search(rf" - (?:ERROR|CRITICAL) - .*(?:{names})", b)]
    return found


def run(edmc, pack, out, theme):
    out.mkdir(parents=True)
    home = out / "home"
    data, journal = home / ".local/share/EDMarketConnector", home / "journal"
    (journal / "CommanderHistory").mkdir(parents=True)  # the game's own folder, which Beep Beep reads
    shutil.copytree(edmc / "first-start" / "EDMarketConnector", data)  # ship lists EDMC downloads on its first start
    shutil.rmtree(data / "plugins", ignore_errors=True)
    with zipfile.ZipFile(pack) as archive:
        archive.extractall(data / "plugins")
    plugins = sorted(p.name for p in (data / "plugins").iterdir())
    shutil.copytree(HERE / "checker", data / "plugins" / "checker")
    (data / "config.toml").write_text(
        'generated = "test"\nsource = "test"\n[settings]\n'
        f'journaldir = "{journal}"\ntheme = {theme}\nui_scale = 100\nui_transparency = 100\n'
        'geometry = "+40+20"\noutput = 1024\nloglevel = "INFO"\ndark_text = "#ff8000"\ndark_highlight = "white"\n')
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    path = journal / "Journal.2026-01-01T120000.01.log"
    path.write_text("".join(json.dumps({"timestamp": stamp, **e}, separators=(",", ":")) + "\n" for e in START))
    (journal / "Status.json").write_text(json.dumps({"timestamp": stamp, **STATUS}))
    # EDMC asks whether the game is running by looking for a process with this name
    game = home / "EliteDangerous"
    shutil.copy(shutil.which("sleep"), game)
    playing = subprocess.Popen([game, "600"])
    env = dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(home / ".local/share"), XDG_CONFIG_HOME=str(home / ".config"),
               BROWSER="true", MEGAPACK_OUT=str(out), MEGAPACK_JOURNAL=str(path), PYTHONUNBUFFERED="1")
    stuck = False
    with open(out / "edmc.log", "w+", encoding="utf-8", errors="replace") as log:
        program = subprocess.Popen([sys.executable, "EDMarketConnector.py"], cwd=edmc, env=env, stdout=log, stderr=log)
        try:
            program.wait(180)
        except subprocess.TimeoutExpired:
            stuck = True
            subprocess.run(["import", "-window", "root", str(out / "stuck.png")], check=False)
            program.kill()
            program.wait()
        playing.kill()
        playing.wait()
        log.seek(0)
        text = log.read()
    result = out / "result.json"
    bad = json.loads(result.read_text()) if result.exists() else ["the test did not get to the end"]
    if stuck:
        bad.append("EDMC did not close by itself")
    elif program.returncode:
        bad.append(f"EDMC ended with code {program.returncode}")
    bad += trouble(text, plugins)
    print(f"\n===== EDMC theme {theme}")
    print("\n".join(line for line in text.splitlines() if line.startswith(("ok  ", "FAIL", "loaded:"))))
    print("PROBLEMS:\n" + "\n\n".join(bad) if bad else "ALL OK")
    if not result.exists():
        print("last lines of EDMC's output:\n" + "\n".join(text.splitlines()[-60:]))
    shutil.rmtree(home, ignore_errors=True)
    return bad


def main():
    edmc, pack, out = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
    if online():
        sys.exit("Run this without internet, or EDMC would upload the made-up flight.")
    shutil.rmtree(out, ignore_errors=True)
    bad = [problem for theme in (0, 1) for problem in run(edmc, pack, out / f"theme{theme}", theme)]
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
