"""Data update coordinator for DETA Utilities."""
import asyncio
import logging
from datetime import timedelta
import aiohttp
import async_timeout
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .const import (
    DOMAIN, LOGIN_URL, QUERY_URL, 
    UPDATE_INTERVAL, TOKEN_REFRESH_INTERVAL
)

_LOGGER = logging.getLogger(__name__)

class DETADataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching DETA data."""
    
    def __init__(self, hass: HomeAssistant, phone: str, password: str):
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=UPDATE_INTERVAL),
        )
        self.phone = phone
        self.password = password
        self.token = None
        self.user_id = None
        self._session = aiohttp.ClientSession()
        self.last_login = None

    async def async_login(self):
        """Login to DETA API."""
        headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Html5Plus/1.0 (Immersed/20) uni-app",
            "Content-Type": "application/json",
            "Accept": "*/*",
            "Accept-Language": "zh-CN,zh-Hans;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
        
        payload = {
            "phone": self.phone,
            "loginPassword": self.password,
            "machineCode": ""
        }
        
        try:
            async with async_timeout.timeout(30):
                async with self._session.post(
                    LOGIN_URL, 
                    headers=headers, 
                    json=payload
                ) as response:
                    if response.status != 200:
                        raise UpdateFailed(f"Login failed with status {response.status}")
                    
                    data = await response.json()
                    
                    if not data.get("success"):
                        raise UpdateFailed(f"Login failed: {data.get('message')}")
                    
                    result = data.get("result", {})
                    self.token = result.get("token")
                    self.user_id = result.get("memeberInfo", {}).get("id")
                    
                    if not self.token or not self.user_id:
                        raise UpdateFailed("Invalid response from server")
                    
                    _LOGGER.info("Login successful for user %s", self.phone)
                    
        except asyncio.TimeoutError as err:
            raise UpdateFailed(f"Timeout connecting to DETA API: {err}")
        except Exception as err:
            raise UpdateFailed(f"Error communicating with DETA API: {err}")

    async def _async_update_data(self):
        """Fetch data from API endpoint."""
        # Refresh token if needed
        if not self.token:
            await self.async_login()
        
        data = {}
        
        for sensor_type, sensor_info in {
            "electricity": {"pay_type": "000001", "name": "电费"},
            "gas": {"pay_type": "000002", "name": "燃气费"}
        }.items():
            try:
                balance = await self._get_balance(sensor_info["pay_type"])
                if balance is not None:
                    data[sensor_type] = {
                        "balance": float(balance),
                        "pay_type": sensor_info["pay_type"],
                        "name": sensor_info["name"]
                    }
            except Exception as err:
                _LOGGER.error("Error fetching %s balance: %s", sensor_info["name"], err)
        
        return data

    async def _get_balance(self, pay_type: str):
        """Get balance for specific pay type."""
        headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Html5Plus/1.0 (Immersed/20) uni-app",
            "Content-Type": "application/json",
            "X-Access-Token": self.token,
            "Accept": "*/*",
            "Accept-Language": "zh-CN,zh-Hans;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
        
        payload = {
            "payType": pay_type,
            "userId": self.user_id
        }
        
        try:
            async with async_timeout.timeout(30):
                async with self._session.post(
                    QUERY_URL, 
                    headers=headers, 
                    json=payload
                ) as response:
                    if response.status == 401:
                        # Token expired, try to login again
                        await self.async_login()
                        headers["X-Access-Token"] = self.token
                        
                        async with self._session.post(
                            QUERY_URL, 
                            headers=headers, 
                            json=payload
                        ) as retry_response:
                            data = await retry_response.json()
                    else:
                        data = await response.json()
                    
                    if not data.get("success"):
                        _LOGGER.warning("Query failed: %s", data.get("message"))
                        return None
                    
                    result = data.get("result", [])
                    if result and len(result) > 0:
                        return result[0].get("balance", "0.00")
                    else:
                        return None
                        
        except asyncio.TimeoutError:
            _LOGGER.warning("Timeout fetching %s balance", pay_type)
            return None
        except Exception as err:
            _LOGGER.error("Error fetching balance: %s", err)
            return None

    async def async_close(self):
        """Close the session."""
        if self._session:
            await self._session.close()