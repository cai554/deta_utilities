"""Config flow for DETA Utilities integration."""
import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from .const import DOMAIN, CONF_PHONE, CONF_PASSWORD

_LOGGER = logging.getLogger(__name__)

class DETAConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for DETA Utilities."""

    VERSION = 1
    CONNECTION_CLASS = config_entries.CONN_CLASS_CLOUD_POLL

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            # Validate credentials
            try:
                # Try to login with provided credentials
                from .coordinator import DETADataUpdateCoordinator
                
                coordinator = DETADataUpdateCoordinator(
                    hass=self.hass,
                    phone=user_input[CONF_PHONE],
                    password=user_input[CONF_PASSWORD]
                )
                
                await coordinator.async_login()
                
                # Store user_id for future use
                user_input["user_id"] = coordinator.user_id
                
                return self.async_create_entry(
                    title=f"大连德泰 ({user_input[CONF_PHONE]})",
                    data=user_input
                )
                
            except Exception as e:
                _LOGGER.error("Authentication failed: %s", e)
                errors["base"] = "invalid_auth"

        data_schema = vol.Schema({
            vol.Required(CONF_PHONE): str,
            vol.Required(CONF_PASSWORD): str,
        })

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow for this handler."""
        return DETAOptionsFlowHandler(config_entry)

class DETAOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle DETA options."""

    def __init__(self, config_entry):
        """Initialize DETA options flow."""
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        """Manage the options."""
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Optional(
                    "update_interval",
                    default=self.config_entry.options.get("update_interval", 60)
                ): vol.All(vol.Coerce(int), vol.Range(min=30, max=360))
            })
        )
        
# 自定义常量，因为homeassistant.const中可能不存在
CONF_PHONE = "phone"
CONF_PASSWORD = "password"