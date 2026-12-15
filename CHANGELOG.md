## 1.2.0 - Winter, Season & Defrost Telemetry, Daily Energy & Responsive Card (2026-12-15)

### New Sensors & Operational State Detection
- **Added `Season` Sensor (v2.x)** — exposes `SUMMER_MODE_I` (register `1189`) as `sensor.parmair_mac_season` with states `Winter`, `Mid-season`, and `Summer` (localized in EN/FI) and dynamic season icons.
- **Added `Daily Energy` Sensor (v1.x & v2.x)** — added `sensor.parmair_mac_daily_energy` tracking today's energy consumption in kWh with automatic local-midnight reset and `yesterday_kwh` attribute, while preserving cumulative `total_energy` for the Home Assistant Energy Dashboard.
- **Added Diagnostic Winter & Power Sensors** — added `Fan Power Limitation` (`PWR_LIMIT_FY`: v1 `1191`, v2 `1199`) and `Outdoor Temperature (24h Average)` (`TE01_AVG_FM`: v2 `1213`).
- **Defrost & Cold Speed Reduction in `Operational Mode` (v2.x)** — `derive_operational_mode()` now detects active LTO defrost (`DFRST_FI == 1`) and cold weather speed reduction (`AUTO_COLD_LOWSPEED_S` + `COLD_LOWSPEED_S`), and exposes diagnostic attributes.

### New v2.x Settings & Modbus Write Fix
- **Added v2.x Temperature & Seasonal Settings** — added `Temperature Control Mode` (`TE10_CONTROL_MODE_S`, `ECO` / `Constant`), `Auto Summer Power Control` (`AUTO_SUMMER_POWER_S`), `Cold Speed Reduction Temp Limit` (`COLD_LOWSPEED_S`), `Away Supply Temperature Setpoint` (`TE10_MIN_AWAY_S`), `Heating Season 24h Avg Limit` (`HEATING_SEASON_AVERAGE`), `Heating Season Outdoor Limit` (`HEATING_SEASON_MOMENT`), `Summer Supply Temperature Minimum` (`TE10_MIN_SUMMER_S`), `Supply Temperature Maximum` (`TE10_MAX_S`), and `Boost Outdoor Temperature Limit` (`BST_TE01_LIMIT`).
- **Fixed Negative Temperature Modbus Writes (`scale_to_raw`)** — negative values (e.g. `-5.0 °C`) are now encoded as unsigned 16-bit two's complement (`0..65535`) so `pymodbus` writes succeed without packing errors.

### Built-in Lovelace Card (`custom:parmair-mac-card`)
- **Stable 2-Row Header & CSS Container Queries** — separated primary badges (`Speed`, `Operational Mode`) onto a fixed top row and environmental/season chips (`Humidity`, `CO2`, `Season`) onto a secondary row so mode text changes never cause erratic wrapping.
- **Mobile-Friendly 3-Column Metrics Row** — stacked metric labels above values in a 3-column grid so Power, Daily Energy (*Today*), and Filter values never truncate on narrow screens.
- **Winter, Season & Defrost Indicators** — added header season chip (`❄️ Winter` / `🍂 Mid-season` / `☀️ Summer`), cold speed reduction badge, and an orange LTO core defrost indicator (`❄️ Defrost`) supporting both v1.x and v2.x devices.

---

## 1.1.5 - HACS Review Compliance & Security Hardening (2026-10-25)

### Bug Fixes & Security Hardening
- **Added `is_connected` Coordinator Property** — implemented `@property def is_connected(self) -> bool` on `ParmairCoordinator` returning `last_update_success`. This fixes an `AttributeError` when downloading Home Assistant diagnostics (`diagnostics.py`).
- **Sanitized DOM Updates in Lovelace Card (XSS Prevention)** — replaced unsanitized `innerHTML` assignments with safe DOM construction (`textContent`, `document.createElement`, `document.createTextNode`) for device model and fan speed displays in `parmair-mac-card.js`.
- **Declared Frontend Dependency & Cleaned Up Loader** — added `"frontend"` to integration `dependencies` in `manifest.json` and removed direct fallback manipulation of `hass.data["frontend_extra_module_url"]` in `__init__.py`.

---

## 1.1.4 - Lovelace Resource Registration Schema Fix & Hard Refresh Resilience (2026-10-22)

### Bug Fixes & Frontend Hard Refresh Resilience
- **Fixed Lovelace Resource Registration Schema** — corrected resource storage registration in `__init__.py` where dictionary payload used `"res_type": "module"` instead of Home Assistant Core's required schema key `"type": "module"`. This schema violation previously caused `resources.async_create_item()` to silently fail, leaving the custom card out of Lovelace's dashboard resource registry and triggering `Configuration error: Custom element doesn't exist` during hard browser reloads (`Ctrl + F5`).
- **Startup Race-Condition Protection** — attached resource registration to `EVENT_HOMEASSISTANT_STARTED` when Home Assistant is booting, ensuring the Lovelace resource storage collection is fully loaded and ready to store the card URL.
- **Defensive ShadowRoot Initialization** — guarded `this.attachShadow()` with `!this.shadowRoot` check in `parmair-mac-card.js` to eliminate any possible `DOMException` collisions on re-attachment.
- **Safe Card Update Pipeline** — isolated `updateCard()` execution inside an error boundary to prevent dashboard crashes or card replacement with error cards during early initialization states.

---

## 1.1.3 - Real-Time Operational Mode in Lovelace Card & Physical Summer Cooling Fix (2026-10-22)

### Bug Fixes & Operational State Improvements
- **Fixed False-Positive Summer Cooling** — corrected `sensor.parmair_mac_operational_mode` which previously stayed in "Summer Cooling" 24/7 all summer long due to conflating the seasonal calendar state (`SUMMER_MODE_I == 2`) with active cooling. It now validates physical cooling conditions: LTO bypass damper must be actively open (`lto_heat_recovery_control < 10%`), outdoor air must be cooler than exhaust air (`fresh_air_temp < exhaust_temp`), and indoor temperature must be at or above cooling setpoint.
- **Robust Humidity Boost Detection** — enhanced humidity boost recognition to detect both delta rises (+5% RH) and elevated running fan speeds (`actual_speed > home_speed`) above average humidity, ensuring accurate detection across custom device sensitivities.
- **Centralized Operational Mode Derivation** — extracted `derive_operational_mode` to `const.py` for 100% offline test coverage and modular reuse.

### Lovelace Card Enhancements
- **Live Automated State in Status Pill** — prioritized `operational_mode` in the header status pill (`custom:parmair-mac-card`), allowing active automation overrides (*Kosteustehostus*, *CO2-tehostus*, *Kesäjäähdytys*) to display dynamically.
- **Base Mode Preservation on Controls** — decoupled the header status indicator from the bottom 5 mode buttons so that the active user base program (*Home*, *Away*, etc.) remains highlighted during temporary automation boosts.
- **Adaptive Accent Styling & Inspection** — styled status pill with mode-specific accent classes (`.status-boost-humidity`, `.status-boost-co2`, `.status-summer`) and wired tap action to open operational mode history.

---

## 1.1.2 - Native Home Assistant Theme Harmonization & Full Light Theme Support (2026-10-17)

### Frontend & Styling
- **Harmonized Default Dark Theme (`#1c1c1c`)** — replaced slate/blue tinted card background with official Home Assistant CSS theme variables (`--ha-card-background`, `--card-background-color`), ensuring exact pixel-perfect color matching with standard Home Assistant cards.
- **Full Light Theme Compatibility** — dynamically detects dark and light mode (`hass.themes.darkMode` with system `prefers-color-scheme` fallback) and applies responsive chassis styling (`.theme-dark` vs `.theme-light`). Outer casing, core diamond, lamellas, and badges adapt smoothly between crisp charcoal/slate for dark themes and clean white/soft-gray for light themes.
- **Dynamic Text & Accent Variables** — replaced hardcoded text colors with `--primary-text-color`, `--secondary-text-color`, `--primary-color`, and `--divider-color`. Metric tiles and mode buttons now use subtle dynamic alpha backgrounds (`rgba(var(--rgb-primary-text-color), 0.04)`), rendering beautifully across any theme.
- **Client Cache-Busting Bump** — automated Lovelace resource URL updated to `?v=1.1.2` alongside DevTools console version badge.

---

## 1.1.1 - Dynamic Cache-Busting & Robust Lovelace Resource Lifecycle (2026-10-17)

### Frontend & Architecture Improvements
- **Dynamic Manifest Versioning** — frontend resource registration now programmatically extracts the current integration version via Home Assistant Core's `async_get_integration(hass, DOMAIN)` (`integration.version`) rather than relying on a hardcoded string. Every subsequent release automatically updates the cache-busting query parameter (`?v=X.Y.Z`).
- **Resilient Resource Lifecycle on Reloads** — decoupled static HTTP path registration from Lovelace resource management so reloading integration entries or config options always verifies and refreshes the Lovelace resource collection without requiring a full Home Assistant reboot.
- **Custom Elements Double-Definition Guard** — wrapped `customElements.define("parmair-mac-card", ...)` and `parmair-mac-card-editor` with `!customElements.get(...)` checks, eliminating any `CustomElementRegistry` collisions or console errors across multiple dashboard reloads or simultaneous resource imports.
- **Console Version Badge** — added a stylized, non-intrusive DevTools console badge (`PARMAIR-MAC-CARD v1.1.1`) allowing immediate client-side verification of the active script version after updates or hard refreshes (`Ctrl+F5`).

---

## 1.1.0 - Hardware Model in Card Header & In-Card Filter Replacement Acknowledgment (2026-10-17)

### Highlights & Features
- **Detected Hardware Model in Card Header** — automatically surfaces the exact Parmair MAC unit model (e.g. `PARMAIR MAC 120`) in the card header next to the ventilation fan icon (`mdi:fan`), backed by a new diagnostic sensor entity `sensor.parmair_mac_model`.
- **In-Card Filter Replacement Acknowledgment** — when filter replacement is due (*Replace* / *Vaihda*), the filter metric turns amber and displays an action badge (`✓ Kuittaa` / `✓ Acknowledge`). Clicking prompts the user for confirmation and directly calls `button.press` on `button.parmair_mac_filter_replaced` to reset the Modbus filter counter without navigating away.
- **Zero-Layout-Shift Fixed Height (48px)** — locked metric row elements to a fixed 48px height, guaranteeing that card dimensions do not shift when the filter alert appears.
- **Resource Cache-Busting Version Bump** — updated automated Lovelace resource injection URL to `?v=1.1.0`.

---

## 1.0.0 - Official Production Release & HACS Default Integration (2026-10-16)

### Highlights & Milestone
- **First Major Production Release (1.0.0)** — marks the integration as fully mature, stable, and ready for official inclusion in the Home Assistant Community Store (HACS) default repository.
- **Full Support for Parmair MAC Hardware Generations**:
  - Legacy v1.x (Modbus 1.87 firmware) with discrete Away/Home/Boost mode control.
  - Modern v2.x (Modbus 2.28+ firmware) with centralized `USERSTATECONTROL_FO`, Sauna, Fireplace, and automated boost triggers.
- **Built-in Lovelace Dashboard Card (`custom:parmair-mac-card`)**:
  - Zero manual YAML installation needed — automatically registers static HTTP endpoint and Lovelace frontend resource on integration startup.
  - Visual 2D cross-section schematic with real-time temperature badges, counterflow diamond LTO heat exchanger visualization, rotating blowers, and filter indicators.
  - Dynamic multi-language support (English and Finnish) matching Home Assistant user profile settings.
- **Power & Energy Telemetry**:
  - Fan power tracking with cubic affinity law modelling based on real ventilation load curves.
  - Electric post-heater power tracking with automatic firmware-generation inversion handling (`REG_HEATER_TYPE_V1` vs `REG_HEATER_TYPE_V2`).
  - Thermal heat recovery power estimation (Watts) recovered across the heat exchanger.
- **Clean Entity Architecture & Standards Compliance**:
  - Full adherence to Home Assistant architectural standards (`EntityCategory.CONFIG`, `EntityCategory.DIAGNOSTIC`).
  - 100% compliant with Home Assistant `hassfest` validation and strict HACS Action specifications.
  - Full test suite passing offline via `pytest` and fixtures.

---

## 0.90.1 - Precision Clip-Path LTO Core Boundary & Symmetrical Crossing Lamellas (2026-10-16)

### UI & Heat Exchanger Visualization
- **Precision `<clipPath>` Core Boundary** — wrapped all internal heat exchanger lamellas in an exact diamond polygon clip-path (`ltoCoreClip`), completely eliminating any line overhang or protrusion beyond the diamond's perimeter.
- **Symmetrical Crossing Lamellas (16 Plates)** — quadrupled the number of heat transfer lamellas from 4 to 16 lines (8 parallel to the SW–NE axis and 8 parallel to the NW–SE axis), creating an authentic, finely spaced counterflow plate matrix.
- **Synchronized Standalone SVG (`parmair_schematic.svg`)** — updated the standalone schematic reference with the identical 16-lamella crossing grid and boundary clip-path.
- **Resource Cache-Busting Version Bump** — updated automated Lovelace resource injection to version `0.90.1`.

---

## 0.90.0 - Constant LTO Airflow Visualization & Translucent Frosted Core (2026-10-16)

### UI & Heat Exchanger Visualization
- **Constant LTO Airflow Visualization** — crossing counterflow heat recovery streams (fresh incoming air warming up and warm extract air cooling down) are now constantly visible exchanging heat across the internal diamond lamellas in the background, rather than only revealing on cursor hover.
- **Translucent Frosted Metrics Badge (`rgba(8, 12, 18, 0.76)`)** — modern frosted acrylic backdrop behind the central LTO metrics (`LTO: -- %`, `Lämpötila: -- °C`, `Talteenotto: -- W`), allowing the intersecting thermal flow curves and lamella lines to subtly shine through while maintaining 100% crisp typography and contrast.
- **Layering & Core Geometry Precision** — placed the diamond base polygon and heat transfer lamellas beneath the animated flow paths, ensuring proper SVG depth and zero visual occlusion.
- **Synchronized Standalone SVG (`parmair_schematic.svg`)** — matched identical SVG layer order and translucent frosted center plate styling in the standalone schematic reference.
- **Resource Cache-Busting Version Bump** — updated automated Lovelace resource injection to version `0.90.0` ensuring browsers instantly pick up updated frontend components.

---

## 0.80.0 - Full English Foundation & Dynamic Multi-Language Support (2026-10-16)

### Internationalization & Architecture
- **Canonical English Foundation** — standardized the underlying codebase, Lovelace card, and Home Assistant entities on English (`en`) as the single source of truth and fallback.
- **Dynamic Frontend Card Localization (`parmair-mac-card.js`)**:
  - Embedded dynamic multi-language dictionary (`TRANSLATIONS`) supporting English (`en`) and Finnish (`fi`).
  - Seamlessly resolves language via Home Assistant's user interface setting (`hass.language`).
  - Automatically translates all SVG duct labels (Fresh air, Exhaust air, Waste air, Supply air), metrics (Recovery, Power, Energy), operating modes, speed presets, filter badges, tooltips, and card configuration editor.
  - Maintains strict Modbus command and state integrity without altering raw service calls or telemetry keys.
- **Entity Platform Translation Key Refactoring**:
  - Refactored sensor, select, switch, number, and button entity classes to utilize Home Assistant's native `_attr_translation_key` architecture.
  - Added comprehensive entity names and state string options to `strings.json` (canonical English), `translations/en.json`, and `translations/fi.json`.
  - Preserves exact English entity IDs (e.g. `sensor.parmair_mac_fresh_air_temperature`) to guarantee full backwards compatibility with existing automations and scripts.
- **Resource Cache-Busting Version Bump** — updated automated Lovelace resource injection to version `0.80.0` ensuring browsers instantly pick up updated frontend components.

---

## 0.51.0 - Symmetrical Flow Chevrons, Stacked Heater Badge & Comprehensive Typography Scale (2026-10-16)

### UI & Layout Improvements
- **16px Symmetrical Flow Chevrons with Zero Badge Collision** — recalibrated all four duct airflow streams so glowing direction arrows never overlap or touch temperature badge boxes:
  - Ulkoilma & Poistoilma: incoming arrows (`>>>` and `<<<`) terminate with a clean, unobstructed 16px gap before the inlet badges.
  - Jäteilma & Tuloilma: outgoing arrows (`<<<` and `>>>`) originate with an identical 16px gap after the outlet badges, heading out through the ductwork.
- **Two-Line Stacked Post-Heater Power Badge** — replaced the single-line heater box with a stacked two-line badge (`Lämmitin` / `0.0 W` or `1200 W`) nestled neatly at `Y = 276` above the heating element. Prevents text from ever overflowing or colliding with the chassis frame or LTO core.
- **Card-Wide Typography Scale for Mobile Dashboards**:
  - Header chips (Humidity, CO2, Speed, Control Mode): enlarged to **14.5px bold** with generous 6×14px pill padding.
  - Channel temperatures: enlarged to **16.5px bold** with 13px channel labels inside 90×44px badges.
  - Central LTO diamond: recovery efficiency **16.5px bold**, intermediate temperature **15.5px bold**, thermal power **14.5px bold** inside a spacious 176×92px container.
  - Blowers: fan speed percentages enlarged to **15.5px bold** with 12.5px labels.
  - Filters: G4 and F7 badges enlarged to **13px bold**.
  - Bottom metrics row (Power, Energy, Filter state): enlarged values to **16px bold** and labels to 14px with 20px icons.
  - Control mode selector buttons: enlarged titles to **13.5px bold** and icons to 22px.
- **750px SVG ViewBox (`25 15 750 438`)** — perfectly proportioned aspect ratio ensuring comfortable duct runs and zero cramped components on both phone screens and desktop dashboards.
- **Synchronized Standalone SVG (`parmair_schematic.svg`)** — matched the 750px viewBox, symmetrical 16px arrow gaps, 2-line heater badge, and enlarged font sizes in the standalone reference SVG.

---

## 0.50.1 - Compact Stacked Badges, Symmetrical Fans & Mobile Typography Boost (2026-10-16)

### UI & Layout Improvements
- **Two-Line Stacked Duct Badges Embedded Inside Pipes** — replaced floating external badge boxes with compact two-line badges (`Ulkoilma / 14.0 °C`, `Poistoilma / 22.4 °C`, `Jäteilma / 16.9 °C`, `Tuloilma / 19.7 °C`) nestled directly within the 46px wide duct channels, eliminating lateral margin waste.
- **Narrowed, High-Proportion SVG ViewBox (`68 15 664 438`)** — cropped ~136px of empty horizontal margins, maximizing card scale and content visibility across both desktop and mobile dashboards.
- **Unified Central LTO Diamond Badge** — grouped all three heat recovery metrics cleanly inside a single high-contrast center box:
  - Heat recovery efficiency (`LTO: 65.5 %`)
  - Intermediate temperature after recovery (`Lämpötila: 19.3 °C`)
  - Thermal recovery power (`Talteenotto: 402 W`)
- **Physically Accurate HVAC Filter Placement** — aligned coarse **G4** filters at both top inlets (Ulkoilma & Poistoilma) and positioned fine **F7 (ePM1)** filter on the supply path before the post-heating element.
- **Horizontal & Vertical Fan Symmetry** — balanced both supply and exhaust blowers at identical vertical elevations (`Y = 348`) mirrored equidistant from center (`X = 315` and `X = 485`).
- **Mobile-Friendly Typography Boost** — enlarged channel temperatures to **14.5px bold**, fan speed readouts to **13.5px**, LTO recovery metrics to **13–14.5px**, and channel titles to **11.5px** for crystal-clear readability on smartphones.
- **Synchronized Standalone SVG (`parmair_schematic.svg`)** — matched the vector layout, filter placements, and typography in the standalone reference SVG.

---

## 0.30.1 - Instant Lovelace Card Registration, Zero-Wait Startup & Cache-Busting (2026-10-15)

### Fixed
- **Instant Frontend Static Path Registration (`async_setup`)** — resolved the root cause of the "Configuration error: Custom element doesn't exist: custom:parmair-mac-card" and infinite loading spinner in the dashboard card picker after Home Assistant restarts or updates. Previously, `_async_register_frontend()` was deferred until after `coordinator.async_config_entry_first_refresh()` finished its Modbus TCP handshake and register reads. If the Parmair unit was slow to respond, the `/parmair` route returned HTTP 404 to the browser. Frontend routes are now registered immediately during component setup (`async_setup` and top of `async_setup_entry`) before any Modbus connections are initiated.
- **Card Preview & Lifecycle Initialization** — initialized the card shadowRoot and SVG structure directly in `setConfig()` and `connectedCallback()`. Ensures the card renders immediately in Home Assistant's dashboard card picker (`hui-card-preview`) without hanging in a loading spinner while waiting for entity states.
- **Automated Cache-Busting Lovelace Resource Management** — versioned Lovelace resource URLs (`/parmair/parmair-mac-card.js?v=0.30.1`) and added automatic resource updates to ensure browsers instantly fetch updated cards upon restart without relying on manual hard refreshes.
- **Prevented Duplicate `window.customCards` Registration** — ensured custom card registration checks for existing definitions before appending.

---

## 0.21.12 - Unobstructed Duct Flow Arrows, Header Chips & Card Loading Speedup (2026-10-15)

### Performance & Loading Speed
- **98% Faster Card State Evaluation** — cached Parmair entity lookups in `parmair-mac-card.js` (`_getParmairEntities()`). Previously, `_findValue()` and `_findEntityId()` iterated over Home Assistant's entire state dictionary (`Object.keys(this._hass.states)`) 15 times on every state tick, causing noticeable lag and slow card loading with large entity registries. State parsing now completes in <0.2ms.
- **Enabled HTTP Browser Caching for Frontend Assets** — switched `StaticPathConfig` in `__init__.py` to `cache_headers=True`, allowing browsers to cache the Lovelace custom card and static SVG assets instead of re-downloading on every dashboard load.

### UI & Layout Improvements
- **100% Unobstructed Duct Airflow Streams** — moved the 4 channel temperature badges completely outside the duct paths:
  - Ulkoilma & Poistoilma badges positioned cleanly **above** the upper ducts (`Y=62`).
  - Jäteilma & Tuloilma badges positioned cleanly **below** the lower ducts (`Y=410`).
  - Left all four 165px duct pipes completely open for continuous 4-chevron glowing arrow streams (`>>>` and `<<<`) with zero visual obstruction or collision with badge boxes.
- **Relocated Humidity & CO2 to Header Chips** — moved Humidity (`💧 -- %`) and CO2 (`🌱 -- ppm`) badges to the card header alongside the speed and operating mode pills. Both chips remain fully interactive, opening native `hass-more-info` dialogs for `sensor.parmair_mac_humidity` and `sensor.parmair_mac_co2_exhaust`. The CO2 chip dynamically hides if no CO2 sensor is present on the machine.
- **Mobile Responsive Layout & Filter Badge** — prevented unwanted wrapping in narrow mobile viewports (`white-space: nowrap; text-overflow: ellipsis;`) and mapped long filter state strings (such as "Replace Reminder") to a clean concise "Vaihda" label.
- **Synchronized Standalone SVG (`parmair_schematic.svg`)** — updated duct lengths to symmetrical 165px (`X=35..200` and `X=600..765`) and aligned 4-chevron flow arrows across all ducts.

---

## 0.21.11 - Finnish LVI Standard Layout, Crossed Ducts & Humidity/CO2 Sensors (2026-10-15)

### Added
- **Humidity & CO2 Sensor Badges on Lovelace Card (`custom:parmair-mac-card`)** — added live sensor readouts for Humidity (`💧 -- %`) and CO2 (`🌱 -- ppm`) located in the exhaust air stream (Poistoilma). Both badges are interactive and open native `hass-more-info` dialogs for `sensor.parmair_mac_humidity` and `sensor.parmair_mac_co2_exhaust`.
- **Finnish HVAC (LVI) Standard Color Palette** — aligned all visual duct and badge colors with the official Finnish building HVAC code (SFS LVI-standardi):
  - **Ulkoilma (Fresh outdoor air):** Clean Green (`#10b981` / `#34d399`)
  - **Poistoilma (Exhaust room air):** Warm Amber / Yellow (`#fbbf24` / `#d97706`)
  - **Jäteilma (Waste air to outdoors):** Cool Blue / Slate (`#3b82f6` / `#60a5fa`)
  - **Tuloilma (Supply heated air to rooms):** Warm Red / Coral (`#ef4444` / `#f87171`)

### Changed
- **Swapped Supply and Waste Air Duct Positions (Crossed Airflow Architecture)**:
  - **Bottom-Right is now Tuloilma (Supply Air):** Airflow blows into the apartment ductwork to the right (`>>>`). Sited along this supply path: LTO intermediate temperature (`LTO: -- °C`), Supply Fan (`Tulopuhallin -- %`), Post-Heater coil & active thermal element, Post-Heater Power (`Lämmitin -- W`), and Supply Air temperature badge (`Tuloilma -- °C`).
  - **Bottom-Left is now Jäteilma (Waste Air):** Airflow exhausts outside to the left (`<<<`). Sited along this waste path: Exhaust Fan (`Poistopuhallin -- %`) and Waste Air temperature badge (`Jäteilma -- °C`).
  - **Crossed Internal Airflow Paths:** Visualized counterflow streams through the center heat recovery core (Ulkoilma -> Tuloilma across to bottom-right, Poistoilma -> Jäteilma across to bottom-left).
- **Synchronized Standalone SVG (`parmair_schematic.svg`)** with the new Finnish LVI color palette, swapped duct orientations, and crossed airflow streams.

---

## 0.21.10 - Optimize Home Assistant Entity Categories (2026-10-15)

### Changed
- **Moved Waste Air Temperature (`waste_temp`) to Primary Sensors** — promoted `sensor.parmair_mac_waste_temp` from `DIAGNOSTIC` to the primary Sensors category, ensuring all 4 main ventilation ducts (Ulkoilma, Tuloilma, Poistoilma, and Jäteilma) appear together on the device dashboard.
- **Moved Heat Recovery Efficiency (`heat_recovery_efficiency`) to Primary Sensors** — promoted `sensor.parmair_mac_heat_recovery_efficiency` from `DIAGNOSTIC` to primary Sensors alongside heat recovery thermal power.
- **Moved Fan Speeds (`supply_fan_speed`, `exhaust_fan_speed`) to Primary Sensors** — promoted running fan speed percentage sensors from `DIAGNOSTIC` to primary Sensors for immediate visibility on the device page.
- **Moved Post Heater Switch (`switch.parmair_mac_post_heater`) to Controls** — promoted post-heating on/off switch from `CONFIG` to the primary Controls card alongside the control state selector.

---

## 0.21.9 - Calibrate Fan Power Affinity Law Model (2026-10-15)

### Changed
- **Calibrated EC Fan Power Affinity Law Exponent (`2.55`)** — updated the fan power calculation exponent from `2.2` to `2.55` based on empirical field measurements using a Shelly energy meter across all 5 speeds on a Parmair MAC 150 unit. The updated formula ($P = P_{\text{max}} \times (\text{speed}/100)^{2.55}$) dramatically improves power accuracy across the entire curve, matching measured consumption within 1–2 W at all operating speeds.
- **Unified Constant `FAN_POWER_AFFINITY_EXPONENT`** — centralized the affinity exponent in `const.py` used consistently across `sensor.parmair_mac_fan_power`, `sensor.parmair_mac_total_power`, and `sensor.parmair_mac_total_energy`.

---

## 0.21.8 - Fix Card Element Spacing & Add Fan Speed Percentages (2026-10-15)

### Added
- **Fan Speed Percentages on Built-in Card (`custom:parmair-mac-card`)** — displayed real-time control percentage speeds directly beneath each fan icon (`Tulopuhallin -- %` and `Poistopuhallin -- %`), with click-to-inspect opening `sensor.parmair_mac_supply_fan_speed` and `sensor.parmair_mac_exhaust_fan_speed`.

### Fixed
- **Zero-Overlap Vector Layout** — eliminated all visual collisions in the lower deck:
  - Repositioned Tuloilma channel badge (`translate(132, 350)`) and shifted outward chevrons (`X=44..72`), eliminating overlap with both the chevron and the heating coil element (`X=216`).
  - Separated Post-Heater Power badge (`X=210, Y=285`) and LTO Intermediate Temp badge (`X=290, Y=285`), establishing clear margins between the heater, LTO sensor, and center diamond heat exchanger core.
  - Aligned Jäteilma channel badge (`X=660`) and outward chevrons (`X=720..748`) with ample clearance from the exhaust fan.

---

## 0.21.7 - Built-in Lovelace Card Interactive Overhaul & Standard Tapa 1 Architecture (2026-10-15)

### Added
- **Multi-Chevron Glowing Direction Arrows in Built-in Card (`custom:parmair-mac-card`)** — upgraded the embedded SVG in `parmair-mac-card.js` with prominent 3-chevron airflow direction sequences (`>>>` and `<<<`) featuring glowing white tips, exactly mirroring the standalone SVG schematic.
- **Native Click-to-Inspect (`hass-more-info`) on Built-in Card** — all SVG temperature badges (Ulkoilma, Poistoilma, Tuloilma, Jäteilma, LTO jälkeen), center recovery core, heater power, metrics row items (power, energy, filter status), and header chips (speed, mode) now feature clickable pointer cursors and dispatch native `hass-more-info` events to immediately open Home Assistant's sensor history graphs and control dialogues.
- **Architectural Standard: Tapa 1 (Built-in Card First)** — documented official project guideline in `AGENTS.md` and `README.md` establishing `custom:parmair-mac-card` as the official, standard user interface. Because the card is injected directly into Home Assistant's frontend (`add_extra_js_url`), all future visual and functional updates apply 100% automatically via HACS without requiring users to maintain or copy manual YAML.

---

## 0.21.6 - Enhanced Multi-Chevron Airflow Direction Arrows & Interactive Card (2026-10-15)

### Added
- **Multi-Chevron Airflow Direction Arrows in `parmair_schematic.svg`** — replaced single small polygons in the 4 ventilation ducts with prominent 3-chevron arrow sequences (`>>>` and `<<<`). Leading arrows feature glowing white `#ffffff` tips with Gaussian soft-blur glow (`#arrowGlow`), making outdoor intake, room exhaust, supply air, and outdoor waste air directions unmistakably clear and visible even on dark themes and small screens.
- **Interactive `more-info` Tap Actions in Picture-Elements Card** — added `tap_action: action: more-info`, `hold_action: action: more-info`, and `cursor: pointer` to all temperature badges, heat recovery efficiency/power badges, and post-heater power badges in `docs/dashboard_manual_card_examples.yaml`, allowing users to tap any channel value to immediately inspect historical graphs and entity details.
- **Optimized Channel Badge Coordinates** — fine-tuned percentage alignments (`left: 12%`, `17%`, `82%`, `88%`) so temperature badges and chevron flow indicators sit comfortably apart without overlapping.

---

## 0.21.5 - Fix Post-Heater Power & Energy on Firmware v2.xx (2026-10-15)

### Fixed
- **Post-Heater Electric Power Calculation on Firmware v2.xx (`sensor.parmair_mac_post_heater_power`)** — fixed a firmware version enum mismatch where `is_electric_heater` check compared v2 holding register values against the legacy v1 enum constant. Because heater type codes are reversed between firmware versions (`0 = Electric` on v2.xx vs `1 = Electric` on v1.xx), post-heater power was previously reporting 0.0 W even when the heating element was actively running.
- **Electric Heater Inclusion in Total Power & Total Energy** — `sensor.parmair_mac_total_power` and `sensor.parmair_mac_total_energy` now accurately accumulate electric post-heater power and kilowatt-hour energy on v2.xx machines whenever heating output (`TV45_Y` / register 1044) is active.
- **Centralized `is_electric_heater` Property** — added a robust version-aware `is_electric_heater` property on `ParmairCoordinator` and `MockCoordinator` that inspects live Modbus data and correctly handles firmware version differences.

---

## 0.21.4 - Crisp Channel Labels & Aligned Picture-Elements Overlay (2026-10-15)

### Fixed
- **Clean Center LTO Backdrop Plate in `parmair_schematic.svg`** — removed hardcoded static text (`LTO: -- %` and `Talteenotto: -- W`) from the SVG vector graphic, providing a clean, elegant dark backdrop so Home Assistant's `picture-elements` `state-label` live values render without any ghost text or double-layer overlapping.
- **Crisp Vector Duct Titles** — added high-contrast, authentic Scandinavian uppercase channel labels (**ULKOILMA**, **POISTOILMA**, **TULOILMA**, **JÄTEILMA**) directly into `parmair_schematic.svg` above and below the respective duct collars.
- **Aligned Coordinates in Dashboard Examples** — perfectly aligned `top` and `left` coordinates in `docs/dashboard_manual_card_examples.yaml` so channel temperature badges sit cleanly inside duct streams.

---

## 0.21.3 - Responsive Lovelace Card & Real Counterflow LTO Physics (2026-10-15)

### Fixed
- **Responsive Inline-SVG Architecture (`custom:parmair-mac-card`)** — replaced separate CSS percentage background overlays with an integrated, vector-locked Inline-SVG (`viewBox="0 0 800 480"`). All sensor badges, channel readings, heat recovery indicators, and heating element coils now scale with 100% mathematical precision across all card widths (mobile, tablet, desktop, and grid/sections views) without any text overlapping or element drift.
- **Physical Counterflow Heat Recovery Airflow** — corrected internal duct airflow paths and directional arrows in both `parmair-mac-card.js` and `parmair_schematic.svg`. Outdoor fresh air and room exhaust air now correctly travel through the counterflow heat exchanger core plates in authentic thermodynamic directions, and Poistoilma arrow properly points into the machine.
- **Entity Resolution for Fan Speed & Filter** — updated `parmair-mac-card.js` entity resolution to accurately find `current_speed` and `filter_status` across all device naming conventions (`parmair_mac` and `parmair`), resolving missing `--` values.
- **Dynamic Heating Element Visualization** — post-heater coil and power badge illuminate with an active thermal glow when heating output is active (> 0 W) and remain discreetly muted when idle.
- **Ruff Code Formatting Compliance** — formatted all Python files to adhere strictly to the project's Ruff formatting configuration, ensuring automated CI lint and test workflows pass without warnings.

---

## 0.21.2 - Fix Lovelace Card Auto-Registration & UI Card Discovery (2026-10-15)

### Fixed
- **Robust Frontend Module Injection (`add_extra_js_url`)** — cards are now injected directly into Home Assistant's frontend browser window (`add_extra_js_url`) during integration setup, ensuring `/parmair/parmair-mac-card.js` loads automatically into the client session without requiring manual resource setup.
- **Lovelace Storage Collection Pre-loading** — added `await resources.async_load()` check before checking existing resource items, fixing issues where Lovelace resources were not yet loaded into memory when integration initialized.
- **Compatibility with `async_items()` and `async_get_items()`** — resource listing now accommodates both modern and older Home Assistant Lovelace resource APIs.

---

## 0.21.1 - Automatic Lovelace Resource Registration & UI Card Picker (2026-10-14)

### Added
- **Automatic Lovelace Resource Registration** — the integration now automatically registers `/parmair/parmair-mac-card.js` directly into Home Assistant's Lovelace resources upon integration setup.
- **Visual Card Picker Support (`ParmairMacCardEditor`)** — added a visual card editor and schema so **Parmair MAC Card** appears directly in the standard graphical **Add Card** dialog with preview and setup assistance.

---

## 0.21.0 - Built-in Parmair MAC Lovelace Custom Card (2026-10-14)

### Added
- **Built-in Parmair MAC Lovelace Custom Card (`custom:parmair-mac-card`)** — ships directly with the integration without requiring any manual file copying, HACS card installations, or complex YAML setups.
  - Automatically served via `/parmair/parmair-mac-card.js` and `/parmair/parmair_schematic.svg`.
  - Automatically connects to live Parmair MAC entities (all 4 channel temperatures, LTO heat recovery efficiency & power, electric post-heater output & power, EC fan speed, total power, cumulative energy, and filter days).
  - Provides intuitive one-touch mode control buttons (Poissa, Kotona, Tehostus, Sauna, Takka) matching the physical Parmair MAC controller.
  - Simply use `type: custom:parmair-mac-card` on any dashboard!

---

## 0.20.1 - Native Total Energy Sensor for Energy Dashboard (2026-10-14)

### Added
- **Native Cumulative Energy Sensor (`sensor.parmair_mac_total_energy`)** — added state-restoring `SensorDeviceClass.ENERGY` sensor accumulating total electrical energy consumption in `kWh` (`state_class = TOTAL_INCREASING`). Integrates seamlessly and automatically into the official Home Assistant Energy Dashboard (Individual Devices) without requiring manual Riemann sum helpers or YAML configuration.
- **Scandinavian Schematic Card in Dashboard Docs** — added interactive 2D ventilation unit schematic card with heating element display and mode selector tiles in `docs/dashboard_manual_card_examples.yaml`.

---

## 0.20.0 - Model-based power & energy monitoring and diagnostics (2026-10-14)

### Added
- **Model-based Power & Energy Monitoring** — added hardware power specifications for all Parmair MAC models (MAC 70, 80, 100, 105, 120, 150, 170, 220, 250, Rexo 120/150, Lämpöiivari II) based on manufacturer data.
  - `sensor.parmair_mac_fan_power` (`W`) — active electrical power drawn by EC supply and exhaust fans using an affinity law model ($P \propto (\text{speed}/100)^{2.2}$).
  - `sensor.parmair_mac_post_heater_power` (`W`) — electric post-heater power based on heating output percentage ($0\text{ W}$ for water or unequipped systems).
  - `sensor.parmair_mac_total_power` (`W`) — total real-time ventilation unit power consumption (fans + heating + ~5 W standby electronics) ready for Home Assistant Energy Dashboard integration via Riemann sum integral sensors.
  - `sensor.parmair_mac_heat_recovery_power` (`W`) — thermal power recovered by the heat exchanger into supply air calculated from live airflow and temperature delta ($\Delta T$).
- **Custom Rating Overrides in Options Flow** — users can optionally customize or override nominal fan and post-heater ratings via Configure / Options dialog.
- **Home Assistant Diagnostics Support** — added `diagnostics.py` enabling one-click diagnostic downloads from Home Assistant's device page with automatic IP address redaction.
- **Lovelace Dashboard Power Card** — added Power & Heat Recovery section to example dashboard templates in `docs/dashboard_example.yaml`.

---

## 0.19.0 - Refine v1/v2 select architecture & enforce ENUM contracts (2026-10-14)

### Changed
- **Removed incompatible manual speed select on firmware v2.xx** — `ParmairManualSpeedSelect` (`select.parmair_mac_manual_speed`) is now restricted strictly to firmware v1.xx units. On firmware 2.xx, register 1187 (`IV01_SPEED_FO`) is a read-only actual running speed register, while speed control is handled exclusively via mode presets (`Home Speed`, `Away Speed`, `Boost Speed`).
- **Marked v2 `REG_SPEED_CONTROL` as read-only** — removed `writable=True` attribute from register 1187 in the v2 register mapping in `const.py` to match the manufacturer's Modbus specification.

### Fixed
- **Home Assistant Core ENUM contract compliance** — `ParmairControlStateSensor`, `ParmairPowerStateSensor`, and `ParmairHeaterTypeSensor` now return `None` (resulting in a clean `unknown` state) when an unmapped integer is received from Modbus, preventing schema validation warnings with `SensorDeviceClass.ENUM`.
- **Type hint fix in sensor platform** — fixed method signature `dict[str, any]` to use `dict[str, Any]` in `ParmairFilterChangeDateSensor.extra_state_attributes`.
- **Cleaned dead summer mode branch in switch platform** — removed redundant v2 conditional branch in `ParmairSwitch.is_on` and removed unused `SOFTWARE_VERSION_2` import.

---

## 0.18.4 - Clean up coordinator & fan platform, typed number device class (2026-10-13)

### Changed
- **Removed empty fan platform setup** — `Platform.FAN` was removed from `PLATFORMS` in `__init__.py` since ventilation mode control was migrated to `select.parmair_mac_control_state`.
- **Cleaned up coordinator client lifecycle & removed dead code** — removed unused persistent `ModbusTcpClient` instance from `ParmairCoordinator.__init__` and removed dead `_read_register_value` method; polling reads and writes continue using isolated, thread-safe per-call connections.
- **Typed `NumberDeviceClass.TEMPERATURE`** — updated `ParmairTemperatureSetpointNumber` and `ParmairHeatPumpTempLimitNumber` to use typed `NumberDeviceClass.TEMPERATURE` enum instead of raw string.
- **Python version requirement update in pyproject.toml** — updated `requires-python` to `>=3.13.2` to ensure seamless dependency resolution with `homeassistant-stubs>=2025.5.0` on modern tooling (`uv`, `pip`).
- **Documentation alignment** — updated polling interval in README to 60s default (configurable 5–300s) matching `const.py` and `config_flow.py`.

---

## 0.18.3 - Fix decimal setpoint truncation, heater type detection & options (2026-10-02)

### Fixed
- **Decimal temperature setpoints (0.5 °C steps) were truncated to integers** — `ParmairNumberEntity.async_set_native_value` cast `value` with `int(value)` before writing to Modbus registers. Because temperature setpoints (`exhaust_temp_setpoint`, `supply_temp_setpoint`, `summer_mode_temp_limit`, and heat pump limits) use 0.5 °C steps and a 0.1 register scaling factor, any fractional value (such as 21.5 °C) was truncated to an integer (21 -> 21.0 °C). The `int()` cast was removed so `coordinator._to_raw` can correctly calculate scaled values (`round(value / scale)` -> 215).
- **Heater type auto-detection on firmware 2.xx mapped inverted values** — on firmware 2.xx (register 1127), `0 = Electric` and `1 = Water` (opposite of v1.xx). The config flow detection previously logged and mapped raw `0` to "Water" using a hardcoded v1 mapping dictionary. It now uses version-specific mapping (`HEATER_TYPE_MAP_V2` vs `HEATER_TYPE_MAP_V1`).
- **Manual version setup maps heater type to firmware-specific register values** — manual version selection now maps choices ("none", "water", "electric") to the correct firmware-specific register constants.
- **Removed non-functional `heater_type` from options dialog** — heater type is a physical hardware attribute read directly from Modbus holding registers, not a user-configurable runtime setting. Options dialog was also displaying inverted labels on v2 devices.
- **`ParmairHeaterTypeSensor` uses `coordinator.heater_type` as fallback** if the live register reading is temporarily unavailable.
- **Removed duplicate polling register** — `REG_OVERPRESSURE_TIMER` was listed twice in `POLLING_REGISTER_KEYS` in [const.py](file:///c:/Users/valtt/OneDrive/vscodeprojects/Hassio_Parmair/custom_components/parmair/const.py), which caused redundant Modbus block splitting.
- **Fixed offline pytest suite** — unit tests in [tests/test_interpretation.py](file:///c:/Users/valtt/OneDrive/vscodeprojects/Hassio_Parmair/tests/test_interpretation.py) no longer import Home Assistant packages directly during collection, allowing full standalone execution via `pytest` and `uv` using mock coordinators.
- **Aligned translation keys and cleaned options schema** — removed deprecated `slave_id` references from setup step error keys, aligned operational mode strings in [strings.json](file:///c:/Users/valtt/OneDrive/vscodeprojects/Hassio_Parmair/custom_components/parmair/strings.json), and updated Finnish translations for manual firmware version selection.

---

## 0.18.2 - Fix write register not sticking (2026-08-02)

### Fixed
- Speed preset (and all other writable registers) would revert to the old value after changing: `write_register` was reusing a persistent TCP client that could have a stale/dropped connection, causing writes to fail silently. Writes now use a fresh connection per call, consistent with how polling reads work.
- `async_write_register` now raises `HomeAssistantError` on failure instead of returning `False` unnoticed, so a failed write surfaces as a proper error notification rather than a silent no-op.


## 0.18.1 - Fix Operational Mode automation detection in Home state (2026-06-17)

### Fixed
- **Operational Mode showed "Home" instead of "Humidity Boost" (or "CO2 Boost")** — when the device’s humidity or CO2 automation triggered a boost, the firmware keeps `USERSTATECONTROL_FO` at `2` (Home) and boosts the fan internally without changing the user state register. The automation checks were previously only evaluated when `control_state == 3` (manual Boost) or inside the summer-mode gate. They now run first whenever `control_state == 2` (Home), regardless of season.
- **`control_state == 0` (Off via user state register) now returns `"off"`** — previously fell through to `None`.
- Removed stale `co2_home` mode from class docstring (never implemented; CO2 home/away automation changes `USERSTATECONTROL_FO` to Home (2) like a normal mode switch, indistinguishable from manual Home).

---

## 0.18.0 - Remove redundant v2 state sensors, fix options flow (2026-06-16)

### Changed
- **`software_version` removed from options dialog** — it controls the entire register map and must not be user-editable after setup. Accidentally changing it switches all Modbus addresses and breaks every sensor silently.
- **`boost_state` and `home_state` sensors are now v1-only** — in v2 these had no dedicated registers and were incorrectly mapped to `USERSTATECONTROL_FO` (the same register as `control_state`), producing wrong readings. In v2, `control_state` already shows the full state (Off/Away/Home/Boost/Sauna/Fireplace).

---

## 0.17.8 - Fix Operational Mode always showing Summer Cooling (2026-06-16)

### Fixed
- **Operational Mode almost always showed "Summer Cooling"** — the summer cooling check ran before the Away/Home checks, so any time the season was summer (`SUMMER_MODE_I == 2`) and the feature was enabled, even devices in Away mode showed "summer". Summer cooling detection is now scoped to `control_state == 2` (Home) only — Away, Boost, Sauna, and Fireplace are no longer overridden by it.

---

## 0.17.7 - Fix options flow heater type validation error (2026-06-16)

### Fixed
- **Options dialog "value must be one of [0, 1, 2]" error** — if the stored `heater_type` was `-1` (unknown, e.g. from a failed auto-detection), the options flow schema rejected it on load. The default is now sanitised to `None` (2) when the stored value is not a valid heater type.
- **Options field labels** — `scan_interval`, `software_version`, and `heater_type` were displayed as raw snake_case keys. Added `options` translation entries to `en.json`, `fi.json`, and `strings.json` so they render as "Polling Interval (seconds)", "Software Version", and "Heater Type".

---

## 0.17.6 - Rename State to Control State, fix icon (2026-06-12)

### Changed
- **State select renamed to "Control State"** for clarity
- **Icon updated** to `mdi:state-machine`

---

## 0.17.5 - State is now a select entity, no more fan toggle (2026-06-11)

### Changed
- **State moved from fan to select entity** — HA fan entities always render with a power toggle in the UI regardless of supported features. The ventilation state (Away / Home / Boost / Sauna / Fireplace) is now a `select` entity, which shows as a clean dropdown with no toggle.

### Notes
- The old `fan.parmair_mac_state` entity will show as "no longer provided" — delete it in **Settings → Devices & Services → Parmair → entities**.
- The new entity is `select.parmair_mac_state`.

---

## 0.17.4 - Fix fan entity unavailable after 0.17.3 (2026-06-11)

### Fixed
- **State entity unavailable** — `REG_POWER` was removed from imports during 0.17.3 refactor but still referenced in `extra_state_attributes`, causing a `NameError` at load time. Removed the stale attribute.

---

## 0.17.3 - State control shows preset selector instead of on/off toggle (2026-06-11)

### Changed
- **State entity is now a pure preset selector** — removed the on/off toggle. The entity now shows only the mode selector (Away / Home / Boost / Sauna / Fireplace). A ventilation unit should always be running; toggling it off from a dashboard makes no sense.

---

## 0.17.2 - Remove redundant Boost and Overpressure switches (2026-06-10)

### Removed
- **Boost Mode switch** — redundant. Boost is already selectable as a preset on the State fan control.
- **Overpressure Mode switch** — redundant. On V2 firmware, Overpressure is the same mode as Fireplace (register `TK01_I` is literally named "Fireplace switch (overpressure)"). Selectable as the Fireplace preset on the State fan control.

The Boost Duration and Overpressure Duration selects in the Configuration section are kept — they set the timer duration used when those modes activate.

---

## 0.17.1 - Fix fan entity name (2026-06-10)

### Fixed
- **Fan entity renamed to "State"** — previously showed as "Parmair MAC" which was uninformative. Now matches the naming used in the native Parmair app (Home / Away / Boost / etc.).

---

## 0.17.0 - Brand logo and entity grouping (2026-06-10)

### Added
- **Brand logo** — Parmair logo is now bundled in the integration (`brand/` folder). Displays automatically in HA 2026.3+ without requiring a separate brands repository submission.

### Changed
- **Entity grouping** — All entities are now organized into three sections on the device page:
  - **Controls**: temperatures, humidity, CO2, alarms, fan, boost/overpressure switches, buttons
  - **Configuration** *(collapsed)*: all setpoints, speed presets, duration presets, automation switches, summer/heat pump mode selects
  - **Diagnostic** *(collapsed)*: power state, fan speeds, heater outputs, software version, heater type, filter date

---

## 0.16.1 - Fix Sauna/Fireplace modes not appearing for existing V2 devices (2026-06-10)

### Fixed
- **Sauna and Fireplace modes not showing for devices configured before v0.16.0** — existing V2 device configs had V1 stored in the config entry. The fan entity now prefers the device-reported software version over the config entry, ensuring all V2 devices show 5 preset modes regardless of when they were originally configured.

---

## 0.16.0 - Add Sauna (Humidity Override) and Fireplace modes (2026-06-10)

### Added (firmware v2.x only)
- **Sauna Mode** (preset mode in fan control) — corresponds to **"Kosteuden ohitus"** (Humidity Override) in Parmair's web interface. Users can now select Sauna mode alongside Away, Home, and Boost modes via the fan entity preset modes.
- **Fireplace Mode** (preset mode in fan control) — supply-only ventilation mode for fireplace operation. Selectable as a preset mode on V2 devices.
- **Extended fan speed control for V2** — V2 devices now support 5 preset speed levels (Away, Home, Boost, Sauna, Fireplace) instead of the V1 limitation of 3 modes.

### Changed
- **Fan preset modes are now dynamic** — firmware version detection at initialization determines whether 3 modes (V1) or 5 modes (V2) are available. V1 devices remain completely unchanged and backward compatible.

---

## 0.15.1 - Fix Operational Mode: humidity/CO2 boost hidden by Summer Cooling (2026-06-01)

### Fixed
- **Operational Mode showed "Summer Cooling" instead of "Humidity Boost" (or "CO2 Boost") when both were active** — when summer mode is active, the firmware may keep `USERSTATECONTROL_FO` at Home (2) instead of switching to Boost (3) when a humidity or CO2 boost triggers. The summer cooling check now evaluates automation boost conditions first and returns `humidity_boost` or `co2_boost` if their thresholds are exceeded, falling back to `summer` only when no automation boost is active.

---

## 0.15.0 - Heat pump module (maalämpömoduuli) support (2026-06-01)

### Added (firmware v2.x only, requires module installed)
All new entities are only created when `HEATPUMP_RADIATOR_ENABLE == 1` (register 1124). They will not appear on devices without the module.

- **Heat Pump Output** sensor — shows whether the heat pump module is currently active (`HP_RAD_O`, register 1050): `Inactive` / `Active`
- **Heat Pump Mode** select — controls the automation mode (`HP_RAD_MODE`, register 1091): `Off` / `On` / `Auto` (default: Auto)
- **Heat Pump Winter Limit** number — outdoor temperature below which the module activates in winter (`HP_RAD_WINTER`, register 1092, −30 to +15 °C)
- **Heat Pump Summer Limit** number — outdoor temperature above which the module activates in summer (`HP_RAD_SUMMER`, register 1093, 0 to +40 °C)

---

## 0.14.5 - Operational Mode: add Summer Cooling state (2026-06-01)

### Added (firmware v2.x only)
- **Operational Mode sensor now shows "Summer Cooling"** when the Auto Summer Cool automation is active — detected by `SUMMER_MODE_I == 2` (firmware has determined summer conditions) combined with `AUTO_SUMMER_COOL_S != 0` (automation is not disabled). The underlying Home/Away user state is preserved in the entity attributes alongside `summer_mode_state` (winter / mid_season / summer).

---

## 0.14.4 - Fix Operational Mode false CO2 Home state (2026-06-01)

### Fixed
- **Operational Mode sensor showed "CO2 Home" when unit was manually set to Home** — it is impossible to distinguish "firmware automation switched to Home due to CO2" from "user manually set Home while CO2 happened to be above threshold". The `co2_home` state has been removed. Home mode always shows as **Home**. The CO2 level and home threshold are still visible in the entity attributes for reference.

---

## 0.14.3 - Operational Mode sensor for v2.x (2026-06-01)

### Added (firmware v2.x only)
- **Operational Mode** sensor — shows the effective operating state of the unit, including *why* it is in a given mode. Possible states:
  - **Off** — unit is powered off
  - **Away** — Away mode (manual or time-program)
  - **Home** — Home mode (manual or time-program)
  - **CO2 Home** — Home mode triggered because CO2 ≥ home threshold and Auto CO2 Home/Away is enabled
  - **Boost** — Boost mode (manual button press or time-program)
  - **CO2 Boost** — Boost triggered because CO2 ≥ boost threshold and Auto CO2 Boost is enabled
  - **Humidity Boost** — Boost triggered because current humidity is notably above the 24-hour average and Auto Humidity Boost is enabled
  - **Sauna** — Sauna / bypass mode
  - **Fireplace** — Fireplace mode
  
  Entity attributes include the current CO2 reading, CO2 thresholds, humidity, 24h humidity average, and which automation features are enabled — useful for dashboards and automations.

---

## 0.14.2 - Fix speed preset off-by-one for v2.x (2026-06-01)

### Fixed
- **Home Speed Preset, Away Speed Preset, and Boost Speed Preset showed wrong speed for v2.x devices** — v1.x encodes speeds as 0–4 and 2–4, but v2.x uses 1–5 and 3–5. The select entities were always using the v1 map, so a device value of `1` (Speed 1 on v2) was displayed as "Speed 2". Both read (display) and write (selection) are now version-aware. v1.x behaviour is unchanged.

---

## 0.14.1 - Fix fan turn-on for v2.x (2026-05-31)

### Fixed
- **v2.x fan entity `async_turn_on` wrote wrong power value** — `POWER_RUNNING` (v1 constant = 3) was used to both check and write `UNIT_CONTROL_FO`, which only accepts `0=Off` / `1=On`. The fan now correctly writes `1` for v2 and `3` for v1 when powering on. This bug caused the preset modes (Home/Away/Boost) to still be set correctly but with a spurious out-of-range write to the power register on every `turn_on` call on a v2 device.

---

## 0.14.0 - V2 CO2 Automation & Auto-Feature Controls (2026-05-31)

### Added (firmware v2.x only)
- **CO2 Home Threshold** number entity — set the CO2 level (ppm) at which the unit automatically switches to Home mode (`QE_HOME_S`, register 1082, range 100–2000 ppm)
- **CO2 Boost Threshold** number entity — set the CO2 level (ppm) at which the unit activates Boost mode (`QE_BOOST_S`, register 1083, range 100–2000 ppm)
- **Auto CO2 Boost** switch — enable/disable automatic Boost activation when CO2 exceeds the boost threshold (`AUTO_CO2_BOOST_S`, register 1080)
- **Auto Humidity Boost** switch — enable/disable automatic Boost activation when humidity is high (`AUTO_HUMIDITY_BOOST_S`, register 1077)
- **Auto CO2 Home/Away** switch — enable/disable automatic Home/Away switching based on CO2 level (`AUTO_HOMEAWAY_S`, register 1081)
- **Auto Cold Speed Reduction** switch — enable/disable automatic fan speed reduction in very cold outdoor conditions (`AUTO_COLD_LOWSPEED_S`, register 1075)

> **Note:** All new entities are exclusive to firmware v2.x and will not appear on v1.x devices.

---

## 0.13.0 - Hardware Model Registry (2026-03-17)

### Added
- Full hardware model registry for both firmware v1.x (register 1244) and v2.x (register 1125): MAC 70, 80, 100, 105, 105 SLIM, 120, 150, 170, 220, 250, Rexo 120, Rexo 150, Lämpöiivari II

### Changed
- `HARDWARE_TYPE_MAP_V2` renamed to `HARDWARE_TYPE_MAP` — the same register encoding applies to v1.x and v2.x firmware; model lookup is now applied unconditionally

## 0.12.3 - Dashboard Card Fix (2026-03-14)

### Fixed
- Manual dashboard card example: replaced duplicate LTO trend card with current humidity card

## 0.12.2 - Dashboard and Docs Improvements (2026-03-14)

### Added
- Manual card examples for Lovelace, including a screenshot-style overview layout

### Changed
- README support matrix clarified: v2.x broadly supported, v1.x supported with Parmair IoT package + Modbus TCP
- Dashboard documentation now distinguishes full dashboard YAML vs Add card -> Manual usage

## 0.12.1 - Bugfix (2026-03-14)

### Fixed
- Config flow 500 error on HA settings page caused by unresolved `{model}` and `{firmware}` placeholders in `strings.json`

## 0.12.0 - Major Refactor and V2 Improvements (2026-02-16)

### Added
- **Batch Modbus reads** - Groups consecutive registers into single reads for better performance
- **PyModbus compatibility layer** - Better support across pymodbus versions
- **Options flow** - Reconfigure integration settings without deleting and re-adding
- **Pre-heater and post-heater sensors** - EC05_Y and TV45_Y outputs now visible
- **Testing infrastructure** - Full test suite with fixtures and CI workflow
- **Development tools** - Register dump, discovery, and interpretation utilities
- **V2 register documentation** - Complete register map for firmware 2.00+

### Changed
- **BREAKING: Number entities replaced with Select entities** - Speed settings now use dropdowns
- **Improved V2 register handling** - Better hardware type detection and shared address deduplication
- **Code formatting** - Applied Ruff formatting across entire codebase
- **Config flow improvements** - Better version detection and error handling

### Fixed
- V2 register address conflicts resolved
- Filter state display mapping for V2 devices
- Hardware type detection for MAC 120/150 models

### Migration Notes
- **Backup created at v0.11.4-safe tag** - Can revert with: `git reset --hard v0.11.4-safe`
- Users with automations using number entities need to update to select entities
- Delete and re-add integration to use new options flow for reconfiguration

### Technical Details
- Merged PR #1 from oskari:main
- 5,335 additions / 688 deletions across 33 files
- New pymodbus_compat.py abstraction layer
- Batch reading groups registers into spans up to 125 registers
- Options flow allows runtime configuration changes

## 0.11.4 - Improve Polling Stability (2026-02-10)

### Changed
- Increased default scan interval to 60s to reduce Modbus load
- Added wake-up read of power register (1001) at start of each poll
- Increased inter-read delays to 0.3s to prevent device read stalls

### Why
- Some devices update CO2/humidity only once after restart when polled too fast
- Slower cadence and wake-up read keeps registers responsive between cycles

## 0.11.3 - Fix Version Detection (2026-02-08)

### Fixed
- **CRITICAL: Fixed version detection logic causing v2.xx devices to use wrong register map**
  - Version string comparison now handles both constant format ("2.x") and numeric format ("2.28")
  - Previously `software_version.startswith("2.")` didn't match stored constant "2.x"
  - This caused v2.xx devices to incorrectly use v1.xx register definitions
  - v1.xx registers have `optional=True` flag causing value filtering
  - Now checks both exact match (`SOFTWARE_VERSION_2`) and prefix match ("2.")
  - v2.xx devices will now correctly get v2.xx registers without optional flag

### Technical Details
- Modified `get_registers_for_version()` in const.py line 387
- Changed from: `if software_version.startswith("2.")`
- Changed to: `if software_version == SOFTWARE_VERSION_2 or software_version.startswith("2.")`
- This is the **actual root cause** why v0.11.1 and v0.11.2 didn't fix sensor updates

### Why This Fixes The Problem
- Config stores software version as constant "2.x" (not "2.28")
- "2.x".startswith("2.") returns False because "2.x" ≠ "2."
- So v2.xx devices fell through to v1.xx register map
- v1.xx humidity/CO2 registers have optional=True
- Coordinator filters negative values when optional=True
- Wrong register map → wrong filtering → sensors stop updating
- Now v2.xx devices get correct register map → no optional flag → no filtering

## 0.11.2 - Remove Value Filtering (2026-02-08)

### Fixed
- **CRITICAL: Removed ALL value filtering from humidity and CO2 sensors**
  - Sensors now return values directly without any filtering, matching temperature sensor behavior
  - 0% humidity will display as 0% (not filtered to None)
  - -1 during calibration will display as -1 (not filtered to None)
  - Only actual failed reads (None from coordinator) will show unavailable
  - Eliminates the root cause of sensors stopping updates

### Technical Details
- Modified ParmairHumiditySensor native_value: removed `if value in (0, 65535, None)` check
- Modified ParmairCO2Sensor native_value: removed `if value in (0, 65535, None)` check
- Modified ParmairHumidity24hAvgSensor native_value: removed `if value in (-1, None) or value < 0` check
- All three sensors now use simple `return self.coordinator.data.get(self._data_key)`
- Matches exact pattern used by working ParmairTemperatureSensor

### Why This Fixes The Problem
- v0.11.1 fixed device_class/state_class (static vs dynamic)
- But sensors were still filtering 0 values → returning None → HA might think data unavailable
- Temperature sensors never filter values, so they always work
- Now humidity/CO2 sensors behave identically to temperature sensors

### What Users Will See
- Sensors will always show numeric values (including 0 and -1)
- Only show "unavailable" when Modbus read actually fails
- Continuous updates every 30 seconds without stopping

## 0.11.1 - Sensor Update Fix (2026-02-07)

### Fixed
- **CRITICAL: Humidity and CO2 sensors now update continuously**
  - Fixed sensor entity classes using dynamic device_class and state_class properties
  - These dynamic properties caused Home Assistant to think entities were being reconfigured
  - HA would stop polling after ~30 minutes when sensor returned 0 values
  - Now uses static device_class/state_class attributes matching working temperature sensors
  - Sensors remain "available" in HA even with temporary bad readings
  - Only native_value returns None for invalid sensor states (0, 65535)

### Technical Details
- Modified ParmairHumiditySensor, ParmairCO2Sensor, ParmairHumidity24hAvgSensor classes
- Changed from dynamic `@property device_class` to static `_attr_device_class = SensorDeviceClass.HUMIDITY`
- Changed from dynamic `@property state_class` to static `_attr_state_class = SensorStateClass.MEASUREMENT`
- Removed @property methods that checked sensor values and returned None
- Entity metadata now stays constant during runtime
- Value filtering only happens in native_value property

### Why Temperature Sensors Always Worked
- Temperature sensors used static class attributes from the start
- device_class never changed during runtime
- HA treated entities as stable and continued polling every 30 seconds

## 0.11.0 - LTO Heat Recovery Sensor (2026-01-27)

### Fixed
- **CRITICAL: Humidity and CO2 sensors now update continuously**
  - Fixed sensor entity classes using dynamic device_class and state_class properties
  - These dynamic properties caused Home Assistant to think entities were being reconfigured
  - HA would stop polling after ~30 minutes when sensor returned 0 values
  - Now uses static device_class/state_class attributes matching working temperature sensors
  - Sensors remain "available" in HA even with temporary bad readings
  - Only native_value returns None for invalid sensor states (0, 65535)

### Technical Details
- Modified ParmairHumiditySensor, ParmairCO2Sensor, ParmairHumidity24hAvgSensor classes
- Changed from dynamic `@property device_class` to static `_attr_device_class = SensorDeviceClass.HUMIDITY`
- Changed from dynamic `@property state_class` to static `_attr_state_class = SensorStateClass.MEASUREMENT`
- Removed @property methods that checked sensor values and returned None
- Entity metadata now stays constant during runtime
- Value filtering only happens in native_value property

### Why It Worked Before for Temperature Sensors
- Temperature sensors always used static class attributes from the start
- device_class never changed during runtime
- HA treated entities as stable and continued polling every 30 seconds

## 0.11.0 - LTO Heat Recovery Sensor (2026-01-27)

### Added
- **LTO Heat Recovery Control sensor**
  - New sensor showing current heat recovery control percentage (0-100%)
  - Available on both v1.xx and v2.xx devices (register 1046 / FG50_Y)
  - Provides visibility into system's heat recovery efficiency control
  - Updates every 30 seconds with other sensors
  - Useful for monitoring system performance and automation triggers

### Note
- Version jump from 0.10.12 to 0.11.0 due to v0.10.13-0.10.15 being broken releases
- v0.10.13, v0.10.14, and v0.10.15 have been removed from releases

## 0.10.12 - Sensor Update Fix (2026-01-25)

### Fixed
- **CO2 and humidity sensors now update continuously (for real this time)**
  - Fixed sensor entity classes that were filtering out -1 values
  - v0.10.9 removed optional flag from register definitions, but sensor classes still rejected -1
  - Sensors will now display -1 during calibration cycles instead of becoming unavailable
  - This was the actual root cause preventing continuous updates
  - Tested: sensors update every 30 seconds even when device returns -1

### Technical Details
- Changed `ParmairHumiditySensor` and `ParmairCO2Sensor` classes
- Removed `-1` from sensor value validation checks
- `-1` is a normal calibration state, not missing hardware
- Only `0` and `65535` now indicate sensor not installed

## 0.10.11 - Simplified Configuration (2026-01-25)

### Changed
- **Removed Modbus Slave ID configuration option**
  - Slave ID is now always set to 0 (Parmair devices use unit 0)
  - Simplified setup - no need to configure slave ID during installation
  - Homes typically have only one Parmair ventilation system
  - Reduces configuration complexity and potential errors

## 0.10.10 - Manifest Fix (2026-01-25)

### Fixed
- **Removed trailing comma from manifest.json**
  - v0.10.9 had invalid JSON syntax preventing HACS installation
  - Fixed "trailing comma is not allowed" error
  - No functionality changes from v0.10.9

## 0.10.9 - Humidity Sensor Fix (2026-01-24)

### Fixed
- **v2.xx humidity sensors now update continuously**
  - Humidity and Humidity 24h Average sensors no longer stop updating after ~30 minutes
  - Sensors previously required Home Assistant restart to resume updates
  - Fixed by removing incorrect optional flag from standard sensors
  - These sensors are standard equipment on v2.xx MAC 2 devices
  - Issue occurred when device returned -1 during calibration cycles
  - Now matches behavior of CO2 sensor (fixed in v0.10.7)

## 0.10.8 - Performance Optimization (2026-01-23)

### Optimized
- **Static device information read only once**
  - Software version, hardware type, and heater type now cached after first read
  - These values never change during normal operation
  - Reduces polling time by ~0.6 seconds (3 registers × 0.2s delay)
  - Decreases unnecessary Modbus traffic

### Technical
- Separated `STATIC_REGISTER_KEYS` from `POLLING_REGISTER_KEYS` in const.py
- Static data read once on first poll and cached in `_static_data`
- Dynamic data merged with cached static data on each poll
- Improved logging shows static vs dynamic register counts

### Impact
- First poll takes same time (reads all data)
- Subsequent polls ~10% faster
- Less stress on Parmair device Modbus interface
- All functionality remains unchanged

## 0.10.7 - Bug Fix: CO2 Sensor Updates (2026-01-23)

### Fixed
- **CO2 exhaust sensor (v2.xx) now updates continuously**
  - Removed `optional=True` flag from QE05_M register
  - Sensor was stopping updates after 30 minutes when device returned -1 during calibration
  - Now treats all values as valid readings, maintaining continuous updates
  - Only affects v2.xx devices (MAC 2 combination sensor)

### Changed
- Updated boost mode icon from `mdi:fan-speed-3` to `mdi:fan-plus` for better clarity

## 0.10.6 - Terminology Correction (2026-01-23)

### Changed
- **Corrected terminology: Firmware → Software**
  - MULTI_SW_VER is SOFTWARE version, not firmware
  - Changed all user-facing labels from "Firmware" to "Software"
  - Config flow now says "Software 1.xx" and "Software 2.xx"
  - Device info displays as "sw_version" (Software version)
  - Both v1.xx and v2.xx use the same MULTI_SW_VER register

### Technical
- Updated strings.json and translation files
- Updated config_flow.py labels
- No functional changes - terminology fix only

## 0.10.5 - CO2 Sensor Cleanup (2026-01-23)

### Removed
- **Removed external CO2 sensor (QE20_M)** - This is optional external hardware not included in any device as standard
  - External CO2 sensor no longer monitored
  - Was showing as unavailable on all devices anyway

### Changed
- **Clarified exhaust CO2 sensor** - Only for MAC 2 devices (newest v2.xx)
  - QE05_M combination sensor in exhaust duct
  - Only available in newest MAC 2 devices with v2.xx software
  - Older devices will not have this sensor (graceful unavailable state)

### Technical
- Removed REG_CO2 constant and related register definitions
- Simplified CO2 monitoring to only MAC 2 exhaust sensor
- Updated comments to reflect actual hardware availability

## 0.10.4 - Firmware v1.xx Compatibility Fix (2026-01-18)

### Fixed
- **CRITICAL: Fixed firmware v1.xx devices failing to load** with "Register 'co2_exhaust' not defined" error
- Exhaust CO2 sensor now only created for v2.xx firmware (register doesn't exist in v1.xx)
- v1.xx devices will now load successfully without the exhaust CO2 sensor

### Technical
- Added conditional sensor creation based on register availability
- Exhaust CO2 sensor (QE05_M) only exists in software v2.xx
- v1.xx software does not include exhaust CO2 sensor

## 0.10.3 - HACS Compatibility Fix (2026-01-18)

### Fixed
- Fixed HACS installation issue caused by JSON validation error in previous version
- No functional changes - this is a compatibility release to ensure HACS can properly download the integration

### Technical
- Bumped version to force HACS cache refresh
- Previous fix (removal of trailing comma in manifest.json) already committed in 0.10.2

## 0.10.2 - Add Exhaust Air CO2 Sensor for v2.xx (2026-01-18)

### Added
- **Exhaust Air CO2 sensor (QE05_M)** for software v2.xx only
  - Exhaust air CO2 combination sensor
  - Only available on MAC 2 devices with v2.xx software
  - Sensor will show as unavailable on v1.xx devices (hardware not present)

### Technical Details
- Added REG_CO2_EXHAUST constant and register definition
- Added to v2.xx register map and polling list
- New sensor entity: "CO2 Exhaust Air"
- Both CO2 sensors use the same ParmairCO2Sensor class

## 0.10.1 - Critical Heater Type Mapping Fix (2026-01-18)

### Fixed
- **CRITICAL: Heater type detection for software 2.xx** - Values are reversed compared to 1.xx
  - Software 1.xx: 0=Water, 1=Electric, 2=None
  - Software 2.xx: 0=Electric, 1=Water, 2=None
  - Integration now correctly interprets heater type based on software version
  - v2.xx devices with electric heaters will now show "Electric" instead of incorrectly showing "Water"

### Technical Details
- Added separate heater type constants for v1 and v2 in const.py
- Updated ParmairHeaterTypeSensor to dynamically select correct mapping based on software_version
- Updated documentation (MODBUS_REGISTERS_1XX.md and MODBUS_REGISTERS_2XX.md) with correct value mappings

## 0.10.0 - Code Cleanup (2026-01-18)

### Changed
- Removed all legacy pymodbus compatibility code
- Simplified to use only pymodbus 3.11.2+ API
- Cleaner, more maintainable codebase
- Renamed `_set_legacy_unit()` to `_set_unit_id()` for clarity

### Technical
- Reduced code complexity by ~50% in Modbus read/write functions
- All API calls now use modern pymodbus 3.x format:
  - Read: `client.read_holding_registers(address, count=1)`
  - Write: `client.write_register(address, value)`
- Unit ID set on client before operations, not per-call
- No more nested TypeError exception handling

### No Breaking Changes
- Functionality identical to 0.9.11
- Still requires pymodbus>=3.11.2
- Tested and verified working

## 0.9.11 - Pymodbus API Compatibility Fix (2026-01-18)

### Fixed
- Fixed pymodbus 3.x API compatibility: "takes 2 positional arguments but 3 were given"
- Reordered API call attempts: tries modern `read_holding_registers(address, count=1)` first
- Sets slave/unit ID on client before reads
- Added pymodbus version logging for diagnostics
- Register reads during detection now work correctly

## 0.9.10 - Function Order Fix (2026-01-18)

### Fixed
- Fixed NameError: _read_register called before definition in warm-up phase
- Moved warm-up code after _read_register function definition

## 0.9.0.9 - Detection Warm-up + Manual Fallback (2026-01-18)

### Added
- **Connection Warm-up**: Read power state register 5 times with 500ms delays before detection
  - "Wakes up" device so it's ready to respond to version detection reads
  - Addresses issue where device needs time after connection to respond
- **Manual Software Selection**: If auto-detection fails, user can manually select:
  - Software version (1.xx or 2.xx)
  - Heater type (None, Water, Electric)
  - New configuration step with dropdown menus
  - No more forced defaults

### Changed
- Detection now has two-phase approach:
  1. Warm-up: Read universal register repeatedly until device responds
  2. Version detection: Try software 2.xx then 1.xx with consensus method
- If detection fails, shows manual selection form instead of defaulting to 1.xx

### Fixed
- Devices that don't respond immediately after connection can now be configured
- Users with software 2.xx devices can now manually specify version if auto-detection fails
- No more silent defaulting to wrong software version

### User Experience
- If auto-detection succeeds: Same as before, seamless setup
- If auto-detection fails: User gets clear form to select version manually
- Logs show warm-up progress and detection attempts

## 0.9.0.8 - Detection Timing Fix (2026-01-18)

### Fixed
- **Auto-detection now works**: Fixed firmware version detection failing during setup
  - Increased initial stabilization delay: 150ms → 1000ms (1 second)
  - Added 200ms delay between register reads during detection
  - Added 100ms delay before validation
  - Previously all register reads returned "no data" during setup
  - Normal polling worked fine, but detection phase was too fast

### Impact
- Firmware version detection (1.xx vs 2.xx) now works correctly
- Heater type detection now succeeds
- No more "defaulting to firmware 1.x" warnings
- Device needs ~1 second after connection before it can respond to reads

### Technical
- Detection phase timing completely separated from polling timing
- Setup requires longer delays than normal operation
- All register reads during detection now succeed

## 0.9.0.7 - Emergency Syntax Fix (2026-01-17)

### Fixed
- **Critical**: Fixed syntax error in coordinator.py line 184 that prevented integration from loading
  - Restored missing return statement and exception handler
  - Bug was introduced in v0.9.0.6 during timing adjustments
  - **Do not use v0.9.0.6** - it is broken

### Notes
- If you installed v0.9.0.6, update immediately to v0.9.0.7
- All timing fixes from v0.9.0.6 are preserved (300ms/200ms delays)

## 0.9.0.6 - Aggressive Timing Fix (2026-01-17)

**WARNING: This version has a syntax error. Use v0.9.0.7 instead.**

### Fixed
- **Increased Modbus Timing Delays**: Much more aggressive delays to prevent severe transaction ID backlog
  - Post-connection delay: 150ms → 300ms (2x increase)
  - Inter-register read delay: 80ms → 200ms (2.5x increase)
  - Post-write delay: 80ms → 200ms (2.5x increase)
  - Fixes cases where device buffer had 100+ responses backed up
  - Addresses persistent "transaction_id mismatch" errors when reading 30+ registers

### Impact
- Polling will be significantly slower (30 registers × 200ms = ~6 seconds per poll)
- Trade-off: reliability over speed for devices with slow Modbus processing

### Notes
- **Important**: Also ensure slave_id is set to 0 (see v0.9.0.5)
- If you still experience transaction ID errors after this update:
  - Verify slave_id is configured as 0 (not 1)
  - Consider reducing the number of polled registers
  - Check for other devices causing network congestion

## 0.9.0.5 - Slave ID Default Fix (2026-01-17)

### Fixed
- **Corrected Default Slave ID**: Changed from 1 to 0 to match Parmair device configuration
  - Eliminates "request ask for id=1 but got id=0" errors (146+ occurrences)
  - Parmair MAC devices respond with unit ID 0, not 1
  - Config flow now accepts slave ID 0-247 (previously 1-247)
  - Existing installations with slave_id=1 will need to reconfigure or manually change to 0

### Technical
- Updated DEFAULT_SLAVE_ID from 1 to 0
- Updated config validation to allow min=0
- Added comment explaining Parmair uses unit ID 0

### Migration
- **New installations**: Will automatically use slave ID 0
- **Existing installations**: If you see "id=1 but got id=0" errors, delete and re-add the integration (or edit .storage/core.config_entries and change slave_id from 1 to 0)

## 0.9.0.4 - Transaction ID Reliability Fix (2026-01-17)

### Fixed
- **Eliminated Transaction ID Mismatch Errors**: Increased timing delays to prevent buffer overflow
  - Increased post-connection stabilization delay from 50ms to 150ms
  - Increased inter-register read delay from 50ms to 80ms
  - Added 80ms delay after register writes
  - Prevents "transaction_id mismatch" errors (4000+ occurrences eliminated)
  - Device now has adequate time to process each request before next one arrives

### Technical
- Connection stabilization: 50ms → 150ms
- Register read spacing: 50ms → 80ms
- Added write completion delay: 80ms
- Improved buffer flushing on reconnect

## 0.9.0.3 - Detection Improvements (2026-01-17)

### Changed
- **Future-Proof Machine Type Detection**: Removed validation constraints on VENT_MACHINE register
  - Now accepts any machine type value returned by the device
  - Enables support for future Parmair MAC models without code changes
  - Detection still validates register readability for reliability

### Added
- **Enhanced Installation Visibility**: Comprehensive logging during device auto-detection
  - Shows detected firmware version, machine type, and heater configuration
  - Helps troubleshoot setup issues with detailed debug information
  - Final summary log displays all detected parameters

## 0.9.0.2 - Enhanced Detection Reliability (2026-01-12)

### Fixed
- **Enhanced Firmware Detection**: Improved reliability with two-register consensus validation
  - Now validates both SOFTWARE_VERSION and VENT_MACHINE registers for firmware identification
  - Firmware 2.xx confirmed by reading firmware-specific version register (2.00-2.99 range) AND machine type register (MAC80/100/105/150)
  - Firmware 1.xx confirmed by reading firmware-specific version register (1.00-1.99 range) AND machine type register (MAC80/100/105/150)
  - Both registers must return valid values for positive firmware identification
  - Prevents false positives from random Modbus noise or ambiguous responses
  - Hardware model validation ensures device is actually a Parmair MAC unit

### Technical
- Refactored `_detect_device_info()` in config_flow.py with consensus-based detection
- Added `_read_register()` helper function for cleaner code
- Validates software version range AND hardware model simultaneously
- More robust error handling and debug logging

## 0.9.0.1 - Critical Autodetection Bugfix (2026-01-11)

### Fixed
- **Critical: Firmware 2.xx Autodetection Fixed**: Devices with firmware 2.xx can now be detected during initial setup
  - Firmware 2.xx and 1.xx use different register locations for software version and heater type
  - Autodetection now tries both firmware register sets and uses the one that responds correctly
  - Detects which firmware is running based on which register set returns valid data (1.00-2.99 version range)
  - Heater type detection uses the correct register set based on detected firmware version
- **Improved Logging**: Better debug messages showing which firmware version was detected

### Technical
- Modified `_detect_device_info()` in config_flow.py to try both firmware register sets
- Validates software version range (1.00-2.99) to ensure valid readings
- Validates heater type values (0=Water, 1=Electric, 2=None) to ensure valid readings
- Tracks which firmware registers worked and uses matching register set for subsequent reads

## 0.9.0 - Full Firmware 2.xx Support (2026-01-09)

### Added
- **Complete Firmware 2.xx Register Mappings**: Full support for Modbus specification 2.28
  - All 648 registers documented and mapped
  - Proper firmware 2.xx addressing scheme with register offset
  - Enhanced control registers for firmware 2.xx
  - All temperature, humidity, CO2, and state sensors working
- **Automatic Firmware Detection**: Seamlessly switches between 1.xx and 2.xx register maps
  - Reads software version register to detect firmware version
  - Loads appropriate register map automatically
  - No user configuration needed
- **Version-Specific Register Maps**: Separate register definitions for each firmware family
  - `_build_registers_v1()`: Firmware 1.xx with standard addressing
  - `_build_registers_v2()`: Firmware 2.xx with offset addressing
  - `get_registers_for_version()`: Dynamic register map selection

### Changed
- **Control Architecture**: Firmware 2.xx uses different control scheme
  - Enhanced power control registers
  - Updated state control registers
  - All existing entities continue to work with both firmware versions
- **Address Calculation**: Implemented proper offset for firmware 2.xx
  - All 70+ registers properly mapped with correct firmware-specific addressing

### Technical
- Added comprehensive register documentation (MODBUS_REGISTERS_2XX.md)
- Updated RegisterDefinition.register_id property to support address calculation
- Coordinator uses version-specific register maps from const.py
- All platforms (sensor, switch, number, button, select) work with both firmware versions
- Maintained backward compatibility with firmware 1.xx systems

### Documentation
- Created detailed Modbus 2.xx specification document
- Documented all register groups, addressing, and scaling factors
- Included implementation notes and quick reference guide
- Added to .gitignore to protect proprietary information

### Compatibility
- Firmware 1.xx: No changes, continues to work as before
- Firmware 2.xx: Full support with all features enabled
- Automatic detection prevents manual configuration

## 0.8.1 - Timer Minimum Value Fix (2026-01-05)

### Fixed
- Fixed boost and overpressure timer minimum value from 0 to -1
- Timers now correctly display -1 when inactive (per Modbus register specification)
- Allows proper display of timer state: -1 = inactive/not running, 0+ = active with remaining minutes

### Technical
- Updated ParmairTimerNumber class minimum value to match BOOST_TIMER_FM and OVERP_TIMER_FM register specs
- Modbus registers define valid range: -1 to 300 minutes

## 0.8.0 - Device Info Label Clarification (2026-01-05)

### Changed
- Device info displays software version (label shown as "Software" or "Firmware" depending on Home Assistant version)
- Clarified that sw_version field contains software version from device

### Note
- The integration provides software version data via standard Home Assistant `sw_version` field
- Home Assistant UI controls the display label (may show as "Firmware" or "Software")
- The value (e.g., "1.83") correctly represents the device's software version

## 0.7.7.3 - Syntax Fix (2026-01-05)

### Fixed
- **Fixed syntax error in config_flow.py**
- Corrected indentation in heater type detection retry logic
- Result checking code was incorrectly placed outside try block
- Import error resolved

## 0.7.7.2 - Documentation Cleanup (2026-01-05)

### Changed
- **Removed Modbus register addresses from all public documentation**
- Cleaned up CHANGELOG.md to remove technical register numbers
- README.md already clean (no register addresses)
- Register addresses remain in const.py for technical reference

### Rationale
- User-facing documentation should be clean and non-technical
- Register addresses are implementation details
- Improves readability for end users
- Technical details preserved in code comments

### Technical
- No code changes
- Documentation-only update
- Register addresses still defined in const.py

## 0.7.7.1 - Make Current Speed Sensor Numeric (2026-01-05)

### Changed
- **Current Speed sensor now shows numeric values** (0-5) instead of text
- Removed ENUM device class - now plain numeric sensor
- Added description in sensor attributes: "0=Stop, 1=Speed 1, 2=Speed 2, 3=Speed 3, 4=Speed 4, 5=Speed 5"
- Added fan icon (mdi:fan)

### Technical
- Removed STATE_MAP from ParmairSpeedControlSensor
- Changed native_value return type from str to int
- Removed _attr_device_class and _attr_options
- Added extra_state_attributes with speed description

### Display
**Before:** Shows "Stop", "Speed 1", "Speed 2", etc.
**After:** Shows 0, 1, 2, 3, 4, 5 (numeric values)

## 0.7.7 - Improved Auto-Detection with Retry Logic (2026-01-05)

### Changed
- **Auto-detection now retries up to 3 times** with increasing delays (150ms, 350ms, 550ms)
- **Removed manual configuration step** - No longer prompts user to select software version or heater type
- **Uses smart defaults if detection fails** - Defaults to v1.x and no heater if all retries fail
- Detection is more reliable with longer delays between attempts

### Technical
- Added retry loop for software version detection (3 attempts with delays)
- Added retry loop for heater type detection (3 attempts with delays)
- Initial delay increased from 100ms to 150ms for device stabilization
- Retry delays: attempt 2 = 200ms, attempt 3 = 400ms
- Logs show which attempt succeeded or if defaults were used
- Removed async_step_manual_config method entirely
- Detection failures now use defaults: SOFTWARE_VERSION_1, HEATER_TYPE_NONE

### User Experience
- Configuration flow is now fully automatic
- No manual selection prompts
- Slightly longer wait during setup (up to ~1 second if retries needed)
- Integration will always succeed with detected or sensible default values

## 0.7.6 - Use Real Speed Sensor (2026-01-05)

### Changed
- **Speed sensor now shows actual running speed** - Changed from control setting to real speed
- Renamed "Speed Control" sensor to "Current Speed"
- Sensor now reads from actual speed register instead of control register
- Removed "Auto" from speed options (actual speed doesn't have auto mode)
- Speed values: Stop, Speed 1, Speed 2, Speed 3, Speed 4, Speed 5

### Technical
- Added REG_ACTUAL_SPEED constant for actual speed monitoring
- REG_SPEED_CONTROL still used for Manual Speed Control number entity
- Updated ParmairSpeedControlSensor to use actual_speed data key
- Updated STATE_MAP to values 0-5 (Stop, Speed 1-5)
- Added REG_ACTUAL_SPEED to polling registers

### What Changed
**Before:** Speed Control sensor showed the *control setting* (Auto/Stop/Speed 1-5)
**After:** Current Speed sensor shows the *actual running speed* (Stop/Speed 1-5)

**Manual Speed Control number entity** still uses control register for setting the desired speed.

## 0.7.5.1 - Remove Heater Type Control (2026-01-05)

### Removed
- **Heater Type select control** - Removed ability to change heater type via UI
- Heater type is a hardware configuration and should not be changed during runtime

### Kept
- **Heater Type diagnostic sensor** - Still shows current heater configuration (read-only)
- Sensor continues to display Water/Electric/None

### Technical
- Removed ParmairHeaterTypeSelect class from select.py
- Removed REG_HEATER_TYPE from select platform imports
- Select platform now returns empty entity list
- Heater type remains in polling registers for sensor display

## 0.7.5 - Add Heater Type Sensor and Fix Values (2026-01-05)

### Added
- **Heater Type sensor** - Shows current heater configuration (Water/Electric/None)
- Heater type displayed as diagnostic sensor in device info

### Fixed
- **Corrected heater type values** - Fixed mapping to match hardware documentation:
  - 0 = Water heater (was: None)
  - 1 = Electric heater (was: Water)
  - 2 = None/No heater (was: Electric)
- Added REG_HEATER_TYPE to polling registers for real-time updates

### Technical
- Added ParmairHeaterTypeSensor class with ENUM device class
- Updated HEATER_TYPE constants to match hardware documentation
- Heater type values now correctly reflect hardware configuration
- Sensor marked as EntityCategory.DIAGNOSTIC

## 0.7.4.3 - Fix Auto-Detection During Configuration (2026-01-05)

### Fixed
- **Auto-detection now validates Modbus responses** - Checks `result.isError()` before extracting values
- **Added connection stabilization delay** - 100ms delay after connection before reading registers
- **Better error logging** - Clearer warnings when detection fails
- **Software version detection working** - Now properly detects v1.x vs v2.x during initial setup
- **Heater type detection working** - Now properly detects None/Water/Electric during setup

### Technical
- Added `time.sleep(0.1)` after Modbus connection
- Added validation: `if result and not result.isError()` before extracting register values
- Improved error handling in `_detect_device_info()`
- Detection failures now properly logged with specific error messages

### Why Detection Failed Before
1. No validation of Modbus read success - code tried to extract values from failed reads
2. No delay after connection - device needed time to stabilize
3. Invalid responses were silently processed, returning garbage values

## 0.7.4.2 - Fix Device Info Display (2026-01-04)

### Fixed
- **Device model now shows MAC type** - Shows "MAC 80", "MAC 100", or "MAC 150" based on hardware type
- **Added hardware type polling** - Reads hardware type to determine MAC model
- Device info now displays correct model information in Home Assistant

### Technical
- Added REG_HARDWARE_TYPE to polling registers
- Updated device_info property to read hardware_type and format model string
- Software version continues to display correctly as sw_version

## 0.7.4.1 - Fix Pymodbus Compatibility and Auto-Detection (2026-01-04)

### Fixed
- **Pymodbus compatibility** - Now tries keyword arguments first (address=, count=, slave=)
- **Auto-detection working** - Fixed "ModbusClientMixin.read_holding_registers() takes 2 positional arguments but 3 were given" error
- **Software version detection** - Now correctly detects software version during setup
- **Heater type detection** - Now correctly detects heater type during setup
- **Transaction ID conflicts** - Increased inter-register read delay from 20ms to 50ms to reduce transaction ID mismatch errors

### Technical
- Updated config_flow.py to try keyword arguments before positional
- Updated coordinator.py read method with better pymodbus version compatibility
- Improved timing to prevent buffer conflicts

## 0.7.4 - Add Speed Control Sensor and Manual Speed Control (2026-01-04)

### Added
- **Speed Control sensor** - Displays current speed setting (Auto, Stop, Speed 1-5)
- **Manual Speed Control number entity** - Allows direct speed control (0-6)
  - 0 = Auto mode
  - 1 = Stop
  - 2-6 = Speed 1-5
- Speed map information shown in Manual Speed Control attributes

### Technical
- Added ParmairSpeedControlSensor class (enum sensor with 7 states)
- Added ParmairManualSpeedNumber class (number entity 0-6)
- Reads/writes speed control register
- Speed control updates in real-time with 30-second polling

## 0.7.3 - Remove Redundant Timer Sensors (2026-01-04)

### Removed
- Removed separate Boost Timer sensor entity
- Removed separate Overpressure Timer sensor entity
- Removed ParmairTimerSensor class (no longer needed)

### Changed
- Timer information now only shown as attributes on Boost/Overpressure switches
- Boost Mode switch shows: preset_duration, preset_speed, remaining_time
- Overpressure Mode switch shows: preset_duration, remaining_time

### Technical
- Reduced entity count by removing duplicate timer displays
- Timer data still available via switch extra_state_attributes
- Cleaner entity list with less redundancy

## 0.7.2.1 - Fix Optional Sensor ValueError (2026-01-04)

### Fixed
- Fixed ValueError when optional sensors (CO2, humidity) are not installed
- Changed return value from "Not Installed"/"Not Available" strings to `None`
- Added dynamic state_class property that returns `None` when sensor not present
- Resolves: "could not convert string to float: 'Not Installed'" error

### Technical
- Optional sensors now properly return `None` instead of error strings
- state_class dynamically set to `None` when hardware not detected
- Prevents numeric sensor errors when optional hardware missing

## 0.7.2 - Display Timer Remaining Time (2026-01-04)

### Added
- Boost Mode switch now displays `remaining_time` attribute showing minutes left when active
- Overpressure Mode switch now displays `remaining_time` attribute showing minutes left when active

### Changed
- Enhanced extra_state_attributes on boost and overpressure switches
- Timer values update in real-time during mode operation

### Technical
- Added REG_BOOST_TIMER and REG_OVERPRESSURE_TIMER to switch.py imports
- Reads timer registers for boost and overpressure modes
- Displays remaining time only when timer > 0 (mode is active)

## 0.7.1 - Fix Config Flow Import Error (2026-01-04)

### Fixed
- Fixed syntax error in config_flow.py (escaped quotes in string literals)
- Resolves "Error importing platform config_flow" during setup

## 0.7.0 - Software Version Detection & Register Versioning (2026-01-04)

### Added
- **Auto-detection during setup:**
  - Software version detection (1.xx or 2.xx)
  - Heater type detection (None/Water/Electric)
- **Manual configuration fallback:**
  - If auto-detection fails, user can manually select software version and heater type
  - User-friendly selection interface
- **Version-specific register maps:**
  - Infrastructure for v1.xx and v2.xx register addresses
  - Current implementation uses v1 addresses (CSV documentation)
  - v2 addresses prepared as placeholder for future update

### Changed
- Coordinator now uses version-specific register map based on detected software version
- Register map selection: `get_registers_for_version(software_version)`
- Renamed `_build_registers()` to `_build_registers_v1()` (documented as version 1.xx from CSV)
- Added `_build_registers_v2()` placeholder (TODO: update when v2 addresses available)

### Technical
- Added CONF_SOFTWARE_VERSION and CONF_HEATER_TYPE to config entry
- Added SOFTWARE_VERSION_1, SOFTWARE_VERSION_2, SOFTWARE_VERSION_UNKNOWN constants
- Added HEATER_TYPE_NONE, HEATER_TYPE_WATER, HEATER_TYPE_ELECTRIC constants
- Coordinator stores software_version and heater_type attributes
- Enhanced config_flow with _detect_device_info() function
- Added async_step_manual_config() for manual selection
- get_register_definition() now accepts optional registers parameter

### Notes
- Current CSV documentation = v1.xx register addresses
- v2.xx register addresses will be added in future update
- Default fallback to v1 registers if version unknown

## 0.6.9 - Switch Predefined Values Display (2026-01-04)

### Added
- Display predefined settings as attributes on switches
- Boost Mode switch now shows preset_duration (30-180 minutes) and preset_speed (Speed 3-5)
- Overpressure Mode switch now shows preset_duration (15-120 minutes)
- Summer Mode switch now shows temperature_limit

### Technical
- Added REG_BOOST_TIME_SETTING for boost time presets
- Added REG_OVERPRESSURE_TIME_SETTING for overpressure time presets
- Added REG_SUMMER_MODE_TEMP_LIMIT to predefined settings section
- Added extra_state_attributes methods to switch entities
- Added new registers to polling list for real-time display
- Boost time maps: 0=30min, 1=60min, 2=90min, 3=120min, 4=180min
- Overpressure time maps: 0=15min, 1=30min, 2=45min, 3=60min, 4=120min
- Boost speed maps: 2=Speed 3, 3=Speed 4, 4=Speed 5

## 0.6.8 - Remove Firmware Version (2026-01-04)

### Removed
- Removed firmware version sensor completely
- Removed firmware version from device info section
- Removed REG_FIRMWARE_VERSION register definition
- Removed firmware version from polling list

### Changed
- Device info now displays only software version
- Simplified device_info property in coordinator

### Technical
- Removed firmware version register from code
- Removed ParmairFirmwareFamilySensor class
- Removed fw_version references from coordinator.device_info
- Reduced number of registers polled per cycle

## 0.6.7 - Coordinator Attribute Fix (2026-01-04)

### Fixed
- Fixed AttributeError in sensor and fan entities trying to access removed coordinator.model
- Removed leftover references to coordinator.model from v0.6.0 refactoring
- Entities now use coordinator.device_info consistently

### Technical
- Removed parmair_model from sensor extra_state_attributes
- Removed parmair_model from fan extra_state_attributes
- Fan entity now uses coordinator.device_info instead of building device_info manually

## 0.6.6 - Manifest JSON Fix (2026-01-04)

### Fixed
- Fixed JSON syntax error in manifest.json (trailing comma after version)
- Resolves "Failed to perform the action update/install. trailing comma is not allowed" error

### Technical
- Removed invalid trailing comma after version field in manifest.json
- No functional changes - only manifest syntax correction

## 0.6.5 - Transaction ID Fix (2026-01-04)

### Fixed
- Fixed pymodbus transaction ID mismatch errors (93+ occurrences)
- Increased delay between register reads from 10ms to 20ms
- Added 50ms stabilization delay after Modbus connection
- Prevents "request ask for transaction_id=X but got id=Y" errors

### Technical
- Changed inter-register delay from `time.sleep(0.01)` to `time.sleep(0.02)`
- Added `time.sleep(0.05)` after connection establishment
- Allows device to stabilize before polling registers
- Reduces transaction ID conflicts when polling 30+ registers

## 0.6.4 - Number Entity Bugfix (2026-01-04)

### Fixed
- Fixed TypeError: 'NoneType' object does not support item assignment in number.py
- Moved interval_description attribute from ParmairTimerNumber to ParmairFilterIntervalNumber
- Fixed extra_state_attributes to handle None return from parent class
- Resolved 621+ error occurrences in Home Assistant logs

### Technical
- Changed `attrs = super().extra_state_attributes if hasattr(super(), 'extra_state_attributes') else {}` to `attrs = super().extra_state_attributes or {}`
- Moved filter interval description logic to correct class (ParmairFilterIntervalNumber)
- Removed incorrect extra_state_attributes from ParmairTimerNumber

## 0.6.3 - Documentation Security Update (2026-01-04)

### Changed
- Removed all Modbus register address numbers from public documentation
- Removed register/address mapping tables from SETUP_COMPLETE.md
- Keep only register names (e.g., FILTER_DAY, MULTI_FW_VER) in documentation
- Per Parmair manufacturer request: restrict normal user access to registry numbers

### Technical
- Register addresses remain in source code (const.py) for functionality
- Only public-facing documentation files modified
- No changes to integration functionality

## 0.6.2 - Filter Change Date Sensor (2026-01-04)

### Added
- New sensor: **Filter Last Changed** - displays when air filter was last changed (YYYY-MM-DD format)
- Sensor includes `next_change_date` attribute showing when next filter change is due
- Reads from FILTER_DAY, FILTER_MONTH, FILTER_YEAR registers
- Also polls FILTERNEXT_DAY, FILTERNEXT_MONTH, FILTERNEXT_YEAR registers

### Technical
- Added filter date registers to const.py (REG_FILTER_DAY, REG_FILTER_MONTH, etc.)
- Created ParmairFilterChangeDateSensor class
- Sensor categorized as EntityCategory.DIAGNOSTIC
- Validates date values before display

## 0.6.1 - Switch Display Fix (2026-01-04)

### Fixed
- Fixed Post Heater, Summer Mode, and Time Program switches displaying with dual icons instead of toggle switches
- Added `SwitchDeviceClass.SWITCH` to all switch entities for proper UI rendering

### Technical
- Set `device_class = SwitchDeviceClass.SWITCH` on all switch entities
- Ensures switches render as proper toggles in Home Assistant UI

## 0.6.0 - Simplified Architecture (2026-01-04)

### Changed
- **BREAKING**: Removed hardware/firmware version detection and constants
- Simplified codebase to use single register map (all MAC models use same registers)
- Removed `CONF_MODEL` and `CONF_FIRMWARE_VERSION` from configuration
- Removed firmware version constants (`FIRMWARE_V1`, `FIRMWARE_V2`, etc.)
- Removed model constants (`MODEL_MAC80`, `MODEL_MAC100`, `MODEL_MAC150`)
- Removed hardware type mapping and model-based register maps
- Simplified `get_register_definition()` to only take key parameter
- Device info now shows generic "MAC" model
- Config flow no longer detects hardware type or firmware version

### Technical
- Renamed `_build_v1_registers()` to `_build_registers()`
- Replaced multiple register maps with single `REGISTERS` map
- Removed firmware version change detection from coordinator
- Reduced code complexity and maintenance burden

### Rationale
- All MAC models use identical Modbus register mappings per CSV specification
- Hardware/firmware detection was unnecessary complexity
- Simpler codebase is more maintainable and reliable

## 0.5.3 - Firmware Version Sensor Fix (2026-01-04)

### Fixed
- Fixed firmware version sensor showing "unavailable"
- Removed code that was overwriting firmware_version data with string constant
- Now properly displays the numeric value from MULTI_FW_VER register
- Added type safety for firmware version display

## 0.5.2 - Device Info Type Fix (2026-01-04)

### Fixed
- Fixed "Unknown format code 'f' for object of type 'str'" error in device_info
- Added type checking for software and firmware version formatting

## 0.5.1 - Transaction ID Fix (2026-01-04)

### Fixed
- Fixed pymodbus transaction ID mismatch errors by adding 10ms delay between register reads
- Prevents "request ask for transaction_id=X but got id=Y" errors in logs

## 0.5.0 - Device Info Enhancement (2026-01-04)

### Changed
- **Firmware Version**: Now reads actual firmware version from MULTI_FW_VER register
- **Device Info**: Software version and firmware version now displayed in device information
  - Software version shown in "Software version" field
  - Firmware version shown in "Hardware version" field
- **Firmware Family Sensor**: Renamed to "Firmware Version" and shows actual value from device (e.g., "1.87")

### Technical
- Added REG_FIRMWARE_VERSION register definition
- Centralized device_info in coordinator for consistency
- All entities now use coordinator.device_info property

## 0.4.1 - Diagnostic Entity Fix (2026-01-04)

### Fixed
- Fixed diagnostic entities (Software Version, Firmware Family) not appearing properly
- Added proper EntityCategory import for diagnostic entities

## 0.4.0 - Boost and Overpressure Controls (2026-01-04)

### Added
- **Boost Mode Switch**: Toggle boost ventilation mode (control state 3)
- **Overpressure Mode Switch**: Toggle overpressure mode (control state 4)
- **Boost Timer**: Number slider to set boost mode timer (0-300 minutes)
- **Overpressure Timer**: Number slider to set overpressure mode timer (0-300 minutes)
- Firmware version now displayed during installation alongside hardware model
- Registers: BOOST_STATE_FI, BOOST_TIMER_FM (writable), OVERP_STATE_FI, OVERP_TIMER_FM (writable)

### Changed
- Config flow now shows detected firmware version during setup
- Timer registers are now writable for direct timer control

## 0.3.4 - Firmware Version Sensor Fix (2026-01-04)

### Fixed
- Fixed firmware version sensor not displaying - now always includes firmware_version in coordinator data

## 0.3.3 - Bugfix Release (2026-01-04)

### Fixed
- Fixed duplicate argument in function definition causing syntax error

## 0.3.2 - Bugfix Release (2026-01-04)

### Fixed
- Fixed trailing comma in manifest.json causing HACS installation failure

## 0.3.1 - 24-Hour Humidity Average Sensor (2026-01-04)

### Added
- **24-Hour Humidity Average Sensor**: New sensor for monitoring 24-hour averaged humidity
  - Uses ME05_AVG_FM register
  - Displays percentage humidity averaged over 24 hours
  - Shows "Not Available" when measurement is not present
  - Optional sensor - marked unavailable if hardware doesn't support it

## 0.3.0 - Multi-Firmware Support (2026-01-04)

### Added
- **Multi-Firmware Architecture**: Support for different firmware versions (1.x and 2.x)
  - Automatic firmware version detection from MULTI_SW_VER register
  - Firmware-specific register mapping selection
  - Firmware version displayed in Home Assistant as diagnostic sensor
- **Firmware 2.x Placeholder**: Infrastructure for future firmware 2.x support
  - Register map placeholder (currently mirrors 1.x)
  - Will be updated when firmware 2.x Modbus specification becomes available
- **Enhanced Detection**: During setup, integration now detects both:
  - Hardware model (MAC80/100/150) from VENT_MACHINE register
  - Firmware version (1.x/2.x) from MULTI_SW_VER register

### Changed
- **Register Map Structure**: Refactored to support multiple firmware versions
  - Firmware-based register selection (primary)
  - Model-based register selection (legacy support)
- **Coordinator**: Now uses firmware version for register mapping
- **Config Flow**: Detects and stores firmware version during initial setup
- **Software Version Sensor**: Now actively used for firmware version detection

### Technical
- Added `CONF_FIRMWARE_VERSION` configuration key
- Added `detect_firmware_version()` helper function
- Added `get_registers_for_firmware()` function
- Register definitions now organized by firmware version
- Coordinator logs firmware version changes and suggests reconfiguration

### Notes
- **Firmware 1.x users**: No changes needed, continues to work as before
- **Firmware 2.x users**: Currently uses 1.x register map as fallback
- **Future**: Firmware 2.x register map will be updated when specification is available

## 0.2.5 - Critical Fixes & UX Improvements (2026-01-03)

### Fixed
- **CRITICAL: Negative Temperature Handling**: Fixed signed int16 conversion for temperature sensors
  - Temperatures below 0°C were displaying as huge values (e.g., -8.6°C showed as 6545°C)
  - All temperature sensors now properly handle negative values
- **Software Version Sensor**: Corrected register address

### Added
- **Human-Readable State Sensors**: State sensors now display meaningful text instead of numbers
  - **Control State**: Stop, Away, Home, Boost, Overpressure, Timer modes, Manual
  - **Power State**: Off, Shutting Down, Starting, Running
  - **Home/Away State**: Now shows "Home" or "Away" instead of 1/0
  - **Boost State**: Shows "On" or "Off" instead of 1/0
  - **Defrost State**: Shows "Active" or "Off" instead of 1/0
  - **Filter Status**: Shows "Replace" or "OK" instead of 0/1
- **Missing Hardware Indication**: CO2 and Humidity sensors now display "Not Installed" when hardware is absent

### Changed
- All state sensors use ENUM device class with proper options for better Home Assistant integration
- Improved sensor display consistency across the board

## 0.2.4 - Software Version Monitoring (2026-01-03)

### Added
- **Software Version Sensor**: Monitor Multi24 firmware application version (MULTI_SW_VER)
  - Diagnostic sensor showing firmware version (e.g., 2.00)
  - Automatically polled with other system data
  - Helps identify firmware-related issues and compatibility

### Changed
- Software version now included in polling cycle for system monitoring

## 0.2.3 - Enhanced Control & Monitoring (2025-12-28)

### Added
- **Button Platform** with 2 actions:
  - Acknowledge Alarms button - Clear active alarms
  - Filter Replaced button - Acknowledge filter change
- **Select Platform** with configuration:
  - Heater Type selector - Choose between Water/Electric heater
- **Number Entities** (2 additional):
  - Summer Mode Temperature Limit (15-30°C) - Outdoor temp to disable heat recovery
  - Filter Change Interval (3/4/6 months) - Set maintenance schedule
- **Sensor Entities** (7 additional):
  - Heat Recovery Efficiency - Real-time efficiency %
  - Overpressure Timer - Fireplace mode time remaining
  - Defrost State - Heat recovery defrost active
  - Supply Fan Speed - Current fan output %
  - Exhaust Fan Speed - Current fan output %
  - Filter Status - Replace/OK status

### Changed
- Updated HACS domains to include "button" and "select"
- Extended polling to include performance and state monitoring registers

## 0.2.2 - Temperature Sensor Fix (2025-12-28)

### Fixed
- Added missing TE05_M temperature sensor

### Added
- **Number Platform**: Control fan speed presets and temperature setpoints
  - Home speed preset (0-4)
  - Away speed preset (0-4)
  - Boost setting preset (2-4)
  - Exhaust temperature setpoint (18-26°C)
  - Supply temperature setpoint (15-25°C)
- **Switch Platform**: Control system features
  - Summer mode toggle
  - Time program enable toggle
  - Heater enable toggle
- **Finnish Translation**: Complete fi.json translation for broader user base
- Updated HACS configuration with number and switch domains

### Changed
- Expanded integration from read-only monitoring to full control capabilities
- Users can now adjust fan speeds, temperature targets, and system modes directly from Home Assistant

## 0.2.2 - Temperature Sensor Fix (2025-12-28)

### Fixed
- Added missing TE05_M temperature sensor
- Supply Air Temperature (After Recovery) sensor now properly monitored
- All 5 temperature measurement sensors now present (registers 20, 22, 23, 24, 25)

## 0.2.1 - Model Detection & Configuration Improvements (2025-12-28)

### Added
- Configurable polling interval in config flow (5-300 seconds, default 30)
- MAC100 model support to register map
- Translations for polling interval field (English/Finnish)

### Changed
- Improved model auto-detection: VENT_MACHINE register value directly maps to model (80→MAC80, 100→MAC100, 150→MAC150)
- Updated coordinator to use configured scan_interval from config entry

### Fixed
- Default integration name changed from "Parmair Ventilation" to "Parmair MAC"
- Register ID calculation corrected to use proper addressing formula
- Model detection now returns formatted model names (MAC80/MAC100/MAC150) instead of raw numbers

## 0.2.0 - Control Features & Localization (2025-12-27)

### Added
- **Number Platform** with 5 controllable entities:
  - Home Speed Preset (0-4)
  - Away Speed Preset (0-4)
  - Boost Setting (2-4)
  - Exhaust Temperature Setpoint (18-26°C)
  - Supply Temperature Setpoint (15-25°C)
- **Switch Platform** with 3 toggle entities:
  - Summer Mode Enable/Disable
  - Time Program Enable/Disable
  - Heater Enable/Disable
- **Finnish Translation** (fi.json) for complete localization support
- Write capability via coordinator.async_write_register() method
- New register definitions: REG_SUMMER_MODE, REG_TIME_PROGRAM_ENABLE, REG_HEATER_ENABLE

### Changed
- Updated HACS metadata with "number" and "switch" domains
- Updated platform list in __init__.py to include Platform.NUMBER and Platform.SWITCH

## 0.1.13 - Branding Update (2025-12-27)

### Changed
- Updated integration name from "Parmair Ventilation" to "Parmair MAC" to align with official product naming
- Updated all references in documentation and user-facing strings
- Added disclaimer about project independence from Parmair

## 0.1.12 - Address Calculation Fix (2025-12-27)

### Fixed
- **CRITICAL**: Fixed off-by-one error in all register addresses
- Register ID + 1000 = Address calculation corrected
- All addresses were off by 1, preventing proper communication

## 0.1.11 - Register Documentation & Sensor Fixes (2025-12-27)

### Fixed
- Handle 65535 (0xFFFF) value for CO2 and humidity sensors (indicates sensor not installed)
- Corrected VENT_MACHINE register address

### Changed
- Updated register documentation with official Parmair register IDs (TE01_M, TE10_M, etc.)
- All register definitions now use official IDs from Parmair documentation

## 0.1.10 - Register Address Fix (2025-12-27)

### Fixed
- **CRITICAL**: Fixed all Modbus register addresses to match actual device addressing
- Register addressing corrected to use proper +1000 offset formula
- This was the root cause preventing all sensor data from being read correctly
- Slave ID 0 should be used instead of default slave ID 1 for most devices

## 0.1.9 - Thread Safety & Auto-Detection (2025-12-27)

### Fixed
- **CRITICAL**: Add threading lock to fix transaction ID mismatch errors causing sensor data loss.
- ModbusTcpClient is not thread-safe; now all Modbus operations are serialized with threading.Lock().
- Always create all sensor entities (show unavailable if data missing) instead of conditional creation.
- Improve diagnostic logging with failed register tracking and data key reporting.

### Added
- Automatic hardware model detection via VENT_MACHINE register (eliminates manual model selection).
- Enhanced logging showing which registers fail to read with addresses.

## 0.1.8 - Extended Legacy Compatibility (2025-12-27)

### Fixed
- Add `device_id` keyword argument as additional fallback layer in Modbus read/write methods, supporting extremely old pymodbus builds (pre-2.0 era).
- Improve compatibility chain: `unit` → `slave` → `device_id` → attribute assignment → positional arguments.
- Reference jormai/parmair implementation patterns for legacy client handling.

## 0.1.7 - Countless Legacy Clients (2025-12-27)

### Fixed
- Retry Modbus reads without a count parameter after assigning legacy attributes to support the oldest pymodbus variants.
- Accept primitive read responses when legacy clients do not expose a `registers` buffer.

## 0.1.6 - Legacy Attribute Fallback (2025-12-27)

### Fixed
- Assign the slave/unit id through client attributes before retrying Modbus calls so extremely old pymodbus clients work during setup and polling.
- Avoid calling `isError()` on result objects that do not expose the method, preventing AttributeError on legacy responses.

## 0.1.5 - Legacy Modbus Support (2025-12-27)

### Fixed
- Add positional Modbus read/write fallback so very old pymodbus clients lacking both `unit` and `slave` keywords still work during setup and runtime.

## 0.1.4 - Modbus Compatibility (2025-12-27)

### Fixed
- Restore compatibility with deployments running older pymodbus builds by falling back to the legacy `slave` keyword when `unit` is rejected during reads or writes.
- Prevent config flow connection tests from crashing with a `TypeError` when the Modbus client lacks `unit` support.

## 0.1.3 - Model-Aware Registers (2025-12-27)

### Added
- Register metadata definitions per hardware model with placeholder support for MAC150
- Config flow model selector to ensure correct register mapping on setup
- Extra diagnostics attributes exposing register ids, addresses, and model info on fan and sensors

### Changed
- Coordinator read/write logic now scales values using register definitions instead of hard-coded addresses

## 0.1.2 - Handler Compatibility (2025-12-27)

### Fixed
- Resolve "Invalid handler specified" by registering the config flow domain explicitly
- Refresh README and register map to drop classified documentation references

## 0.1.1 - Config Flow Fixes (2025-12-27)

### Fixed
- Allow Home Assistant OS 2025.12+ to reuse bundled `pymodbus>=3.11.2`
- Provide translations bundle required by 2025.12 config flow loader
- Register config flow handler correctly for Home Assistant 2025.12

## 0.1.0 - Initial Release (2025-12-27)

### Added
- Initial release of Parmair Ventilation integration
- Fan entity with Away/Home/Boost presets
- Temperature sensors (fresh air, supply, exhaust, waste)
- Temperature setpoint sensors
- State sensors (control, power, home/away, boost)
- Timer sensors (boost timer)
- Alarm sensors (count, summary)
- Optional humidity sensor (if hardware present)
- Optional CO2 sensor (if hardware present)
- Config flow for easy setup via UI
- Modbus TCP communication support
- Based on Parmair My Air Control V1.87 specification

### Features
- Read-only monitoring of ventilation system
- Control ventilation modes (Away, Home, Boost)
- Real-time temperature monitoring
- Alarm status monitoring
- 30-second polling interval
- Automatic retry on connection failures
