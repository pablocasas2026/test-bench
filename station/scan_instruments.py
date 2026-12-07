"""List serial devices and guess station roles from USB IDs."""

from __future__ import annotations

import json
from pathlib import Path

from serial.tools import list_ports

HINTS = (
    ((0x0D28, 0x0204), "DAPLink / MAX78000 debugger UART (often COM7)"),
    ((0x0403, None), "FTDI — likely SH-U09C5 USB-TTL"),
    ((0x0416, 0x5011), "Nuvoton VCOM — Korad/KD3005 USB"),
    ((0x1A86, None), "WCH CH340 — common cheap USB-serial"),
    ((0x10C4, 0xEA60), "CP210x — ESP32 / some TinySA clones"),
    ((0x1209, None), "TinySA / NanoVNA-style USB"),
    ((0x0483, None), "STM32 VCP — TinySA Ultra / NanoVNA"),
)


def hint_for(vid: int | None, pid: int | None) -> str:
    if vid is None:
        return ""
    for (hvid, hpid), text in HINTS:
        if vid == hvid and (hpid is None or pid == hpid):
            return text
    return ""


def main() -> None:
    rows = []
    print("COM devices:")
    for p in list_ports.comports():
        note = hint_for(p.vid, p.pid)
        vidpid = f"{p.vid:04X}:{p.pid:04X}" if p.vid is not None else "----:----"
        print(f"  {p.device:8}  {vidpid}  {p.description}")
        if note:
            print(f"           -> {note}")
        rows.append(
            {
                "port": p.device,
                "vid": p.vid,
                "pid": p.pid,
                "description": p.description,
                "hint": note,
            }
        )

    out = Path(__file__).resolve().parent / "results"
    out.mkdir(exist_ok=True)
    path = out / "usb_scan.json"
    path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
