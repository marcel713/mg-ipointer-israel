"""Vehicle sensors."""
from __future__ import annotations

import re

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.const import PERCENTAGE, UnitOfLength
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


def _value(data: dict, *keys: str):
    for key in keys:
        if data.get(key) not in (None, ""):
            return data[key]
    return None


DESCRIPTIONS = (
    SensorEntityDescription(
        key="battery",
        name="Battery level",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
    ),
    SensorEntityDescription(
        key="range",
        name="Estimated range",
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
    ),
    SensorEntityDescription(key="charging", name="Charging status"),
    SensorEntityDescription(key="charge_end", name="Estimated charge completion"),
)


class IpSensor(CoordinatorEntity, SensorEntity):
    """Representation of an iPointer vehicle sensor."""

    entity_description: SensorEntityDescription

    def __init__(self, coordinator, description: SensorEntityDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.entry.unique_id}_{description.key}"

    @property
    def native_value(self):
        data = self.coordinator.data.get("vehicle", {})
        key = self.entity_description.key

        if key == "battery":
            value = _value(data, "electric_State_OF_Charge")
            try:
                return float(value) if value is not None else None
            except (TypeError, ValueError):
                return None

        if key == "range":
            value = _value(data, "ElectricBatteryKM", "electric_Range", "ElectricRange", "Range")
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

        if key == "charging":
            value = _value(
                data, "electric_Cable_Charger_Status", "ChargingStatus"
            )
            return str(value) if value is not None else None

        if key == "charge_end":
            value = _value(data, "EstChargeEndDsiplay")
            return str(value) if value is not None else None

        return None

    @property
    def extra_state_attributes(self):
        """Expose only range-related API fields to help diagnose missing range."""
        if self.entity_description.key != "range":
            return None
        data = self.coordinator.data.get("vehicle", {}) or {}
        if not isinstance(data, dict):
            return None
        return {
            "range_debug_fields": {
                str(key): value
                for key, value in data.items()
                if any(term in str(key).lower() for term in ("range", "_km", "batterykm"))
                or str(key).lower() == "electric_state_of_charge_text"
            }
        }


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up iPointer sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [IpSensor(coordinator, description) for description in DESCRIPTIONS]
    )
