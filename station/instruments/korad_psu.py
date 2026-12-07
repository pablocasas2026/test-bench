"""Korad / KD3005x USB serial (9600 8N1, no newline). Safe defaults: output off."""

from __future__ import annotations

import time
from typing import Optional

import serial


class KoradPsu:
    def __init__(self, port: str, baud: int = 9600, timeout: float = 1.0) -> None:
        self._ser = serial.Serial(port, baudrate=baud, timeout=timeout)
        time.sleep(0.2)

    def close(self) -> None:
        if self._ser.is_open:
            try:
                self.output(False)
            except OSError:
                pass
            self._ser.close()

    def _write(self, cmd: str) -> None:
        self._ser.reset_input_buffer()
        self._ser.write(cmd.encode("ascii"))
        time.sleep(0.06)

    def _query(self, cmd: str, nbytes: int) -> str:
        self._write(cmd)
        raw = self._ser.read(nbytes)
        return raw.decode("ascii", errors="replace").strip()

    def identify(self) -> str:
        return self._query("*IDN?", 32)

    def set_voltage(self, volts: float) -> None:
        if not 0.0 <= volts <= 30.0:
            raise ValueError("voltage out of range 0-30 V")
        self._write(f"VSET1:{volts:05.2f}")

    def set_current(self, amps: float) -> None:
        if not 0.0 <= amps <= 5.0:
            raise ValueError("current out of range 0-5 A")
        self._write(f"ISET1:{amps:05.3f}")

    def output(self, on: bool) -> None:
        self._write("OUT1" if on else "OUT0")

    def vout(self) -> Optional[float]:
        s = self._query("VOUT1?", 5)
        try:
            return float(s)
        except ValueError:
            return None

    def iout(self) -> Optional[float]:
        s = self._query("IOUT1?", 5)
        try:
            return float(s)
        except ValueError:
            return None

    def __enter__(self) -> "KoradPsu":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
