"""Number platform for Parmair MAC integration."""

from __future__ import annotations

import logging

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONCENTRATION_PARTS_PER_MILLION, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DOMAIN,
    REG_AWAY_SUPPLY_TEMP_SETPOINT,
    REG_BOOST_OUTDOOR_TEMP_LIMIT,
    REG_BOOST_TIMER,
    REG_CO2_BOOST_THRESHOLD,
    REG_CO2_HOME_THRESHOLD,
    REG_COLD_LOWSPEED_TEMP_LIMIT,
    REG_EXHAUST_TEMP_SETPOINT,
    REG_HEATING_SEASON_AVG_TEMP,
    REG_HEATING_SEASON_MOMENT_TEMP,
    REG_HP_RAD_SUMMER_LIMIT,
    REG_HP_RAD_WINTER_LIMIT,
    REG_OVERPRESSURE_TIMER,
    REG_SUMMER_MODE_TEMP_LIMIT,
    REG_SUMMER_SUPPLY_TEMP_MIN,
    REG_SUPPLY_TEMP_MAX,
    REG_SUPPLY_TEMP_SETPOINT,
    SOFTWARE_VERSION_1,
)
from .coordinator import ParmairCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Parmair number platform."""
    coordinator: ParmairCoordinator = hass.data[DOMAIN][entry.entry_id]

    is_v2 = not (
        coordinator.software_version == SOFTWARE_VERSION_1
        or str(coordinator.software_version).startswith("1.")
    )

    entities: list[NumberEntity] = [
        ParmairTemperatureSetpointNumber(
            coordinator, entry, REG_EXHAUST_TEMP_SETPOINT, "Exhaust Temperature Setpoint"
        ),
        ParmairTemperatureSetpointNumber(
            coordinator, entry, REG_SUPPLY_TEMP_SETPOINT, "Supply Temperature Setpoint"
        ),
        ParmairTemperatureSetpointNumber(
            coordinator, entry, REG_SUMMER_MODE_TEMP_LIMIT, "Summer Mode Temperature Limit"
        ),
        ParmairTimerNumber(
            coordinator,
            entry,
            REG_BOOST_TIMER,
            "Boost Timer",
            "mdi:timer",
            "Set boost mode timer in minutes",
        ),
        ParmairTimerNumber(
            coordinator,
            entry,
            REG_OVERPRESSURE_TIMER,
            "Overpressure Timer",
            "mdi:timer",
            "Set overpressure mode timer in minutes",
        ),
    ]

    if is_v2:
        entities.extend(
            [
                ParmairCO2ThresholdNumber(
                    coordinator, entry, REG_CO2_HOME_THRESHOLD, "CO2 Home Threshold"
                ),
                ParmairCO2ThresholdNumber(
                    coordinator, entry, REG_CO2_BOOST_THRESHOLD, "CO2 Boost Threshold"
                ),
                ParmairTemperatureSetpointNumber(
                    coordinator,
                    entry,
                    REG_COLD_LOWSPEED_TEMP_LIMIT,
                    "Cold Speed Reduction Temp Limit",
                ),
                ParmairTemperatureSetpointNumber(
                    coordinator,
                    entry,
                    REG_AWAY_SUPPLY_TEMP_SETPOINT,
                    "Away Supply Temperature Setpoint",
                ),
                ParmairTemperatureSetpointNumber(
                    coordinator,
                    entry,
                    REG_HEATING_SEASON_AVG_TEMP,
                    "Heating Season 24h Avg Limit",
                ),
                ParmairTemperatureSetpointNumber(
                    coordinator,
                    entry,
                    REG_HEATING_SEASON_MOMENT_TEMP,
                    "Heating Season Outdoor Limit",
                ),
                ParmairTemperatureSetpointNumber(
                    coordinator,
                    entry,
                    REG_SUMMER_SUPPLY_TEMP_MIN,
                    "Summer Supply Temperature Minimum",
                ),
                ParmairTemperatureSetpointNumber(
                    coordinator,
                    entry,
                    REG_SUPPLY_TEMP_MAX,
                    "Supply Temperature Maximum",
                ),
                ParmairTemperatureSetpointNumber(
                    coordinator,
                    entry,
                    REG_BOOST_OUTDOOR_TEMP_LIMIT,
                    "Boost Outdoor Temperature Limit",
                ),
            ]
        )

    # Heat pump module — only when module is installed
    if coordinator.data.get("hp_rad_enable") == 1:
        entities.extend(
            [
                ParmairHeatPumpTempLimitNumber(
                    coordinator, entry, REG_HP_RAD_WINTER_LIMIT, "Heat Pump Winter Limit"
                ),
                ParmairHeatPumpTempLimitNumber(
                    coordinator, entry, REG_HP_RAD_SUMMER_LIMIT, "Heat Pump Summer Limit"
                ),
            ]
        )

    async_add_entities(entities)


class ParmairNumberEntity(CoordinatorEntity[ParmairCoordinator], NumberEntity):
    """Base class for Parmair number entities."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        coordinator: ParmairCoordinator,
        entry: ConfigEntry,
        data_key: str,
        name: str | None = None,
    ) -> None:
        """Initialize the number entity."""
        super().__init__(coordinator)
        self._data_key = data_key
        self._attr_translation_key = data_key
        self._attr_unique_id = f"{entry.entry_id}_{data_key}"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> float | None:
        """Return the current value."""
        return self.coordinator.data.get(self._data_key)

    async def async_set_native_value(self, value: float) -> None:
        """Set new value."""
        try:
            await self.coordinator.async_write_register(self._data_key, value)
            await self.coordinator.async_request_refresh()
        except Exception as ex:
            _LOGGER.error("Failed to set %s to %s: %s", self._data_key, value, ex)
            raise


class ParmairTemperatureSetpointNumber(ParmairNumberEntity):
    """Number entity for temperature setpoints."""

    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_icon = "mdi:thermometer"

    def __init__(
        self,
        coordinator: ParmairCoordinator,
        entry: ConfigEntry,
        data_key: str,
        name: str,
    ) -> None:
        """Initialize temperature setpoint number."""
        super().__init__(coordinator, entry, data_key, name)

        # Set appropriate ranges based on register
        limits: dict[str, tuple[float, float, str]] = {
            REG_EXHAUST_TEMP_SETPOINT: (18.0, 26.0, "mdi:thermometer"),
            REG_SUPPLY_TEMP_SETPOINT: (15.0, 25.0, "mdi:thermometer"),
            REG_SUMMER_MODE_TEMP_LIMIT: (15.0, 30.0, "mdi:thermometer"),
            REG_COLD_LOWSPEED_TEMP_LIMIT: (-25.0, 10.0, "mdi:snowflake-thermometer"),
            REG_AWAY_SUPPLY_TEMP_SETPOINT: (10.0, 28.0, "mdi:thermometer"),
            REG_HEATING_SEASON_AVG_TEMP: (6.0, 50.0, "mdi:thermometer-lines"),
            REG_HEATING_SEASON_MOMENT_TEMP: (-5.0, 50.0, "mdi:thermometer-chevron-down"),
            REG_SUMMER_SUPPLY_TEMP_MIN: (10.0, 25.0, "mdi:thermometer-low"),
            REG_SUPPLY_TEMP_MAX: (10.0, 35.0, "mdi:thermometer-high"),
            REG_BOOST_OUTDOOR_TEMP_LIMIT: (-15.0, 0.0, "mdi:snowflake-off"),
        }
        if data_key in limits:
            min_v, max_v, icon = limits[data_key]
            self._attr_native_min_value = min_v
            self._attr_native_max_value = max_v
            self._attr_native_step = 0.5
            self._attr_icon = icon


class ParmairTimerNumber(ParmairNumberEntity):
    """Number entity for boost/overpressure timers (minutes)."""

    _attr_mode = NumberMode.SLIDER
    _attr_native_min_value = -1
    _attr_native_max_value = 300
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "min"

    def __init__(
        self,
        coordinator: ParmairCoordinator,
        entry: ConfigEntry,
        data_key: str,
        name: str,
        icon: str,
        description: str,
    ) -> None:
        """Initialize timer number."""
        super().__init__(coordinator, entry, data_key, name)
        self._attr_icon = icon


class ParmairCO2ThresholdNumber(ParmairNumberEntity):
    """Number entity for v2.xx CO2 automation threshold setpoints (ppm).

    QE_HOME_S  (1082) — CO2 level at which the unit switches to Home mode.
    QE_BOOST_S (1083) — CO2 level at which the unit activates Boost mode.
    """

    _attr_mode = NumberMode.BOX
    _attr_native_min_value = 100
    _attr_native_max_value = 2000
    _attr_native_step = 10
    _attr_native_unit_of_measurement = CONCENTRATION_PARTS_PER_MILLION
    _attr_icon = "mdi:molecule-co2"


class ParmairHeatPumpTempLimitNumber(ParmairNumberEntity):
    """Number entity for heat pump module temperature limits (°C).

    HP_RAD_WINTER (1092) — outdoor temp below which the heat pump activates in winter.
    HP_RAD_SUMMER (1093) — outdoor temp above which the heat pump activates in summer.
    Only created when HEATPUMP_RADIATOR_ENABLE == 1.
    """

    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_icon = "mdi:heat-pump"

    def __init__(
        self,
        coordinator: ParmairCoordinator,
        entry: ConfigEntry,
        data_key: str,
        name: str,
    ) -> None:
        """Initialize heat pump temperature limit number."""
        super().__init__(coordinator, entry, data_key, name)
        if data_key == REG_HP_RAD_WINTER_LIMIT:
            self._attr_native_min_value = -30.0
            self._attr_native_max_value = 15.0
            self._attr_native_step = 0.5
        else:  # REG_HP_RAD_SUMMER_LIMIT
            self._attr_native_min_value = 0.0
            self._attr_native_max_value = 40.0
            self._attr_native_step = 0.5
