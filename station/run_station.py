"""
Station CLI.

  python scan_instruments.py
  python run_station.py psu-ident --port COM9
  python run_station.py psu-off --port COM9
  python run_station.py psu-set --port COM9 --v 12 --i 0.3 --on

Output stays OFF unless --on is passed. Current limit is required before --on.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from instruments.korad_psu import KoradPsu  # noqa: E402


def _log(event: dict) -> None:
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    event["ts"] = datetime.now(timezone.utc).isoformat()
    path = results / "station_log.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")


def cmd_psu_ident(args: argparse.Namespace) -> None:
    with KoradPsu(args.port) as psu:
        ident = psu.identify()
        print(ident or "(no *IDN? response — some KD3005D units skip this)")
        _log({"cmd": "psu-ident", "port": args.port, "ident": ident})


def cmd_psu_off(args: argparse.Namespace) -> None:
    with KoradPsu(args.port) as psu:
        psu.output(False)
        print("PSU output OFF")
        _log({"cmd": "psu-off", "port": args.port})


def cmd_psu_set(args: argparse.Namespace) -> None:
    if args.i is None:
        raise SystemExit("Refuse to enable or set without --i current limit")
    if args.v > 24.0:
        print("WARNING: VIN > 24 V. Confirm buck module rating before --on.")
    with KoradPsu(args.port) as psu:
        psu.output(False)
        psu.set_current(args.i)
        psu.set_voltage(args.v)
        if args.on:
            psu.output(True)
            print(f"PSU ON  {args.v} V  Ilim {args.i} A")
        else:
            print(f"PSU programmed {args.v} V  Ilim {args.i} A  (output still OFF)")
        v = psu.vout()
        i = psu.iout()
        print(f"VOUT={v}  IOUT={i}")
        _log(
            {
                "cmd": "psu-set",
                "port": args.port,
                "v": args.v,
                "i": args.i,
                "on": bool(args.on),
                "vout": v,
                "iout": i,
            }
        )


def main() -> None:
    p = argparse.ArgumentParser(description="Test station control")
    sub = p.add_subparsers(dest="cmd", required=True)

    ident = sub.add_parser("psu-ident")
    ident.add_argument("--port", required=True)
    ident.set_defaults(fn=cmd_psu_ident)

    off = sub.add_parser("psu-off")
    off.add_argument("--port", required=True)
    off.set_defaults(fn=cmd_psu_off)

    s = sub.add_parser("psu-set")
    s.add_argument("--port", required=True)
    s.add_argument("--v", type=float, required=True)
    s.add_argument("--i", type=float, required=True)
    s.add_argument("--on", action="store_true")
    s.set_defaults(fn=cmd_psu_set)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
