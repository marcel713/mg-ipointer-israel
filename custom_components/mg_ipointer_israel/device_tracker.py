"""Vehicle location tracker."""
from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


class IpTracker(CoordinatorEntity, TrackerEntity):
    _attr_name = "Vehicle location"
    _attr_has_entity_name = True
    _attr_source_type = SourceType.GPS

    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.unique_id}_location"

    @property
    def latitude(self):
        data = self.coordinator.data.get("location", {})
        return data.get("Latitude", data.get("latitude"))

    @property
    def longitude(self):
        data = self.coordinator.data.get("location", {})
        return data.get("Longtitude", data.get("Longitude", data.get("longitude")))


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([IpTracker(hass.data[DOMAIN][entry.entry_id])])
