"""Constants for MG iPointer Israel."""
from datetime import timedelta

DOMAIN = "mg_ipointer_israel"
API_BASE = "https://iot.pointer4u.co.il/iservices/iPointerAPIV11/api/"
APP_ID = 5
CONF_PHONE = "phone"
CONF_VEHICLE_NUMBER = "vehicle_number"
CONF_ACCESS_TOKEN = "access_token"
CONF_REFRESH_TOKEN = "refresh_token"
CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_SCAN_INTERVAL = 5
MIN_SCAN_INTERVAL = 1
MAX_SCAN_INTERVAL = 1440
UPDATE_INTERVAL = timedelta(minutes=DEFAULT_SCAN_INTERVAL)
