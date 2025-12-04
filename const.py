"""Constants for DETA Utilities integration."""

DOMAIN = "deta_utilities"
NAME = "大连德泰水电燃气查询"
ATTRIBUTION = "Data provided by dtfw.deta.com.cn"

# API endpoints
BASE_URL = "https://dtfw.deta.com.cn/app"
LOGIN_URL = f"{BASE_URL}/user/login/applogin"
QUERY_URL = f"{BASE_URL}/user/house/getHouseNumList4App"

# Configuration
CONF_PHONE = "phone"
CONF_PASSWORD = "password"
CONF_USER_ID = "user_id"

# Update intervals
UPDATE_INTERVAL = 3600  # 1 hour
TOKEN_REFRESH_INTERVAL = 86400  # 24 hours

# Sensor types
SENSOR_TYPES = {
    "electricity": {
        "name": "电费余额",
        "pay_type": "000001",
        "icon": "mdi:lightning-bolt",
        "unit_of_measurement": "元",
        "device_class": "monetary",
        "state_class": "total",
    },
    "gas": {
        "name": "燃气费余额",
        "pay_type": "000002",
        "icon": "mdi:fire",
        "unit_of_measurement": "元",
        "device_class": "monetary",
        "state_class": "total",
    }
}