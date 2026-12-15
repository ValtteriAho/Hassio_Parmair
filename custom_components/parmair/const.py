"""Constants and register metadata for the Parmair integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

DOMAIN = "parmair"

# Configuration
CONF_HEATER_TYPE = "heater_type"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_SLAVE_ID = "slave_id"
CONF_SOFTWARE_VERSION = "software_version"
CONF_CUSTOM_HEATER_RATING = "custom_heater_rating"
CONF_CUSTOM_FAN_RATING = "custom_fan_rating"

DEFAULT_NAME = "Parmair MAC"
DEFAULT_PORT = 502
DEFAULT_SCAN_INTERVAL = 60  # seconds
DEFAULT_SLAVE_ID = 0  # Parmair devices respond with unit ID 0


@dataclass(frozen=True)
class ModelPowerSpecs:
    """Hardware specs for calculating fan, heating, and heat recovery power."""

    fan_power_max_w: float  # Max power per fan in Watts
    fan_count: int  # Number of fans (typically 2, or 4 for MAC 220)
    heater_power_max_w: float  # Electric post-heater power in Watts
    max_airflow_ls: float  # Max airflow in liters/second (at ~50 Pa)


# Default fallback specs if hardware_type is unknown or missing
DEFAULT_MODEL_SPECS = ModelPowerSpecs(
    fan_power_max_w=118.0,
    fan_count=2,
    heater_power_max_w=1000.0,
    max_airflow_ls=120.0,
)

# Affinity law exponent for EC fan power calculation: P = P_max * (speed/100)^exponent
# Calibrated against physical field measurements on Parmair MAC 150
FAN_POWER_AFFINITY_EXPONENT = 2.55

# Specs per VENT_MACHINE register code
PARMAIR_MODEL_SPECS: dict[int, ModelPowerSpecs] = {
    107: ModelPowerSpecs(
        fan_power_max_w=85.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=75.0
    ),  # MAC 70
    108: ModelPowerSpecs(
        fan_power_max_w=85.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=95.0
    ),  # MAC 80
    109: ModelPowerSpecs(
        fan_power_max_w=118.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=105.0
    ),  # MAC 105
    110: ModelPowerSpecs(
        fan_power_max_w=118.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=110.0
    ),  # MAC 100
    111: ModelPowerSpecs(
        fan_power_max_w=118.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=105.0
    ),  # MAC 105 SLIM
    112: ModelPowerSpecs(
        fan_power_max_w=118.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=120.0
    ),  # MAC 120
    115: ModelPowerSpecs(
        fan_power_max_w=165.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=145.0
    ),  # MAC 150
    117: ModelPowerSpecs(
        fan_power_max_w=165.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=165.0
    ),  # MAC 170
    122: ModelPowerSpecs(
        fan_power_max_w=118.0, fan_count=4, heater_power_max_w=2000.0, max_airflow_ls=220.0
    ),  # MAC 220
    125: ModelPowerSpecs(
        fan_power_max_w=500.0, fan_count=2, heater_power_max_w=2000.0, max_airflow_ls=240.0
    ),  # MAC 250
    212: ModelPowerSpecs(
        fan_power_max_w=118.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=120.0
    ),  # Rexo 120
    215: ModelPowerSpecs(
        fan_power_max_w=165.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=145.0
    ),  # Rexo 150
    300: ModelPowerSpecs(
        fan_power_max_w=118.0, fan_count=2, heater_power_max_w=1000.0, max_airflow_ls=115.0
    ),  # Lämpöiivari II
}

# Software versions
SOFTWARE_VERSION_1 = "1.x"
SOFTWARE_VERSION_2 = "2.x"
SOFTWARE_VERSION_UNKNOWN = "unknown"

# VENT_MACHINE register codes -> display model suffix (same encoding for v1 reg 1244 and v2 reg 1125)
HARDWARE_TYPE_MAP: dict[int, int | str] = {
    107: 70,  # MAC 70
    108: 80,  # MAC 80
    109: 105,  # MAC 105
    110: 100,  # MAC 100
    111: "105 SLIM",  # MAC 105 SLIM
    112: 120,  # MAC 120
    115: 150,  # MAC 150
    117: 170,  # MAC 170
    122: 220,  # MAC 220
    125: 250,  # MAC 250
    212: "Rexo 120",  # MAC Rexo 120
    215: "Rexo 150",  # MAC Rexo 150
    300: "Lämpöiivari II",  # MAC Lämpöiivari II
}

# Heater types - NOTE: Values are REVERSED between firmware versions!
# Firmware 1.xx (register 1240): 0=Water, 1=Electric, 2=None
# Firmware 2.xx (register 1127): 0=Electric, 1=Water, 2=None

# v1.xx heater type values
HEATER_TYPE_ELECTRIC_V1 = 1
HEATER_TYPE_NONE_V1 = 2
HEATER_TYPE_WATER_V1 = 0

# v2.xx heater type values
HEATER_TYPE_ELECTRIC_V2 = 0
HEATER_TYPE_NONE_V2 = 2
HEATER_TYPE_WATER_V2 = 1

# Legacy constants (v1.xx mapping for backward compatibility)
HEATER_TYPE_ELECTRIC = 1
HEATER_TYPE_NONE = 2
HEATER_TYPE_UNKNOWN = -1
HEATER_TYPE_WATER = 0

# Heater type display mappings per firmware version
HEATER_TYPE_MAP_V1: dict[int, str] = {
    HEATER_TYPE_WATER_V1: "Water",
    HEATER_TYPE_ELECTRIC_V1: "Electric",
    HEATER_TYPE_NONE_V1: "None",
}

HEATER_TYPE_MAP_V2: dict[int, str] = {
    HEATER_TYPE_ELECTRIC_V2: "Electric",
    HEATER_TYPE_WATER_V2: "Water",
    HEATER_TYPE_NONE_V2: "None",
}


@dataclass(frozen=True)
class RegisterDefinition:
    """Describe a Modbus holding register used by the integration."""

    key: str
    address: int  # zero-based address expected by pymodbus
    label: str
    scale: float = 1.0
    writable: bool = False
    optional: bool = False
    description: str | None = None

    @property
    def register_id(self) -> int:
        """Return the register ID (Address - 1000 = Register ID)."""

        return self.address - 1000


# Register keys (alphabetical)
REG_ACKNOWLEDGE_ALARMS = "acknowledge_alarms"
REG_ACTUAL_SPEED = "actual_speed"
REG_ALARM_COUNT = "alarm_count"
REG_ALARMS_STATE = "alarms_state"
REG_AUTO_CO2_BOOST = "auto_co2_boost"  # v2.xx only
REG_AUTO_CO2_HOME_AWAY = "auto_co2_home_away"  # v2.xx only
REG_AUTO_COLD_LOWSPEED = "auto_cold_lowspeed"  # v2.xx only
REG_AUTO_HUMIDITY_BOOST = "auto_humidity_boost"  # v2.xx only
REG_AUTO_SUMMER_POWER = "auto_summer_power"  # v2.xx only
REG_AWAY_SPEED = "away_speed"
REG_AWAY_SUPPLY_TEMP_SETPOINT = "away_supply_temp_setpoint"  # v2.xx only
REG_BOOST_OUTDOOR_TEMP_LIMIT = "boost_outdoor_temp_limit"  # v2.xx only
REG_BOOST_SETTING = "boost_setting"
REG_BOOST_STATE = "boost_state"
REG_BOOST_TIMER = "boost_timer"
REG_BOOST_TIME_SETTING = "boost_time_setting"
REG_CO2_BOOST_THRESHOLD = "co2_boost_threshold"  # v2.xx only
REG_CO2_EXHAUST = "co2_exhaust"  # MAC 2 only (v2.xx) - combination sensor in exhaust duct
REG_CO2_HOME_THRESHOLD = "co2_home_threshold"  # v2.xx only
REG_COLD_LOWSPEED_TEMP_LIMIT = "cold_lowspeed_temp_limit"  # v2.xx only
REG_CONTROL_STATE = "control_state"
REG_DEFROST_STATE = "defrost_state"
REG_EXHAUST_FAN_SPEED = "exhaust_fan_speed"
REG_EXHAUST_TEMP = "exhaust_temp"
REG_EXHAUST_TEMP_SETPOINT = "exhaust_temp_setpoint"
REG_FILTER_DAY = "filter_day"
REG_FILTER_INTERVAL = "filter_interval"
REG_FILTER_MONTH = "filter_month"
REG_FILTER_NEXT_DAY = "filter_next_day"
REG_FILTER_NEXT_MONTH = "filter_next_month"
REG_FILTER_NEXT_YEAR = "filter_next_year"
REG_FILTER_REPLACED = "filter_replaced"
REG_FILTER_STATE = "filter_state"
REG_FILTER_YEAR = "filter_year"
REG_FRESH_AIR_TEMP = "fresh_air_temp"
REG_HARDWARE_TYPE = "hardware_type"
REG_HEAT_RECOVERY_EFFICIENCY = "heat_recovery_efficiency"
REG_HEATER_ENABLE = "heater_enable"
REG_HEATER_TYPE = "heater_type"
REG_HEATING_SEASON_AVG_TEMP = "heating_season_avg_temp"  # v2.xx only
REG_HEATING_SEASON_MOMENT_TEMP = "heating_season_moment_temp"  # v2.xx only
REG_HOME_SPEED = "home_speed"
REG_HOME_STATE = "home_state"
REG_HP_RAD_ENABLE = "hp_rad_enable"  # v2.xx only — HEATPUMP_RADIATOR_ENABLE (0/1)
REG_HP_RAD_MODE = "hp_rad_mode"  # v2.xx only — HP_RAD_MODE (0=Off, 1=On, 2=Auto)
REG_HP_RAD_OUTPUT = "hp_rad_output"  # v2.xx only — HP_RAD_O, current output (0/1, RO)
REG_HP_RAD_SUMMER_LIMIT = "hp_rad_summer_limit"  # v2.xx only — HP_RAD_SUMMER (°C)
REG_HP_RAD_WINTER_LIMIT = "hp_rad_winter_limit"  # v2.xx only — HP_RAD_WINTER (°C)
REG_HUMIDITY = "humidity"
REG_HUMIDITY_24H_AVG = "humidity_24h_avg"
REG_LTO_HEAT_RECOVERY_CONTROL = "lto_heat_recovery_control"
REG_OUTDOOR_TEMP_24H_AVG = "outdoor_temp_24h_avg"  # v2.xx only
REG_OVERPRESSURE_STATE = "overpressure_state"
REG_OVERPRESSURE_TIMER = "overpressure_timer"
REG_OVERPRESSURE_TIME_SETTING = "overpressure_time_setting"
REG_POST_HEATER_OUTPUT = "post_heater_output"
REG_POWER = "power"
REG_POWER_LIMIT = "power_limit"
REG_PRE_HEATER_OUTPUT = "pre_heater_output"
REG_SPEED_CONTROL = "speed_control"
REG_SUM_ALARM = "sum_alarm"
REG_SUMMER_MODE = "summer_mode"
REG_SUMMER_MODE_STATE = (
    "summer_mode_state"  # v2.xx only — SUMMER_MODE_I (0=Winter, 1=Mid, 2=Summer)
)
REG_SUMMER_MODE_TEMP_LIMIT = "summer_mode_temp_limit"
REG_SUMMER_SUPPLY_TEMP_MIN = "summer_supply_temp_min"  # v2.xx only
REG_SUPPLY_AFTER_RECOVERY_TEMP = "supply_after_recovery_temp"
REG_SUPPLY_FAN_SPEED = "supply_fan_speed"
REG_SUPPLY_TEMP = "supply_temp"
REG_SUPPLY_TEMP_MAX = "supply_temp_max"  # v2.xx only
REG_SUPPLY_TEMP_SETPOINT = "supply_temp_setpoint"
REG_SOFTWARE_VERSION = "software_version"
REG_TEMP_CONTROL_MODE = "temp_control_mode"  # v2.xx only
REG_TIME_PROGRAM_ENABLE = "time_program_enable"
REG_WASTE_TEMP = "waste_temp"


def _build_registers_v1() -> dict[str, RegisterDefinition]:
    """Build the complete register map for Parmair MAC devices with software version 1.xx.

    This is the current register map from the CSV documentation.
    """

    return {
        REG_HARDWARE_TYPE: RegisterDefinition(REG_HARDWARE_TYPE, 1244, "VENT_MACHINE"),
        REG_SOFTWARE_VERSION: RegisterDefinition(
            REG_SOFTWARE_VERSION, 1018, "MULTI_SW_VER", scale=0.01
        ),
        REG_POWER: RegisterDefinition(REG_POWER, 1208, "POWER_BTN_FI", writable=True),
        REG_CONTROL_STATE: RegisterDefinition(
            REG_CONTROL_STATE, 1185, "IV01_CONTROLSTATE_FO", writable=True
        ),
        REG_ACTUAL_SPEED: RegisterDefinition(REG_ACTUAL_SPEED, 1186, "IV01_SPEED_FO"),
        REG_SPEED_CONTROL: RegisterDefinition(
            REG_SPEED_CONTROL, 1187, "IV01_SPEED_FOC", writable=True
        ),
        REG_FRESH_AIR_TEMP: RegisterDefinition(REG_FRESH_AIR_TEMP, 1020, "TE01_M", scale=0.1),
        REG_SUPPLY_AFTER_RECOVERY_TEMP: RegisterDefinition(
            REG_SUPPLY_AFTER_RECOVERY_TEMP, 1022, "TE05_M", scale=0.1
        ),
        REG_SUPPLY_TEMP: RegisterDefinition(REG_SUPPLY_TEMP, 1023, "TE10_M", scale=0.1),
        REG_EXHAUST_TEMP: RegisterDefinition(REG_EXHAUST_TEMP, 1024, "TE30_M", scale=0.1),
        REG_WASTE_TEMP: RegisterDefinition(REG_WASTE_TEMP, 1025, "TE31_M", scale=0.1),
        REG_EXHAUST_TEMP_SETPOINT: RegisterDefinition(
            REG_EXHAUST_TEMP_SETPOINT, 1060, "TE30_S", scale=0.1, writable=True
        ),
        REG_SUPPLY_TEMP_SETPOINT: RegisterDefinition(
            REG_SUPPLY_TEMP_SETPOINT, 1065, "TE10_S", scale=0.1, writable=True
        ),
        REG_HOME_SPEED: RegisterDefinition(REG_HOME_SPEED, 1104, "HOME_SPEED_S", writable=True),
        REG_AWAY_SPEED: RegisterDefinition(REG_AWAY_SPEED, 1105, "AWAY_SPEED_S", writable=True),
        REG_BOOST_SETTING: RegisterDefinition(
            REG_BOOST_SETTING, 1117, "BOOST_SETTING_S", writable=True
        ),
        REG_HOME_STATE: RegisterDefinition(REG_HOME_STATE, 1200, "HOME_STATE_FI"),
        REG_BOOST_STATE: RegisterDefinition(REG_BOOST_STATE, 1201, "BOOST_STATE_FI"),
        REG_BOOST_TIMER: RegisterDefinition(REG_BOOST_TIMER, 1202, "BOOST_TIMER_FM", writable=True),
        REG_OVERPRESSURE_STATE: RegisterDefinition(REG_OVERPRESSURE_STATE, 1203, "OVERP_STATE_FI"),
        REG_OVERPRESSURE_TIMER: RegisterDefinition(
            REG_OVERPRESSURE_TIMER, 1204, "OVERP_TIMER_FM", writable=True
        ),
        REG_HUMIDITY: RegisterDefinition(REG_HUMIDITY, 1180, "MEXX_FM", optional=True),
        REG_HUMIDITY_24H_AVG: RegisterDefinition(
            REG_HUMIDITY_24H_AVG, 1192, "ME05_AVG_FM", scale=0.1, optional=True
        ),
        REG_LTO_HEAT_RECOVERY_CONTROL: RegisterDefinition(
            REG_LTO_HEAT_RECOVERY_CONTROL, 1046, "FG50_Y", scale=0.1
        ),
        REG_ALARM_COUNT: RegisterDefinition(REG_ALARM_COUNT, 1004, "ALARM_COUNT"),
        REG_SUM_ALARM: RegisterDefinition(REG_SUM_ALARM, 1005, "SUM_ALARM"),
        REG_ALARMS_STATE: RegisterDefinition(REG_ALARMS_STATE, 1206, "ALARMS_STATE_FI"),
        REG_SUMMER_MODE: RegisterDefinition(REG_SUMMER_MODE, 1079, "SUMMER_MODE_S", writable=True),
        REG_TIME_PROGRAM_ENABLE: RegisterDefinition(
            REG_TIME_PROGRAM_ENABLE, 1108, "TP_ENABLE_S", writable=True
        ),
        REG_HEATER_ENABLE: RegisterDefinition(
            REG_HEATER_ENABLE, 1109, "HEATER_ENABLE_S", writable=True
        ),
        # Button registers
        REG_ACKNOWLEDGE_ALARMS: RegisterDefinition(
            REG_ACKNOWLEDGE_ALARMS, 1003, "ACK_ALARMS", writable=True
        ),
        REG_FILTER_REPLACED: RegisterDefinition(
            REG_FILTER_REPLACED, 1205, "FILTER_STATE_FI", writable=True
        ),
        # Select registers
        REG_HEATER_TYPE: RegisterDefinition(
            REG_HEATER_TYPE, 1240, "HEAT_RADIATOR_TYPE", writable=True
        ),
        # Predefined settings registers
        REG_BOOST_TIME_SETTING: RegisterDefinition(
            REG_BOOST_TIME_SETTING, 1106, "BOOST_TIME_S", writable=True
        ),
        REG_OVERPRESSURE_TIME_SETTING: RegisterDefinition(
            REG_OVERPRESSURE_TIME_SETTING, 1107, "OVERP_TIME_S", writable=True
        ),
        REG_SUMMER_MODE_TEMP_LIMIT: RegisterDefinition(
            REG_SUMMER_MODE_TEMP_LIMIT, 1078, "SUMMER_MODE_TE01_LIMIT", scale=0.1, writable=True
        ),
        # Additional number registers
        REG_FILTER_INTERVAL: RegisterDefinition(
            REG_FILTER_INTERVAL, 1085, "FILTER_INTERVAL_S", writable=True
        ),
        # Additional sensor registers
        REG_HEAT_RECOVERY_EFFICIENCY: RegisterDefinition(
            REG_HEAT_RECOVERY_EFFICIENCY, 1190, "FG50_EA_M", scale=0.1
        ),
        REG_DEFROST_STATE: RegisterDefinition(REG_DEFROST_STATE, 1183, "DFRST_FI"),
        REG_SUPPLY_FAN_SPEED: RegisterDefinition(REG_SUPPLY_FAN_SPEED, 1040, "TF10_Y", scale=0.1),
        REG_EXHAUST_FAN_SPEED: RegisterDefinition(REG_EXHAUST_FAN_SPEED, 1042, "PF30_Y", scale=0.1),
        REG_PRE_HEATER_OUTPUT: RegisterDefinition(REG_PRE_HEATER_OUTPUT, 1048, "EC05_Y", scale=0.1),
        REG_POST_HEATER_OUTPUT: RegisterDefinition(
            REG_POST_HEATER_OUTPUT, 1044, "TV45_Y", scale=0.1
        ),
        REG_FILTER_STATE: RegisterDefinition(REG_FILTER_STATE, 1205, "FILTER_STATE_FI"),
        REG_FILTER_DAY: RegisterDefinition(REG_FILTER_DAY, 1086, "FILTER_DAY", writable=True),
        REG_FILTER_MONTH: RegisterDefinition(REG_FILTER_MONTH, 1087, "FILTER_MONTH", writable=True),
        REG_FILTER_YEAR: RegisterDefinition(REG_FILTER_YEAR, 1088, "FILTER_YEAR", writable=True),
        REG_FILTER_NEXT_DAY: RegisterDefinition(
            REG_FILTER_NEXT_DAY, 1089, "FILTERNEXT_DAY", writable=True
        ),
        REG_FILTER_NEXT_MONTH: RegisterDefinition(
            REG_FILTER_NEXT_MONTH, 1090, "FILTERNEXT_MONTH", writable=True
        ),
        REG_FILTER_NEXT_YEAR: RegisterDefinition(
            REG_FILTER_NEXT_YEAR, 1091, "FILTERNEXT_YEAR", writable=True
        ),
        REG_POWER_LIMIT: RegisterDefinition(REG_POWER_LIMIT, 1191, "PWR_LIMIT_FY", scale=0.1),
    }


def _build_registers_v2() -> dict[str, RegisterDefinition]:
    """Build the complete register map for Parmair MAC devices with software version 2.xx.

    Firmware 2.xx uses Register ID + 1000 addressing scheme.
    For example: Register ID 20 (TE01_M) -> Address 1020

    Note: These registers are NOT compatible with 1.xx firmware which uses different
    control registers (POWER_BTN_FI, IV01_CONTROLSTATE_FO, etc.). Firmware 2.xx uses
    UNIT_CONTROL_FO and USERSTATECONTROL_FO instead.
    """
    return {
        # System information - same register IDs as v1 but +1000 offset
        REG_HARDWARE_TYPE: RegisterDefinition(REG_HARDWARE_TYPE, 1125, "VENT_MACHINE"),
        REG_SOFTWARE_VERSION: RegisterDefinition(
            REG_SOFTWARE_VERSION, 1015, "MULTI_SW_VER", scale=0.01
        ),
        # Control registers - v2 uses different control scheme
        REG_POWER: RegisterDefinition(REG_POWER, 1180, "UNIT_CONTROL_FO", writable=True),
        REG_CONTROL_STATE: RegisterDefinition(
            REG_CONTROL_STATE, 1181, "USERSTATECONTROL_FO", writable=True
        ),
        REG_ACTUAL_SPEED: RegisterDefinition(REG_ACTUAL_SPEED, 1187, "IV01_SPEED_FO"),
        REG_SPEED_CONTROL: RegisterDefinition(REG_SPEED_CONTROL, 1187, "IV01_SPEED_FO"),
        # Temperature sensors (×0.1°C scaling)
        REG_FRESH_AIR_TEMP: RegisterDefinition(REG_FRESH_AIR_TEMP, 1020, "TE01_M", scale=0.1),
        REG_SUPPLY_AFTER_RECOVERY_TEMP: RegisterDefinition(
            REG_SUPPLY_AFTER_RECOVERY_TEMP, 1021, "TE05_M", scale=0.1
        ),
        REG_SUPPLY_TEMP: RegisterDefinition(REG_SUPPLY_TEMP, 1022, "TE10_M", scale=0.1),
        REG_EXHAUST_TEMP: RegisterDefinition(REG_EXHAUST_TEMP, 1024, "TE30_M", scale=0.1),
        REG_WASTE_TEMP: RegisterDefinition(REG_WASTE_TEMP, 1023, "TE31_M", scale=0.1),
        # Temperature setpoints (×0.1°C scaling)
        # TE30_S: shared with REG_SUMMER_MODE_TEMP_LIMIT (target room temp / summer mode limit)
        REG_EXHAUST_TEMP_SETPOINT: RegisterDefinition(
            REG_EXHAUST_TEMP_SETPOINT, 1073, "TE30_S", scale=0.1, writable=True
        ),
        REG_SUPPLY_TEMP_SETPOINT: RegisterDefinition(
            REG_SUPPLY_TEMP_SETPOINT, 1061, "TE10_MIN_HOME_S", scale=0.1, writable=True
        ),
        REG_TEMP_CONTROL_MODE: RegisterDefinition(
            REG_TEMP_CONTROL_MODE, 1062, "TE10_CONTROL_MODE_S", writable=True
        ),
        REG_AWAY_SUPPLY_TEMP_SETPOINT: RegisterDefinition(
            REG_AWAY_SUPPLY_TEMP_SETPOINT, 1064, "TE10_MIN_AWAY_S", scale=0.1, writable=True
        ),
        # Speed presets
        REG_HOME_SPEED: RegisterDefinition(REG_HOME_SPEED, 1060, "HOME_SPEED_S", writable=True),
        REG_AWAY_SPEED: RegisterDefinition(REG_AWAY_SPEED, 1063, "AWAY_SPEED_S", writable=True),
        REG_BOOST_SETTING: RegisterDefinition(
            REG_BOOST_SETTING, 1065, "BOOST_SETTING_S", writable=True
        ),
        # State indicators - using soft measurements for v2
        REG_HOME_STATE: RegisterDefinition(REG_HOME_STATE, 1181, "USERSTATECONTROL_FO"),
        REG_BOOST_STATE: RegisterDefinition(REG_BOOST_STATE, 1181, "USERSTATECONTROL_FO"),
        REG_BOOST_TIMER: RegisterDefinition(REG_BOOST_TIMER, 1200, "BOOST_TIMER_FM", writable=True),
        REG_OVERPRESSURE_STATE: RegisterDefinition(
            REG_OVERPRESSURE_STATE, 1181, "USERSTATECONTROL_FO"
        ),
        REG_OVERPRESSURE_TIMER: RegisterDefinition(
            REG_OVERPRESSURE_TIMER, 1201, "OVERP_TIMER_FM", writable=True
        ),
        # Standard sensors (v2.xx)
        REG_HUMIDITY: RegisterDefinition(REG_HUMIDITY, 1025, "ME05_M"),
        REG_HUMIDITY_24H_AVG: RegisterDefinition(
            REG_HUMIDITY_24H_AVG, 1192, "ME05_AVG_FM", scale=0.1
        ),
        REG_CO2_EXHAUST: RegisterDefinition(
            REG_CO2_EXHAUST, 1026, "QE05_M"
        ),  # MAC 2 standard sensor (v2.xx)
        REG_LTO_HEAT_RECOVERY_CONTROL: RegisterDefinition(
            REG_LTO_HEAT_RECOVERY_CONTROL, 1046, "FG50_Y", scale=0.1
        ),
        # Alarm registers
        REG_ALARM_COUNT: RegisterDefinition(REG_ALARM_COUNT, 1004, "ALARM_COUNT"),
        REG_SUM_ALARM: RegisterDefinition(REG_SUM_ALARM, 1005, "SUM_ALARM"),
        REG_ALARMS_STATE: RegisterDefinition(REG_ALARMS_STATE, 1204, "ALARMS_STATE_FI"),
        # Switch registers
        REG_SUMMER_MODE: RegisterDefinition(
            REG_SUMMER_MODE, 1071, "AUTO_SUMMER_COOL_S", writable=True
        ),
        REG_AUTO_SUMMER_POWER: RegisterDefinition(
            REG_AUTO_SUMMER_POWER, 1072, "AUTO_SUMMER_POWER_S", writable=True
        ),
        REG_TIME_PROGRAM_ENABLE: RegisterDefinition(
            REG_TIME_PROGRAM_ENABLE, 1070, "TP_ENABLE_S", writable=True
        ),
        REG_HEATER_ENABLE: RegisterDefinition(
            REG_HEATER_ENABLE, 1074, "AUTO_HEATER_ENABLE_S", writable=True
        ),
        # Button registers
        REG_ACKNOWLEDGE_ALARMS: RegisterDefinition(
            REG_ACKNOWLEDGE_ALARMS, 1003, "ACK_ALARMS", writable=True
        ),
        REG_FILTER_REPLACED: RegisterDefinition(
            REG_FILTER_REPLACED, 1184, "FILTER_STATE_FI", writable=True
        ),
        # Select registers
        REG_HEATER_TYPE: RegisterDefinition(
            REG_HEATER_TYPE, 1127, "HEAT_RADIATOR_TYPE", writable=True
        ),
        # v2.xx automation switches
        REG_AUTO_CO2_BOOST: RegisterDefinition(
            REG_AUTO_CO2_BOOST, 1080, "AUTO_CO2_BOOST_S", writable=True
        ),
        REG_AUTO_HUMIDITY_BOOST: RegisterDefinition(
            REG_AUTO_HUMIDITY_BOOST, 1077, "AUTO_HUMIDITY_BOOST_S", writable=True
        ),
        REG_AUTO_CO2_HOME_AWAY: RegisterDefinition(
            REG_AUTO_CO2_HOME_AWAY, 1081, "AUTO_HOMEAWAY_S", writable=True
        ),
        REG_AUTO_COLD_LOWSPEED: RegisterDefinition(
            REG_AUTO_COLD_LOWSPEED, 1075, "AUTO_COLD_LOWSPEED_S", writable=True
        ),
        REG_COLD_LOWSPEED_TEMP_LIMIT: RegisterDefinition(
            REG_COLD_LOWSPEED_TEMP_LIMIT, 1076, "COLD_LOWSPEED_S", scale=0.1, writable=True
        ),
        # v2.xx CO2 threshold setpoints
        REG_CO2_HOME_THRESHOLD: RegisterDefinition(
            REG_CO2_HOME_THRESHOLD, 1082, "QE_HOME_S", writable=True
        ),
        REG_CO2_BOOST_THRESHOLD: RegisterDefinition(
            REG_CO2_BOOST_THRESHOLD, 1083, "QE_BOOST_S", writable=True
        ),
        # Predefined settings registers
        REG_BOOST_TIME_SETTING: RegisterDefinition(
            REG_BOOST_TIME_SETTING, 1066, "BOOST_TIME_S", writable=True
        ),
        REG_OVERPRESSURE_TIME_SETTING: RegisterDefinition(
            REG_OVERPRESSURE_TIME_SETTING, 1069, "OVERP_TIME_S", writable=True
        ),
        # Season state: 0=Winter, 1=Mid-season, 2=Summer (read-only)
        REG_SUMMER_MODE_STATE: RegisterDefinition(REG_SUMMER_MODE_STATE, 1189, "SUMMER_MODE_I"),
        # Heat pump module (only populated when HEATPUMP_RADIATOR_ENABLE == 1)
        REG_HP_RAD_ENABLE: RegisterDefinition(
            REG_HP_RAD_ENABLE, 1124, "HEATPUMP_RADIATOR_ENABLE", writable=True
        ),
        REG_HP_RAD_OUTPUT: RegisterDefinition(REG_HP_RAD_OUTPUT, 1050, "HP_RAD_O"),
        REG_HP_RAD_MODE: RegisterDefinition(REG_HP_RAD_MODE, 1091, "HP_RAD_MODE", writable=True),
        REG_HP_RAD_WINTER_LIMIT: RegisterDefinition(
            REG_HP_RAD_WINTER_LIMIT, 1092, "HP_RAD_WINTER", scale=0.1, writable=True
        ),
        REG_HP_RAD_SUMMER_LIMIT: RegisterDefinition(
            REG_HP_RAD_SUMMER_LIMIT, 1093, "HP_RAD_SUMMER", scale=0.1, writable=True
        ),
        # TE30_S: same physical register as REG_EXHAUST_TEMP_SETPOINT (target room temp in summer)
        REG_SUMMER_MODE_TEMP_LIMIT: RegisterDefinition(
            REG_SUMMER_MODE_TEMP_LIMIT, 1073, "TE30_S", scale=0.1, writable=True
        ),
        # Seasonal and temperature limits (v2.xx)
        REG_HEATING_SEASON_AVG_TEMP: RegisterDefinition(
            REG_HEATING_SEASON_AVG_TEMP, 1094, "HEATING_SEASON_AVERAGE", scale=0.1, writable=True
        ),
        REG_HEATING_SEASON_MOMENT_TEMP: RegisterDefinition(
            REG_HEATING_SEASON_MOMENT_TEMP, 1095, "HEATING_SEASON_MOMENT", scale=0.1, writable=True
        ),
        REG_SUMMER_SUPPLY_TEMP_MIN: RegisterDefinition(
            REG_SUMMER_SUPPLY_TEMP_MIN, 1096, "TE10_MIN_SUMMER_S", scale=0.1, writable=True
        ),
        REG_SUPPLY_TEMP_MAX: RegisterDefinition(
            REG_SUPPLY_TEMP_MAX, 1097, "TE10_MAX_S", scale=0.1, writable=True
        ),
        REG_BOOST_OUTDOOR_TEMP_LIMIT: RegisterDefinition(
            REG_BOOST_OUTDOOR_TEMP_LIMIT, 1098, "BST_TE01_LIMIT", scale=0.1, writable=True
        ),
        # Additional number registers
        REG_FILTER_INTERVAL: RegisterDefinition(
            REG_FILTER_INTERVAL, 1090, "FILTER_INTERVAL_S", writable=True
        ),
        # Additional sensor registers
        REG_HEAT_RECOVERY_EFFICIENCY: RegisterDefinition(
            REG_HEAT_RECOVERY_EFFICIENCY, 1183, "FG50_EA_M", scale=0.1
        ),
        REG_DEFROST_STATE: RegisterDefinition(REG_DEFROST_STATE, 1182, "DFRST_FI"),
        REG_SUPPLY_FAN_SPEED: RegisterDefinition(REG_SUPPLY_FAN_SPEED, 1040, "TF10_Y", scale=0.1),
        REG_EXHAUST_FAN_SPEED: RegisterDefinition(REG_EXHAUST_FAN_SPEED, 1042, "PF30_Y", scale=0.1),
        REG_PRE_HEATER_OUTPUT: RegisterDefinition(REG_PRE_HEATER_OUTPUT, 1048, "EC05_Y", scale=0.1),
        REG_POST_HEATER_OUTPUT: RegisterDefinition(
            REG_POST_HEATER_OUTPUT, 1044, "TV45_Y", scale=0.1
        ),
        REG_POWER_LIMIT: RegisterDefinition(REG_POWER_LIMIT, 1199, "PWR_LIMIT_FY", scale=0.1),
        REG_OUTDOOR_TEMP_24H_AVG: RegisterDefinition(
            REG_OUTDOOR_TEMP_24H_AVG, 1213, "TE01_AVG_FM", scale=0.1
        ),
        REG_FILTER_STATE: RegisterDefinition(REG_FILTER_STATE, 1184, "FILTER_STATE_FI"),
        REG_FILTER_DAY: RegisterDefinition(REG_FILTER_DAY, 1193, "FILTER_DAY", writable=True),
        REG_FILTER_MONTH: RegisterDefinition(REG_FILTER_MONTH, 1194, "FILTER_MONTH", writable=True),
        REG_FILTER_YEAR: RegisterDefinition(REG_FILTER_YEAR, 1195, "FILTER_YEAR", writable=True),
        REG_FILTER_NEXT_DAY: RegisterDefinition(
            REG_FILTER_NEXT_DAY, 1196, "FILTERNEXT_DAY", writable=True
        ),
        REG_FILTER_NEXT_MONTH: RegisterDefinition(
            REG_FILTER_NEXT_MONTH, 1197, "FILTERNEXT_MONTH", writable=True
        ),
        REG_FILTER_NEXT_YEAR: RegisterDefinition(
            REG_FILTER_NEXT_YEAR, 1198, "FILTERNEXT_YEAR", writable=True
        ),
    }


def get_registers_for_version(software_version: str) -> dict[str, RegisterDefinition]:
    """Get the appropriate register map based on software version.

    Args:
        software_version: Software version string (e.g., "1.x", "2.x", "1.83", "2.28")

    Returns:
        Dictionary mapping register keys to RegisterDefinition objects
    """
    # Check for firmware 2.00-2.99 range (handles both "2.x" constant and "2.28" actual versions)
    if software_version == SOFTWARE_VERSION_2 or software_version.startswith("2."):
        return _build_registers_v2()
    else:
        # Default to v1 for firmware 1.00-1.99 or unknown versions
        return _build_registers_v1()


# Build the default register map (v1)
REGISTERS = _build_registers_v1()

# Static registers (read once at startup - values don't change during operation)
STATIC_REGISTER_KEYS = (
    REG_SOFTWARE_VERSION,  # Software version never changes
    REG_HARDWARE_TYPE,  # Hardware model (80/100/150) never changes
    REG_HEATER_TYPE,  # Heater type (water/electric) rarely changes
    REG_HP_RAD_ENABLE,  # Heat pump module installed flag (v2 only, skipped on v1)
)

# Dynamic registers (polled regularly - values change during operation)
POLLING_REGISTER_KEYS = (
    REG_POWER,
    REG_CONTROL_STATE,
    REG_ACTUAL_SPEED,
    REG_SPEED_CONTROL,
    REG_FRESH_AIR_TEMP,
    REG_SUPPLY_AFTER_RECOVERY_TEMP,
    REG_SUPPLY_TEMP,
    REG_EXHAUST_TEMP,
    REG_WASTE_TEMP,
    REG_EXHAUST_TEMP_SETPOINT,
    REG_SUPPLY_TEMP_SETPOINT,
    REG_HOME_SPEED,
    REG_AWAY_SPEED,
    REG_HOME_STATE,
    REG_BOOST_STATE,
    REG_BOOST_TIMER,
    REG_OVERPRESSURE_STATE,
    REG_OVERPRESSURE_TIMER,
    REG_HUMIDITY,
    REG_HUMIDITY_24H_AVG,
    REG_CO2_EXHAUST,  # MAC 2 only (will be unavailable in older devices)
    REG_LTO_HEAT_RECOVERY_CONTROL,
    REG_ALARM_COUNT,
    REG_SUM_ALARM,
    REG_ALARMS_STATE,
    REG_HEAT_RECOVERY_EFFICIENCY,
    REG_DEFROST_STATE,
    REG_SUPPLY_FAN_SPEED,
    REG_EXHAUST_FAN_SPEED,
    REG_PRE_HEATER_OUTPUT,
    REG_POST_HEATER_OUTPUT,
    REG_FILTER_STATE,
    REG_FILTER_DAY,
    REG_FILTER_MONTH,
    REG_FILTER_YEAR,
    REG_FILTER_NEXT_DAY,
    REG_FILTER_NEXT_MONTH,
    REG_FILTER_NEXT_YEAR,
    REG_SUMMER_MODE,
    REG_TIME_PROGRAM_ENABLE,
    REG_HEATER_ENABLE,
    REG_BOOST_TIME_SETTING,
    REG_OVERPRESSURE_TIME_SETTING,
    REG_SUMMER_MODE_TEMP_LIMIT,
    REG_BOOST_SETTING,
    REG_FILTER_INTERVAL,
    REG_POWER_LIMIT,
    # v2.xx only - skipped by v1 coordinator via "if key in self._registers"
    REG_TEMP_CONTROL_MODE,
    REG_AWAY_SUPPLY_TEMP_SETPOINT,
    REG_AUTO_SUMMER_POWER,
    REG_AUTO_CO2_BOOST,
    REG_AUTO_HUMIDITY_BOOST,
    REG_AUTO_CO2_HOME_AWAY,
    REG_AUTO_COLD_LOWSPEED,
    REG_COLD_LOWSPEED_TEMP_LIMIT,
    REG_CO2_HOME_THRESHOLD,
    REG_CO2_BOOST_THRESHOLD,
    REG_SUMMER_MODE_STATE,
    REG_HEATING_SEASON_AVG_TEMP,
    REG_HEATING_SEASON_MOMENT_TEMP,
    REG_SUMMER_SUPPLY_TEMP_MIN,
    REG_SUPPLY_TEMP_MAX,
    REG_BOOST_OUTDOOR_TEMP_LIMIT,
    REG_OUTDOOR_TEMP_24H_AVG,
    REG_HP_RAD_OUTPUT,
    REG_HP_RAD_MODE,
    REG_HP_RAD_WINTER_LIMIT,
    REG_HP_RAD_SUMMER_LIMIT,
)


def get_register_definition(
    key: str, registers: dict[str, RegisterDefinition] | None = None
) -> RegisterDefinition:
    """Return the register definition for a given key.

    Args:
        key: Register key to look up
        registers: Optional register map to use. If None, uses default REGISTERS.

    Returns:
        RegisterDefinition for the requested register
    """
    reg_map = registers if registers is not None else REGISTERS
    if key not in reg_map:
        raise KeyError(f"Register '{key}' not defined")
    return reg_map[key]


# Operating modes for IV01_CONTROLSTATE (V1) / USERSTATECONTROL_FO (V2)
MODE_STOP = 0
MODE_AWAY = 1
MODE_HOME = 2
MODE_BOOST = 3
MODE_OVERPRESSURE = 4  # V1 only
MODE_AWAY_TIMER = 5  # V1 only
MODE_HOME_TIMER = 6  # V1 only
MODE_BOOST_TIMER = 7  # V1 only
MODE_OVERPRESSURE_TIMER = 8  # V1 only
MODE_MANUAL = 9  # V1 only

# V2-specific modes (USERSTATECONTROL_FO register)
MODE_SAUNA = 4  # V2 only — Humidity override / Sauna mode
MODE_FIREPLACE = 5  # V2 only — Fireplace mode

# Control state display mapping (differs by firmware version)
# V1.x IV01_CONTROLSTATE_FO: Stop, Away, Home, Boost, Overpressure, timers, Manual
# V2.x USERSTATECONTROL_FO: 0=Off, 1=Away, 2=Home, 3=Boost, 4=Sauna, 5=Fireplace
CONTROL_STATE_MAP_V1: dict[int, str] = {
    MODE_STOP: "Stop",
    MODE_AWAY: "Away",
    MODE_HOME: "Home",
    MODE_BOOST: "Boost",
    MODE_OVERPRESSURE: "Overpressure",
    MODE_AWAY_TIMER: "Away Timer",
    MODE_HOME_TIMER: "Home Timer",
    MODE_BOOST_TIMER: "Boost Timer",
    MODE_OVERPRESSURE_TIMER: "Overpressure Timer",
    MODE_MANUAL: "Manual",
}
CONTROL_STATE_MAP_V2: dict[int, str] = {
    0: "Off",
    1: "Away",
    2: "Home",
    3: "Boost",
    4: "Sauna",
    5: "Fireplace",
}

# POWER_BTN states (V1: POWER_BTN_FI = Off/Shutting Down/Starting/Running)
POWER_OFF = 0
POWER_SHUTTING_DOWN = 1
POWER_STARTING = 2
POWER_RUNNING = 3

# Power state display mapping (differs by firmware version)
# V1.x POWER_BTN_FI: 0=Off, 1=Shutting Down, 2=Starting, 3=Running
# V2.x UNIT_CONTROL_FO: 0=Off, 1=On
POWER_STATE_MAP_V1: dict[int, str] = {
    POWER_OFF: "Off",
    POWER_SHUTTING_DOWN: "Shutting Down",
    POWER_STARTING: "Starting",
    POWER_RUNNING: "Running",
}
POWER_STATE_MAP_V2: dict[int, str] = {0: "Off", 1: "On"}

# Filter state display mapping (differs by firmware version)
# V1.x FILTER_STATE_FI: 0=Replace, 1=OK
FILTER_STATE_MAP_V1: dict[int, str] = {0: "Replace", 1: "OK"}
# V2.x FILTER_STATE_FI: 0=Idle/OK, 1=Acknowledge Change, 2=Replace Reminder
FILTER_STATE_MAP_V2: dict[int, str] = {
    0: "OK",
    1: "Acknowledge Change",
    2: "Replace Reminder",
}

# V2.x SUMMER_MODE_I: 0=Winter, 1=Mid-season, 2=Summer
SEASON_STATE_MAP: dict[int, str] = {
    0: "winter",
    1: "mid_season",
    2: "summer",
}


def scale_to_raw(value: float | int, scale: float = 1.0) -> int:
    """Convert engineering units to unsigned 16-bit Modbus raw register value.

    Negative values are encoded as 16-bit two's complement (0..65535) so
    pymodbus write_register succeeds for negative temperatures such as -5.0 °C.
    """
    raw = int(value) if scale == 1 else int(round(float(value) / scale))
    if raw < 0:
        raw &= 0xFFFF
    return raw


def derive_operational_mode(data: dict[str, Any] | None) -> str | None:
    """Derive the effective operational mode from register data.

    Hierarchical derivation:
    1. Off state (power == 0 or control_state == 0)
    2. Away state (control_state == 1)
    3. Home state (control_state == 2):
       - Automated CO2 boost
       - Automated humidity boost
       - Timed boost
       - Active summer cooling bypass (only when damper is open & outdoor air cooler than room)
       - Default: home
    4. Boost state (control_state == 3)
    5. Sauna state (control_state == 4)
    6. Fireplace state (control_state == 5)
    """
    if not data:
        return None

    power = data.get("power")
    if power == 0:
        return "off"

    control_state = data.get("control_state")
    if control_state is None:
        return None
    control_state = int(control_state)

    if control_state == 0:
        return "off"

    if data.get("defrost_state") == 1:
        return "defrost"

    if control_state == 3:  # Boost
        co2 = data.get("co2_exhaust")
        co2_threshold = data.get("co2_boost_threshold")
        if (
            data.get("auto_co2_boost") == 1
            and co2 is not None
            and co2_threshold is not None
            and co2 >= co2_threshold
        ):
            return "co2_boost"

        humidity = data.get("humidity")
        humidity_avg = data.get("humidity_24h_avg")
        if (
            data.get("auto_humidity_boost") == 1
            and humidity is not None
            and humidity_avg is not None
            and humidity > humidity_avg
        ):
            return "humidity_boost"

        return "boost"

    if control_state == 4:
        return "sauna"

    if control_state == 5:
        return "fireplace"

    if control_state == 2:  # Home
        co2 = data.get("co2_exhaust")
        co2_threshold = data.get("co2_boost_threshold")
        if (
            data.get("auto_co2_boost") == 1
            and co2 is not None
            and co2_threshold is not None
            and co2 >= co2_threshold
        ):
            return "co2_boost"

        humidity = data.get("humidity")
        humidity_avg = data.get("humidity_24h_avg")
        actual_speed = data.get("actual_speed")
        home_speed = data.get("home_speed")
        if (
            data.get("auto_humidity_boost") == 1
            and humidity is not None
            and humidity_avg is not None
        ):
            if humidity > humidity_avg + 5:
                return "humidity_boost"
            if (
                actual_speed is not None
                and home_speed is not None
                and actual_speed > home_speed
                and humidity > humidity_avg
            ):
                return "humidity_boost"

        boost_timer = data.get("boost_timer")
        if boost_timer is not None and boost_timer > 0:
            return "boost"

        cold_limit = data.get("cold_lowspeed_temp_limit")
        fresh_temp = data.get("fresh_air_temp")
        if (
            data.get("auto_cold_lowspeed") == 1
            and fresh_temp is not None
            and cold_limit is not None
            and fresh_temp <= cold_limit
            and (actual_speed is None or home_speed is None or actual_speed < home_speed)
        ):
            return "cold_lowspeed"

        summer_mode = data.get("summer_mode", 0)
        if summer_mode != 0:
            summer_state = data.get("summer_mode_state")
            summer_season_ok = summer_state == 2 if summer_state is not None else True
            lto_control = data.get("lto_heat_recovery_control")
            fresh_temp = data.get("fresh_air_temp")
            exhaust_temp = data.get("exhaust_temp")
            summer_temp_limit = data.get("summer_mode_temp_limit") or 21.0

            if (
                summer_season_ok
                and lto_control is not None
                and lto_control < 10.0
                and fresh_temp is not None
                and exhaust_temp is not None
                and fresh_temp < exhaust_temp
                and exhaust_temp >= summer_temp_limit
            ):
                return "summer"

        return "home"

    if control_state == 1:
        return "away"

    return None
