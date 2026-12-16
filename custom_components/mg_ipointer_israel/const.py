"""Constants for MG iPointer Israel."""
from datetime import timedelta

DOMAIN = "mg_ipointer_israel"
API_BASE = "https://iot.pointer4u.co.il/iservices/iPointerAPIV11/api/"
APP_ID = 5
CONF_PHONE = "phone"
CONF_VEHICLE_NUMBER = "vehicle_number"
CONF_ACCESS_TOKEN = "access_token"
CONF_REFRESH_TOKEN = "refresh_token"
UPDATE_INTERVAL = timedelta(minutes=5)
