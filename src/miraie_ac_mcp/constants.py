"""Constants used by the MirAIe HTTP and MQTT clients."""

HTTP_CLIENT_ID = "PBcMcfG19njNCL8AOgvRzIC8AjQa"

LOGIN_URL = "https://auth.miraie.in/simplifi/v1/userManagement/login"
HOMES_URL = "https://app.miraie.in/simplifi/v1/homeManagement/homes"
STATUS_URL = "https://app.miraie.in/simplifi/v1/deviceManagement/devices/{deviceId}/mobile/status"
DEVICE_DETAILS_URL = (
    "https://app.miraie.in/simplifi/v1/deviceManagement/devices/deviceId"
)

MQTT_HOST = "mqtt.miraie.in"
MQTT_PORT = 8883
