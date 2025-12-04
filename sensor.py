"""Sensor platform for DETA Utilities."""
import logging
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, SENSOR_TYPES, ATTRIBUTION

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass, config_entry, async_add_entities):
    """Set up DETA sensors from config entry."""
    coordinator = hass.data[DOMAIN][config_entry.entry_id]
    
    sensors = []
    for sensor_type in SENSOR_TYPES:
        sensors.append(DETASensor(coordinator, config_entry, sensor_type))
    
    async_add_entities(sensors)

class DETASensor(CoordinatorEntity, SensorEntity):
    """Representation of a DETA sensor."""
    
    _attr_attribution = ATTRIBUTION
    
    def __init__(self, coordinator, config_entry, sensor_type):
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._config_entry = config_entry
        self._sensor_type = sensor_type
        self._sensor_info = SENSOR_TYPES[sensor_type]
        
        self._attr_name = f"{config_entry.title} {self._sensor_info['name']}"
        self._attr_unique_id = f"{config_entry.entry_id}_{sensor_type}"
        self._attr_icon = self._sensor_info["icon"]
        self._attr_unit_of_measurement = self._sensor_info["unit_of_measurement"]
        self._attr_device_class = self._sensor_info["device_class"]
        self._attr_state_class = self._sensor_info["state_class"]
        
        self._address = None
        self._pay_number = None
        self._user_name = None
        self._arrears_money = None
        
    @property
    def state(self):
        """Return the state of the sensor."""
        if self.coordinator.data and self._sensor_type in self.coordinator.data:
            return self.coordinator.data[self._sensor_type]["balance"]
        return None
    
    @property
    def extra_state_attributes(self):
        """Return additional attributes."""
        attrs = {
            "pay_type": self._sensor_info["pay_type"],
        }
        
        if self._address:
            attrs["address"] = self._address
        if self._pay_number:
            attrs["pay_number"] = self._pay_number
        if self._user_name:
            attrs["user_name"] = self._user_name
        if self._arrears_money is not None:
            attrs["arrears_money"] = self._arrears_money
            
        return attrs
    
    @callback
    def _handle_coordinator_update(self):
        """Handle updated data from the coordinator."""
        # Update additional attributes if available
        if self.coordinator.data and self._sensor_type in self.coordinator.data:
            data = self.coordinator.data[self._sensor_type]
            
            # In a real implementation, you would extract these from the API response
            # For now, we'll set them to None
            self._address = None
            self._pay_number = None
            self._user_name = None
            self._arrears_money = None
            
        super()._handle_coordinator_update()
    
    @property
    def device_info(self):
        """Return device information."""
        return {
            "identifiers": {(DOMAIN, self._config_entry.entry_id)},
            "name": self._config_entry.title,
            "manufacturer": "大连德泰",
            "model": "水电燃气查询",
        }