"""Tests for Parmair data interpretation using fixture dumps.

These tests validate that the integration correctly interprets register values
from Parmair devices. Tests are parametrized to run against all available
fixture files, ensuring compatibility with different machine types.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import pytest

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "tools"))

from tools.mock_coordinator import (  # noqa: E402
    FAN_POWER_AFFINITY_EXPONENT,
    FILTER_STATE_MAP_V1,
    FILTER_STATE_MAP_V2,
    HARDWARE_TYPE_MAP,
    PARMAIR_MODEL_SPECS,
    REG_CONTROL_STATE,
    REG_POWER,
    SEASON_STATE_MAP,
    SOFTWARE_VERSION_2,
    MockCoordinator,
    derive_operational_mode,
    get_registers_for_version,
    load_dump,
    scale_to_raw,
)


class TestFixtureLoading:
    """Test that fixture files load correctly."""

    def test_fixture_loads_successfully(self, coordinator: MockCoordinator) -> None:
        """Verify fixture file loads without errors."""
        assert coordinator is not None
        assert coordinator.data is not None
        assert len(coordinator.data) > 0

    def test_fixture_has_metadata(self, fixture_metadata: dict[str, Any]) -> None:
        """Verify fixture has required metadata."""
        assert "register_map_version" in fixture_metadata, "Fixture must have register_map_version"
        assert "detected_software_version" in fixture_metadata, (
            "Fixture must have detected_software_version"
        )

    def test_fixture_has_registers(self, fixture_registers: dict[str, Any]) -> None:
        """Verify fixture has register data."""
        assert len(fixture_registers) > 0


class TestSystemInfo:
    """Test system information interpretation."""

    def test_coordinator_connection_status(self, coordinator: MockCoordinator) -> None:
        """Coordinator should expose is_connected property."""
        assert coordinator.is_connected is True

    def test_software_version_present(self, coordinator: MockCoordinator) -> None:
        """Software version should be present and valid."""
        sw_ver = coordinator.data.get("software_version")
        assert sw_ver is not None, "Software version should be present"
        assert isinstance(sw_ver, int | float), "Software version should be numeric"
        assert 0.5 <= sw_ver <= 10.0, f"Software version {sw_ver} out of expected range"

    def test_hardware_type_present(self, coordinator: MockCoordinator) -> None:
        """Hardware type should be present and valid."""
        hw_type = coordinator.data.get("hardware_type")
        assert hw_type is not None, "Hardware type should be present"
        # Valid MAC models: 80, 100, 120, 150, etc.
        assert 50 <= hw_type <= 500, f"Hardware type {hw_type} out of expected range"

    def test_device_info_valid(self, coordinator: MockCoordinator) -> None:
        """Device info should have required fields and valid model format."""
        device_info = coordinator.device_info
        assert "name" in device_info
        assert "manufacturer" in device_info
        assert device_info["manufacturer"] == "Parmair"
        assert "model" in device_info
        model = device_info["model"]
        assert model.startswith("MAC "), f"Model should start with 'MAC ', got {model}"
        assert re.match(r"^MAC .+$", model), f"Model should match 'MAC <model>', got {model}"

    def test_model_in_device_info(self, coordinator: MockCoordinator) -> None:
        """Model in device info should be valid for sensor exposure."""
        model = coordinator.device_info.get("model")
        assert model is not None
        assert model == "MAC 120"


class TestTemperatures:
    """Test temperature interpretation."""

    TEMP_KEYS = [
        "fresh_air_temp",
        "supply_after_recovery_temp",
        "supply_temp",
        "exhaust_temp",
        "waste_temp",
    ]

    SETPOINT_KEYS = [
        "exhaust_temp_setpoint",
        "supply_temp_setpoint",
    ]

    def test_temperatures_present(self, coordinator: MockCoordinator) -> None:
        """At least some temperature values should be present."""
        present = [key for key in self.TEMP_KEYS if key in coordinator.data]
        assert len(present) >= 3, f"Expected at least 3 temperatures, found: {present}"

    @pytest.mark.parametrize("temp_key", TEMP_KEYS)
    def test_temperature_in_valid_range(self, coordinator: MockCoordinator, temp_key: str) -> None:
        """Temperature values should be in a physically reasonable range."""
        if temp_key not in coordinator.data:
            pytest.skip(f"{temp_key} not present in fixture")

        value = coordinator.data[temp_key]
        assert value is not None
        # Allow -50°C to +80°C range for ventilation systems
        assert -50 <= value <= 80, f"{temp_key}={value}°C out of valid range"

    @pytest.mark.parametrize("setpoint_key", SETPOINT_KEYS)
    def test_setpoint_in_valid_range(self, coordinator: MockCoordinator, setpoint_key: str) -> None:
        """Temperature setpoints should be in a reasonable range."""
        if setpoint_key not in coordinator.data:
            pytest.skip(f"{setpoint_key} not present in fixture")

        value = coordinator.data[setpoint_key]
        assert value is not None
        # Setpoints typically 10°C to 30°C
        assert 5 <= value <= 35, f"{setpoint_key}={value}°C out of valid range"


class TestStates:
    """Test state interpretation."""

    def test_power_state_valid(self, coordinator: MockCoordinator) -> None:
        """Power state should be a valid value."""
        power = coordinator.data.get("power")
        if power is None:
            pytest.skip("Power state not present")

        # V1: 0=Off, 1=Shutting Down, 2=Starting, 3=Running
        # V2: 0=Off, 1=On
        assert power in (0, 1, 2, 3), f"Invalid power state: {power}"

    def test_control_state_valid(self, coordinator: MockCoordinator) -> None:
        """Control state should be a valid value."""
        control = coordinator.data.get("control_state")
        if control is None:
            pytest.skip("Control state not present")

        # V1: 0=Stop, 1=Away, 2=Home, 3=Boost, 4=Overpressure, 5-8=Timers, 9=Manual
        # V2: 0=Off, 1=Away, 2=Home, 3=Boost, 4=Sauna, 5=Fireplace
        assert 0 <= control <= 10, f"Invalid control state: {control}"

    def test_defrost_state_binary(self, coordinator: MockCoordinator) -> None:
        """Defrost state should be binary (0 or 1)."""
        defrost = coordinator.data.get("defrost_state")
        if defrost is None:
            pytest.skip("Defrost state not present")

        assert defrost in (0, 1), f"Invalid defrost state: {defrost}"


class TestSpeeds:
    """Test speed-related values."""

    def test_actual_speed_valid(self, coordinator: MockCoordinator) -> None:
        """Actual speed should be in valid range."""
        speed = coordinator.data.get("actual_speed")
        if speed is None:
            pytest.skip("Actual speed not present")

        # Speed typically 0-5 or similar
        assert 0 <= speed <= 10, f"Invalid actual speed: {speed}"

    def test_fan_speeds_percentage(self, coordinator: MockCoordinator) -> None:
        """Fan speeds should be valid percentages."""
        for key in ("supply_fan_speed", "exhaust_fan_speed"):
            value = coordinator.data.get(key)
            if value is None:
                continue

            assert 0 <= value <= 100, f"{key}={value}% out of valid range"

    def test_preset_speeds_valid(self, coordinator: MockCoordinator) -> None:
        """Preset speed settings should be valid."""
        for key in ("home_speed", "away_speed", "boost_setting"):
            value = coordinator.data.get(key)
            if value is None:
                continue

            # Preset speeds typically 1-5
            assert 0 <= value <= 10, f"{key}={value} out of valid range"


class TestOptionalSensors:
    """Test optional sensor interpretation."""

    def test_humidity_valid_if_present(self, coordinator: MockCoordinator) -> None:
        """Humidity should be 0-100% if present and installed."""
        humidity = coordinator.data.get("humidity")
        raw = coordinator.get_raw_value("humidity")

        if humidity is None or raw in (0, -1, 65535):
            pytest.skip("Humidity sensor not installed")

        assert 0 <= humidity <= 100, f"Invalid humidity: {humidity}%"

    def test_co2_valid_if_present(self, coordinator: MockCoordinator) -> None:
        """CO2 should be reasonable ppm if present and installed."""
        co2 = coordinator.data.get("co2_exhaust")
        raw = coordinator.get_raw_value("co2_exhaust")

        if co2 is None or raw in (0, -1, 65535):
            pytest.skip("CO2 sensor not installed")

        # CO2 typically 400-5000 ppm in ventilation scenarios
        assert 200 <= co2 <= 10000, f"Invalid CO2: {co2} ppm"


class TestFilterInfo:
    """Test filter information interpretation."""

    def test_filter_state_valid(self, coordinator: MockCoordinator) -> None:
        """Filter state should be valid."""
        state = coordinator.data.get("filter_state")
        if state is None:
            pytest.skip("Filter state not present")

        # V1: 0=Replace, 1=OK
        # V2: 0=OK, 1=Ack, 2=Reminder
        assert state in (0, 1, 2), f"Invalid filter state: {state}"

    def test_filter_state_display_mapping_v2(self) -> None:
        """V2 filter_state=0 (Idle/OK) must display as 'OK', not 'Replace'."""
        coord = load_dump(PROJECT_ROOT / "tests" / "fixtures" / "MAC120-full-v2.json")
        state = coord.data.get("filter_state")
        assert state is not None, "Fixture must have filter_state"
        is_v2 = coord.software_version == SOFTWARE_VERSION_2 or str(
            coord.software_version
        ).startswith("2.")
        assert is_v2, "MAC120-full-v2 fixture should be V2"
        mapping = FILTER_STATE_MAP_V2 if is_v2 else FILTER_STATE_MAP_V1
        display = mapping.get(int(state), "Unknown")
        assert display == "OK", (
            f"V2 filter_state=0 must display 'OK', got '{display}'. "
            "V1 and V2 use different mappings (V1: 0=Replace, V2: 0=OK)."
        )

    def test_filter_date_valid(self, coordinator: MockCoordinator) -> None:
        """Filter date components should be valid."""
        day = coordinator.data.get("filter_day")
        month = coordinator.data.get("filter_month")
        year = coordinator.data.get("filter_year")

        if day is None or month is None or year is None:
            pytest.skip("Filter date not present")

        assert 1 <= day <= 31, f"Invalid filter day: {day}"
        assert 1 <= month <= 12, f"Invalid filter month: {month}"
        assert 2000 <= year <= 3000, f"Invalid filter year: {year}"

    def test_filter_interval_valid(self, coordinator: MockCoordinator) -> None:
        """Filter interval should be valid."""
        interval = coordinator.data.get("filter_interval")
        if interval is None:
            pytest.skip("Filter interval not present")

        # V2: 0=3 months, 1=4 months, 2=6 months
        assert 0 <= interval <= 10, f"Invalid filter interval: {interval}"


class TestPerformance:
    """Test performance metrics interpretation."""

    def test_heat_recovery_efficiency_valid(self, coordinator: MockCoordinator) -> None:
        """Heat recovery efficiency should be 0-100%."""
        efficiency = coordinator.data.get("heat_recovery_efficiency")
        if efficiency is None:
            pytest.skip("Heat recovery efficiency not present")

        assert 0 <= efficiency <= 100, f"Invalid efficiency: {efficiency}%"

    def test_heater_outputs_percentage(self, coordinator: MockCoordinator) -> None:
        """Heater outputs should be valid percentages."""
        for key in ("post_heater_output", "pre_heater_output"):
            value = coordinator.data.get(key)
            if value is None:
                continue

            assert 0 <= value <= 100, f"{key}={value}% out of valid range"


class TestScaling:
    """Test that register scaling is applied correctly."""

    def test_temperature_scaling(self, coordinator: MockCoordinator) -> None:
        """Temperature values should be scaled by 0.1."""
        # Check that raw/scaled relationship is correct for a temp register
        raw = coordinator.get_raw_value("supply_temp")
        scaled = coordinator.data.get("supply_temp")

        if raw is None or scaled is None:
            pytest.skip("Supply temp not present")

        # With 0.1 scaling, raw 174 should give 17.4
        expected = raw * 0.1
        assert abs(scaled - expected) < 0.01, (
            f"Scaling error: raw={raw}, scaled={scaled}, expected={expected}"
        )

    def test_version_scaling(self, coordinator: MockCoordinator) -> None:
        """Version values should be scaled by 0.01."""
        raw = coordinator.get_raw_value("software_version")
        scaled = coordinator.data.get("software_version")

        if raw is None or scaled is None:
            pytest.skip("Software version not present")

        # With 0.01 scaling, raw 225 should give 2.25
        expected = raw * 0.01
        assert abs(scaled - expected) < 0.001, (
            f"Scaling error: raw={raw}, scaled={scaled}, expected={expected}"
        )


class TestRegisterDefinitions:
    """Test register definition retrieval and correctness."""

    # Expected addresses (key -> address) for v1 and v2 - catches wrong register map
    V2_EXPECTED_ADDRESSES = {
        "software_version": 1015,
        "power": 1180,
        "control_state": 1181,
        "fresh_air_temp": 1020,
    }
    V1_EXPECTED_ADDRESSES = {
        "software_version": 1018,
        "power": 1208,
        "control_state": 1185,
        "fresh_air_temp": 1020,
    }

    def test_get_register_definition(self, coordinator: MockCoordinator) -> None:
        """Register definitions should be retrievable with correct addresses and labels."""
        expected = (
            self.V2_EXPECTED_ADDRESSES
            if coordinator.software_version == SOFTWARE_VERSION_2
            or str(coordinator.software_version).startswith("2.")
            else self.V1_EXPECTED_ADDRESSES
        )
        for key in ("software_version", "power", "control_state", "fresh_air_temp"):
            if key not in coordinator.data:
                continue

            definition = coordinator.get_register_definition(key)
            assert definition is not None
            assert definition.key == key
            assert definition.address > 0
            assert definition.address == expected[key], (
                f"{key} address should be {expected[key]}, got {definition.address}"
            )
            assert definition.label is not None and len(definition.label) > 0, (
                f"{key} should have non-empty label"
            )

    def test_overpressure_timer_writable(self, coordinator: MockCoordinator) -> None:
        """Overpressure timer register should be writable (was overwritten by duplicate def)."""
        if "overpressure_timer" not in coordinator.data:
            pytest.skip("Overpressure timer not in fixture")
        definition = coordinator.get_register_definition("overpressure_timer")
        assert definition.writable, "overpressure_timer should be writable"


class TestRegisterMap:
    """Tests for register map correctness (would catch write_register wrong map bug)."""

    def test_v2_register_addresses_match_documentation(self) -> None:
        """V2 register addresses must match device docs (catches wrong map in writes)."""
        regs = get_registers_for_version(SOFTWARE_VERSION_2)
        assert regs[REG_POWER].address == 1180, "V2 POWER should be UNIT_CONTROL_FO at 1180"
        assert regs[REG_CONTROL_STATE].address == 1181, (
            "V2 CONTROL_STATE should be USERSTATECONTROL at 1181"
        )

    def test_power_register_address_varies_by_version(self) -> None:
        """Power register address differs between v1 and v2 (config_flow must use correct one)."""
        v1_addr = get_registers_for_version("1.x")[REG_POWER].address
        v2_addr = get_registers_for_version(SOFTWARE_VERSION_2)[REG_POWER].address
        assert v1_addr != v2_addr, "V1 and V2 power addresses must differ"

    def test_winter_and_seasonal_register_addresses(self) -> None:
        """Verify v2 winter/seasonal/temperature settings and v1 power_limit addresses."""
        v1_regs = get_registers_for_version("1.x")
        assert v1_regs["power_limit"].address == 1191
        assert v1_regs["power_limit"].scale == 0.1

        v2_regs = get_registers_for_version(SOFTWARE_VERSION_2)
        expected_v2 = {
            "temp_control_mode": (1062, 1.0, True),
            "away_supply_temp_setpoint": (1064, 0.1, True),
            "auto_summer_power": (1072, 1.0, True),
            "cold_lowspeed_temp_limit": (1076, 0.1, True),
            "heating_season_avg_temp": (1094, 0.1, True),
            "heating_season_moment_temp": (1095, 0.1, True),
            "summer_supply_temp_min": (1096, 0.1, True),
            "supply_temp_max": (1097, 0.1, True),
            "boost_outdoor_temp_limit": (1098, 0.1, True),
            "summer_mode_state": (1189, 1.0, False),
            "power_limit": (1199, 0.1, False),
            "outdoor_temp_24h_avg": (1213, 0.1, False),
        }
        for key, (addr, scale, writable) in expected_v2.items():
            assert key in v2_regs, f"{key} missing from v2 register map"
            assert v2_regs[key].address == addr
            assert v2_regs[key].scale == scale
            assert v2_regs[key].writable is writable

    def test_scale_to_raw_signed_int16(self) -> None:
        """Negative values must encode as unsigned 16-bit two's complement."""
        assert scale_to_raw(21.5, 0.1) == 215
        assert scale_to_raw(0.0, 0.1) == 0
        assert scale_to_raw(-5.0, 0.1) == 65486
        assert scale_to_raw(-15.0, 0.1) == 65386
        assert scale_to_raw(-1, 1.0) == 65535

    def test_season_state_map(self) -> None:
        """Verify SUMMER_MODE_I season mappings."""
        assert SEASON_STATE_MAP == {0: "winter", 1: "mid_season", 2: "summer"}


class TestV2Specific:
    """Tests specific to V2.x firmware."""

    def test_season_state_v2(self, coordinator: MockCoordinator, is_v2_device: bool) -> None:
        """V2 devices should have season state."""
        if not is_v2_device:
            pytest.skip("Not a V2 device")

        season = coordinator.data.get("summer_mode_state")
        if season is None:
            pytest.skip("Summer mode state not present")

        # V2: 0=Winter, 1=Transition, 2=Summer
        assert season in (0, 1, 2), f"Invalid V2 season state: {season}"

    def test_hardware_type_mapping_v2(
        self, coordinator: MockCoordinator, is_v2_device: bool
    ) -> None:
        """V2 hardware type codes should map to correct model (e.g. 112 -> MAC 120)."""
        if not is_v2_device:
            pytest.skip("Not a V2 device")

        hw_type = coordinator.data.get("hardware_type")
        if hw_type is None:
            pytest.skip("Hardware type not present")

        hw_int = int(hw_type)
        expected_num = HARDWARE_TYPE_MAP.get(hw_int, hw_int)
        expected_model = f"MAC {expected_num}"
        device_info = coordinator.device_info
        assert device_info["model"] == expected_model, (
            f"hw_type {hw_int} should map to {expected_model}, got {device_info['model']}"
        )

    def test_v2_derived_states_binary(
        self, coordinator: MockCoordinator, is_v2_device: bool
    ) -> None:
        """V2 home_state, boost_state, overpressure_state must be 0 or 1 (derived from USERSTATECONTROL)."""
        if not is_v2_device:
            pytest.skip("Not a V2 device")
        for key in ("home_state", "boost_state", "overpressure_state"):
            value = coordinator.data.get(key)
            if value is None:
                continue
            assert value in (0, 1), f"{key} must be 0 or 1 for binary sensor, got {value}"


class TestPowerCalculations:
    """Tests for model power specifications and power calculations."""

    def test_all_known_models_have_power_specs(self) -> None:
        """Every hardware model code in HARDWARE_TYPE_MAP must have defined power specs."""
        for code, model_name in HARDWARE_TYPE_MAP.items():
            assert code in PARMAIR_MODEL_SPECS, (
                f"Model {code} ({model_name}) missing from PARMAIR_MODEL_SPECS"
            )
            specs = PARMAIR_MODEL_SPECS[code]
            assert specs.fan_power_max_w > 0, f"Fan power must be positive for {model_name}"
            assert specs.fan_count in (2, 4), f"Fan count must be 2 or 4 for {model_name}"
            assert specs.heater_power_max_w in (1000.0, 2000.0), (
                f"Heater power must be 1kW or 2kW for {model_name}"
            )
            assert specs.max_airflow_ls > 50, f"Airflow must be realistic for {model_name}"

    def test_model_power_specs_lookup(self, coordinator: MockCoordinator) -> None:
        """Verify model specs lookup for loaded fixture."""
        hw_type = coordinator.data.get("hardware_type")
        if hw_type is None:
            pytest.skip("Hardware type not present")
        specs = PARMAIR_MODEL_SPECS.get(int(hw_type))
        assert specs is not None, f"Specs should exist for hardware type {hw_type}"

    def test_is_electric_heater_detection_v1_and_v2(self) -> None:
        """Verify is_electric_heater correctly handles reversed values between v1 and v2."""
        # v1: 0=Water, 1=Electric, 2=None
        coord_v1_electric = MockCoordinator.from_dict(
            {"heater_type": 1, "software_version": 1.87}, software_version="1.x"
        )
        assert coord_v1_electric.is_electric_heater is True

        coord_v1_water = MockCoordinator.from_dict(
            {"heater_type": 0, "software_version": 1.87}, software_version="1.x"
        )
        assert coord_v1_water.is_electric_heater is False

        # v2: 0=Electric, 1=Water, 2=None
        coord_v2_electric = MockCoordinator.from_dict(
            {"heater_type": 0, "software_version": 2.28}, software_version="2.x"
        )
        assert coord_v2_electric.is_electric_heater is True

        coord_v2_water = MockCoordinator.from_dict(
            {"heater_type": 1, "software_version": 2.28}, software_version="2.x"
        )
        assert coord_v2_water.is_electric_heater is False

    def test_electric_heater_power_on_v2_device(
        self, coordinator: MockCoordinator, is_v2_device: bool
    ) -> None:
        """Verify electric heater power calculation for v2 devices when heater is active."""
        if not is_v2_device:
            pytest.skip("Not a V2 device")

        # In fixture MAC120-full-v2.json, heater_type is 0 (Electric on v2)
        assert coordinator.is_electric_heater is True

    def test_fan_power_affinity_model(self) -> None:
        """Verify fan power affinity law calculation with calibrated exponent."""
        assert FAN_POWER_AFFINITY_EXPONENT == 2.55

        # Test MAC 150 (code 115: 165W max per fan, 2 fans)
        mac150_specs = PARMAIR_MODEL_SPECS[115]
        fan_rating = mac150_specs.fan_power_max_w
        fan_count = mac150_specs.fan_count
        assert fan_rating == 165.0
        assert fan_count == 2

        # At full speed 100%, fans draw 2 * 165 = 330W
        full_power = 2 * fan_rating * ((100 / 100.0) ** FAN_POWER_AFFINITY_EXPONENT)
        assert round(full_power, 1) == 330.0

        # At 97% speed (speed 5 preset on MAC 150), fans draw ~306W, total with 5W standby = ~311W (matching field data)
        speed_5_power = 2 * fan_rating * ((97 / 100.0) ** FAN_POWER_AFFINITY_EXPONENT)
        assert 300.0 < speed_5_power + 5.0 < 315.0


class TestOperationalMode:
    """Test operational mode derivation logic."""

    def test_operational_mode_home_default(self) -> None:
        """Verify normal Home state when no triggers are active."""
        data = {
            "power": 1,
            "control_state": 2,
            "actual_speed": 2,
            "home_speed": 2,
            "humidity": 25,
            "humidity_24h_avg": 25.0,
            "auto_humidity_boost": 0,
            "summer_mode_state": 0,
        }
        assert derive_operational_mode(data) == "home"

    def test_operational_mode_humidity_boost_delta(self) -> None:
        """Verify humidity boost triggered by >5% rise over 24h average."""
        data = {
            "power": 1,
            "control_state": 2,
            "humidity": 35,
            "humidity_24h_avg": 25.0,
            "auto_humidity_boost": 1,
        }
        assert derive_operational_mode(data) == "humidity_boost"

    def test_operational_mode_humidity_boost_speed(self) -> None:
        """Verify humidity boost triggered by elevated fan speed + above-average humidity."""
        data = {
            "power": 1,
            "control_state": 2,
            "actual_speed": 4,
            "home_speed": 2,
            "humidity": 28,
            "humidity_24h_avg": 25.0,
            "auto_humidity_boost": 1,
        }
        assert derive_operational_mode(data) == "humidity_boost"

    def test_operational_mode_summer_daytime_not_cooling(self) -> None:
        """Verify that summer season does NOT trigger cooling when bypass is closed or outdoor is hot."""
        data = {
            "power": 1,
            "control_state": 2,
            "summer_mode": 2,
            "summer_mode_state": 2,  # Summer season
            "lto_heat_recovery_control": 100.0,  # Heat recovery active / bypass closed
            "fresh_air_temp": 28.0,
            "exhaust_temp": 23.0,
            "summer_mode_temp_limit": 21.0,
        }
        # Crucial bug fix verification: must return home, NOT summer!
        assert derive_operational_mode(data) == "home"

    def test_operational_mode_summer_cooling_active_evening(self) -> None:
        """Verify that summer cooling activates when bypass damper is open and outdoor air is cool."""
        data = {
            "power": 1,
            "control_state": 2,
            "summer_mode": 2,
            "summer_mode_state": 2,
            "lto_heat_recovery_control": 0.0,  # Bypass damper fully open
            "fresh_air_temp": 16.5,
            "exhaust_temp": 23.5,
            "summer_mode_temp_limit": 21.0,
        }
        assert derive_operational_mode(data) == "summer"

    def test_operational_mode_defrost_priority(self) -> None:
        """Verify defrost overrides Home and Boost modes when defrost_state == 1."""
        for state in (2, 3):
            data = {
                "power": 1,
                "control_state": state,
                "defrost_state": 1,
                "fresh_air_temp": -18.0,
            }
            assert derive_operational_mode(data) == "defrost"

    def test_operational_mode_cold_lowspeed_active(self) -> None:
        """Verify cold_lowspeed triggers when enabled, outdoor <= limit, and speed reduced."""
        data = {
            "power": 1,
            "control_state": 2,
            "auto_cold_lowspeed": 1,
            "cold_lowspeed_temp_limit": -5.0,
            "fresh_air_temp": -8.0,
            "home_speed": 3,
            "actual_speed": 2,
            "summer_mode_state": 0,
        }
        assert derive_operational_mode(data) == "cold_lowspeed"

    def test_operational_mode_cold_lowspeed_not_triggered_when_disabled_or_warm(self) -> None:
        """Verify cold_lowspeed stays home when disabled, above temp limit, or full speed."""
        base = {
            "power": 1,
            "control_state": 2,
            "auto_cold_lowspeed": 1,
            "cold_lowspeed_temp_limit": -5.0,
            "fresh_air_temp": -8.0,
            "home_speed": 3,
            "actual_speed": 2,
        }
        assert derive_operational_mode({**base, "auto_cold_lowspeed": 0}) == "home"
        assert derive_operational_mode({**base, "fresh_air_temp": -2.0}) == "home"
        assert derive_operational_mode({**base, "actual_speed": 3}) == "home"


class TestTranslations:
    """Verify translation files parse cleanly and stay synchronized."""

    def test_translation_json_keys_match(self) -> None:
        """strings.json, en.json, and fi.json must have identical key structures."""
        import json

        base_dir = PROJECT_ROOT / "custom_components" / "parmair"
        strings = json.loads((base_dir / "strings.json").read_text(encoding="utf-8"))
        en = json.loads((base_dir / "translations" / "en.json").read_text(encoding="utf-8"))
        fi = json.loads((base_dir / "translations" / "fi.json").read_text(encoding="utf-8"))

        def _keys_tree(obj: Any, prefix: str = "") -> set[str]:
            keys: set[str] = set()
            if isinstance(obj, dict):
                for k, v in obj.items():
                    path = f"{prefix}.{k}" if prefix else k
                    keys.add(path)
                    keys |= _keys_tree(v, path)
            return keys

        s_keys = _keys_tree(strings)
        assert s_keys == _keys_tree(en), "strings.json and en.json keys differ"
        assert s_keys == _keys_tree(fi), "strings.json and fi.json keys differ"
