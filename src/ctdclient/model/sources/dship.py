import logging
from collections.abc import Iterable
from xml.parsers.expat import ExpatError

import requests
import xmltodict

logger = logging.getLogger(__name__)

CRUISE = "SYS.DISP.ExpNumber"
STATION = "ActionLog.PUP.DopName"
DEVICE = "ActionLog.PUP.DeviceShortName"
LATITUDE = "SYS.STR.PosLat"
LONGITUDE = "SYS.STR.PosLon"
WATER_DEPTH = "SYS.CALC.WaterDepth"
AIR_PRESSURE = "Weatherstation.PEUMA.Air_pressure"


class DshipSource:
    """Read live DSHIP values and remember the last CTD station."""

    def __init__(self) -> None:
        self.cruise = ""
        self.ctd_station = ""

    def fetch(self, base_url: str, addresses: Iterable[str]) -> dict[str, str]:
        """
        Read all addresses, plus the ones needed to find the CTD station.

        Raises requests.ConnectionError when DSHIP cannot be reached.
        """
        readings = {
            address: read_sample(f"{base_url.rstrip('/')}/{address}")
            for address in dict.fromkeys([*addresses, CRUISE, STATION, DEVICE])
        }
        readings[STATION] = self.update_ctd_station(
            readings[CRUISE], readings[STATION], readings[DEVICE]
        )
        return {
            address: format_value(address, value) if value else ""
            for address, value in readings.items()
        }

    def update_ctd_station(
        self, cruise: str | None, station: str | None, device: str | None
    ) -> str:
        """Keep the last CTD station while other devices are in use."""
        if cruise and cruise != self.cruise:
            self.cruise = cruise
            self.ctd_station = ""
        # None means the device could not be read, so it may not be the CTD.
        if station and device is not None:
            if device.strip().lower() in ("ctd", ""):
                self.ctd_station = format_station(station)
        return self.ctd_station


def read_sample(url: str) -> str | None:
    """Read one value. Returns None if this value is not available."""
    try:
        response = requests.get(url, timeout=1)
    except requests.ReadTimeout:
        return None
    if response.status_code != 200:
        return None
    try:
        value = xmltodict.parse(response.text)["sample"]["value"]
    except (ExpatError, KeyError, TypeError) as error:
        logger.warning("Could not read DSHIP sample from %s: %s", url, error)
        return None
    return "" if value is None else str(value)


def format_station(value: str) -> str:
    """Turn a device operation like EMB394_7-1 into 007-01."""
    try:
        station, event = value.rsplit("_", 1)[1].split("-")
        return f"{int(station):03d}-{int(event):02d}"
    except (IndexError, ValueError):
        return "000-00"


def format_value(address: str, value: str) -> str:
    try:
        if address in (LATITUDE, LONGITUDE):
            *degrees, number = value.split()
            wide = address == LONGITUDE and float(number) < 10
            gap = "  " if wide else " "
            return gap.join([*degrees, f"{float(number):.6f}"])
        if address == WATER_DEPTH:
            return f"{float(value): .1f} m"
        if address == AIR_PRESSURE:
            return f"{float(value): .1f} hPa"
    except ValueError:
        return ""
    return value
