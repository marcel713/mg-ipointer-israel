"""Vehicle sensors."""
from __future__ import annotations

import re

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import PERCENTAGE, UnitOfLength
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


def _value(data, *keys):
    for key in keys:
        if isinstance(data, dict) and data.get(key) not in (None, ""):
            return data[key]
    return None


class IpSensor(CoordinatorEntity, SensorEntity):
    def __init__(self, coordinator, description):
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.entry.unique_id}_{description[0]}"
        self._attr_name = description[1]

    @property
    def native_value(self):
        data = self.coordinator.data.get("vehicle", {})
        key = self.entity_description[2]
        value = _value(data, *key)
        if self.entity_description[0] == "range":
            if value is None:
                text = _value(data, "electric_State_OF_Charge_Text")
                if isinstance(text, str):
                    match = re.search(r"(\d+(?:\.\d+)?)\s*km", text, re.I)
                    if match:
                        return float(match.group(1))
            try:
                return float(value) if value is not None else None
            except (TypeError, ValueError):
                return None
        if self.entity_description[0] == "battery":
            try:
                return float(value) if value is not None else None
            except (TypeError, ValueError):
                return None
        return str(value) if value is not None else None


SENSORS = [
    ("battery", "Battery level", ("electric_State_OF_Charge",), SensorDeviceClass.BATTERY, PERCENTAGE),
    ("range", "Estimated range", ("electric_Range", "ElectricRange", "Range"), SensorDeviceClass.DISTANCE, UnitOfLength.KILOMETERS),
    ("charging", "Charging status", ("electric_Cable_Charger_Status", "ChargingStatus"), None, None),
    ("charge_end", "Estimated charge completion", ("EstChargeEndDsiplay",), None, None),
]


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([IpSensor(coordinator, item) for item in SENSORS])
