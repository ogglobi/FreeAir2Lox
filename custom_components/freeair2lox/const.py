"""Constants for FreeAir2Lox integration."""

DOMAIN = "freeair2lox"
SCAN_INTERVAL = 60  # seconds

# Sensor descriptions mapping API field names to HA sensors
SENSOR_DESCRIPTIONS = {
    "outdoor_temp": {"name": "Außentemperatur", "unit": "°C", "device_class": "temperature", "icon": "mdi:thermometer"},
    "supply_temp": {"name": "Zulufttemperatur", "unit": "°C", "device_class": "temperature", "icon": "mdi:thermometer"},
    "extract_temp": {"name": "Ablufttemperatur", "unit": "°C", "device_class": "temperature", "icon": "mdi:thermometer"},
    "exhaust_temp": {"name": "Fortlufttemperatur", "unit": "°C", "device_class": "temperature", "icon": "mdi:thermometer"},
    "co2": {"name": "CO₂-Gehalt", "unit": "ppm", "device_class": None, "icon": "mdi:molecule-co2"},
    "supply_humidity": {"name": "Feuchte Zuluft", "unit": "%", "device_class": "humidity", "icon": "mdi:water-percent"},
    "extract_humidity": {"name": "Feuchte Abluft", "unit": "%", "device_class": "humidity", "icon": "mdi:water-percent"},
    "outdoor_humidity": {"name": "Feuchte Außen", "unit": "%", "device_class": "humidity", "icon": "mdi:water-percent"},
    "air_flow": {"name": "Luftstrom", "unit": "m³/h", "device_class": None, "icon": "mdi:weather-windy"},
    "extract_fan_rpm": {"name": "Ablüfter RPM", "unit": "rpm", "device_class": None, "icon": "mdi:fan"},
    "supply_fan_rpm": {"name": "Zulufter RPM", "unit": "rpm", "device_class": None, "icon": "mdi:fan"},
    "rssi": {"name": "Signalstärke", "unit": "dBm", "device_class": None, "icon": "mdi:wifi"},
    "filter_hours": {"name": "Filter Betriebsstunden", "unit": "h", "device_class": None, "icon": "mdi:timer"},
    "operating_hours": {"name": "Betriebsstunden", "unit": "h", "device_class": None, "icon": "mdi:timer-sand"},
    "pressure": {"name": "Luftdruck", "unit": "hPa", "device_class": "atmospheric_pressure", "icon": "mdi:gauge"},
    "air_density": {"name": "Luftdichte", "unit": "kg/m³", "device_class": None, "icon": "mdi:weight"},
}

# Comfort level options for Select entity (FreeAir supports 1-5)
COMFORT_LEVELS = {1: "Stufe 1 (Minimal)", 2: "Stufe 2 (Niedrig)", 3: "Stufe 3 (Mittel)", 4: "Stufe 4 (Hoch)", 5: "Stufe 5 (Max)"}

# Operating mode options for Select entity (FreeAir native modes)
# Note: Mode 0 and 1 both mean "Comfort" - we use 1 as canonical
OPERATING_MODES = {1: "Comfort", 2: "Sleep", 3: "Turbo", 4: "Cool"}