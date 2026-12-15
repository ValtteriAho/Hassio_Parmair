/**
 * Translations dictionary for Parmair MAC card.
 * Base and fallback language is English ("en").
 * Home Assistant user language ("fi", etc.) is dynamically mapped.
 */
const TRANSLATIONS = {
  en: {
    fresh_air: "Outdoor Air",
    exhaust_air: "Extract Air",
    supply_air: "Supply Air",
    waste_air: "Waste Air",
    heat_recovery: "Heat Recovery",
    hr_abbr: "HR",
    temperature: "Temperature",
    heater: "Heater",
    supply_fan: "Supply Fan",
    exhaust_fan: "Extract Fan",
    power: "Power",
    energy: "Energy",
    energy_today: "Today",
    filter: "Filter",
    speed: "Speed",
    away: "Away",
    home: "Home",
    boost: "Boost",
    sauna: "Sauna",
    fireplace: "Fireplace",
    off: "Off",
    replace: "Replace",
    ok: "OK",
    tip_humidity: "Click to open humidity sensor details",
    tip_co2: "Click to open CO2 sensor details",
    tip_season: "Click to open season details",
    tip_defrost: "Click to open defrost details",
    tip_speed: "Click to open speed details",
    tip_status: "Click to open status details",
    tip_exhaust_fan: "Click to open extract fan details",
    tip_supply_fan: "Click to open supply fan details",
    season_winter: "Winter",
    season_mid_season: "Mid-season",
    season_summer: "Summer",
    defrost_active: "Defrost",
    mode_away: "Away",
    mode_home: "Home",
    mode_boost: "Boost",
    mode_sauna: "Sauna",
    mode_fireplace: "Fireplace",
    mode_off: "Off",
    mode_stop: "Stop",
    mode_summer_cooling: "Summer Cooling",
    mode_summer: "Summer Cooling",
    mode_co2_boost: "CO2 Boost",
    mode_humidity_boost: "Humidity Boost",
    mode_defrost: "Defrost",
    mode_cold_lowspeed: "Cold Lowspeed",
    editor_title: "Parmair MAC Card",
    editor_desc: "This card automatically connects all sensors and operating modes of your installed Parmair MAC unit. No additional configuration needed!",
    confirm_filter_reset: "Acknowledge filter replacement?",
    btn_acknowledge: "Acknowledge",
    filter_acknowledged: "Acknowledged!",
  },
  fi: {
    fresh_air: "Ulkoilma",
    exhaust_air: "Poistoilma",
    supply_air: "Tuloilma",
    waste_air: "Jäteilma",
    heat_recovery: "Talteenotto",
    hr_abbr: "LTO",
    temperature: "Lämpötila",
    heater: "Lämmitin",
    supply_fan: "Tulopuhallin",
    exhaust_fan: "Poistopuhallin",
    power: "Ottoteho",
    energy: "Energia",
    energy_today: "Tänään",
    filter: "Suodatin",
    speed: "Nopeus",
    away: "Poissa",
    home: "Kotona",
    boost: "Tehostus",
    sauna: "Sauna",
    fireplace: "Takka",
    off: "Pois päältä",
    replace: "Vaihda",
    ok: "OK",
    tip_humidity: "Klikkaa avataksesi kosteusanturin tiedot",
    tip_co2: "Klikkaa avataksesi CO2-anturin tiedot",
    tip_season: "Klikkaa avataksesi kausitiedot",
    tip_defrost: "Klikkaa avataksesi sulatuksen tiedot",
    tip_speed: "Klikkaa avataksesi anturitiedot",
    tip_status: "Klikkaa avataksesi tilatiedot",
    tip_exhaust_fan: "Klikkaa avataksesi poistopuhaltimen tiedot",
    tip_supply_fan: "Klikkaa avataksesi tulopuhaltimen tiedot",
    season_winter: "Talvi",
    season_mid_season: "Välikausi",
    season_summer: "Kesä",
    defrost_active: "Sulatus",
    mode_away: "Poissaolo",
    mode_home: "Koti",
    mode_boost: "Tehostus",
    mode_sauna: "Sauna",
    mode_fireplace: "Takka",
    mode_off: "Pois päältä",
    mode_stop: "Pysäytetty",
    mode_summer_cooling: "Kesäjäähdytys",
    mode_summer: "Kesäjäähdytys",
    mode_co2_boost: "CO2-tehostus",
    mode_humidity_boost: "Kosteustehostus",
    mode_defrost: "Sulatus",
    mode_cold_lowspeed: "Talvitehonpudotus",
    editor_title: "Parmair MAC -kortti",
    editor_desc: "Tämä kortti yhdistää automaattisesti kaikki asennetun Parmair MAC -laitteesi anturit ja käyttötilat. Lisäasetuksia ei tarvita!",
    confirm_filter_reset: "Kuittaa suodattimien vaihto tehdyksi?",
    btn_acknowledge: "Kuittaa",
    filter_acknowledged: "Kuitattu!",
  },
};

class ParmairMacCard extends HTMLElement {
  set hass(hass) {
    this._hass = hass;
    if (!this.content) {
      this.initCard();
    }
    this.updateCard();
  }

  setConfig(config) {
    if (!config) {
      throw new Error("Invalid configuration");
    }
    this._config = config;
    if (!this.content) {
      this.initCard();
    }
  }

  connectedCallback() {
    if (!this.content) {
      this.initCard();
    }
    if (this._hass) {
      this.updateCard();
    }
  }

  getCardSize() {
    return 6;
  }

  static async getConfigElement() {
    return document.createElement("parmair-mac-card-editor");
  }

  static getStubConfig() {
    return {
      type: "custom:parmair-mac-card",
      name: "Parmair MAC",
    };
  }

  initCard() {
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
    }
    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          font-family: var(--ha-card-font-family, inherit);
        }
        ha-card {
          background: var(--ha-card-background, var(--card-background-color, white));
          color: var(--primary-text-color, #212121);
          border-radius: var(--ha-card-border-radius, 12px);
          box-shadow: var(--ha-card-box-shadow, none);
          border: var(--ha-card-border-width, 1px) solid var(--ha-card-border-color, var(--divider-color, rgba(125, 125, 125, 0.15)));
          overflow: hidden;
          padding: 16px;
          position: relative;
          container-type: inline-size;
          container-name: parmair-card;
        }
        .header {
          display: flex;
          flex-direction: column;
          gap: 8px;
          margin-bottom: 12px;
        }
        .header-top {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 8px;
          flex-wrap: nowrap;
        }
        .brand {
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 18px;
          font-weight: 700;
          letter-spacing: 0.4px;
          color: var(--primary-text-color, #212121);
          min-width: 0;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .brand ha-icon {
          color: var(--primary-color, #03a9f4);
          --mdc-icon-size: 22px;
          flex-shrink: 0;
        }
        .model-badge {
          color: var(--primary-color, #03a9f4);
          font-weight: 700;
        }
        .header-primary {
          display: flex;
          gap: 6px;
          align-items: center;
          flex-shrink: 0;
        }
        .header-sub {
          display: flex;
          gap: 6px;
          align-items: center;
          flex-wrap: wrap;
        }
        .chip {
          padding: 4px 11px;
          border-radius: 20px;
          font-size: 13px;
          font-weight: 700;
          display: flex;
          align-items: center;
          gap: 4px;
          white-space: nowrap;
        }
        .chip-humidity {
          background: rgba(6, 182, 212, 0.16);
          border: 1.5px solid #06b6d4;
          color: #0891b2;
        }
        .theme-dark .chip-humidity {
          color: #22d3ee;
        }
        .chip-co2 {
          background: rgba(16, 185, 129, 0.16);
          border: 1.5px solid #10b981;
          color: #059669;
        }
        .theme-dark .chip-co2 {
          color: #34d399;
        }
        .chip-season-winter {
          background: rgba(56, 189, 248, 0.16);
          border: 1.5px solid #38bdf8;
          color: #0284c7;
        }
        .theme-dark .chip-season-winter {
          color: #7dd3fc;
        }
        .chip-season-mid {
          background: rgba(148, 163, 184, 0.18);
          border: 1.5px solid #94a3b8;
          color: #475569;
        }
        .theme-dark .chip-season-mid {
          color: #cbd5e1;
        }
        .chip-season-summer {
          background: rgba(245, 158, 11, 0.16);
          border: 1.5px solid #f59e0b;
          color: #b45309;
        }
        .theme-dark .chip-season-summer {
          color: #fbbf24;
        }
        .status-pill {
          background: var(--primary-color, #03a9f4);
          border: 1.5px solid var(--primary-color, #03a9f4);
          color: var(--text-primary-color, #ffffff);
          padding: 5px 12px;
          border-radius: 20px;
          font-size: 13.5px;
          font-weight: 700;
          white-space: nowrap;
          transition: all 0.2s ease;
        }
        .status-pill.status-boost-humidity {
          background: rgba(6, 182, 212, 0.22);
          border: 1.5px solid #06b6d4;
          color: #0891b2;
        }
        .theme-dark .status-pill.status-boost-humidity {
          color: #22d3ee;
        }
        .status-pill.status-boost-co2 {
          background: rgba(16, 185, 129, 0.22);
          border: 1.5px solid #10b981;
          color: #059669;
        }
        .theme-dark .status-pill.status-boost-co2 {
          color: #34d399;
        }
        .status-pill.status-summer {
          background: rgba(14, 165, 233, 0.22);
          border: 1.5px solid #0ea5e9;
          color: #0284c7;
        }
        .theme-dark .status-pill.status-summer {
          color: #38bdf8;
        }
        .status-pill.status-defrost {
          background: rgba(245, 158, 11, 0.22);
          border: 1.5px solid #f59e0b;
          color: #b45309;
        }
        .theme-dark .status-pill.status-defrost {
          color: #fbbf24;
        }
        .status-pill.status-cold {
          background: rgba(56, 189, 248, 0.22);
          border: 1.5px solid #38bdf8;
          color: #0284c7;
        }
        .theme-dark .status-pill.status-cold {
          color: #7dd3fc;
        }
        .speed-badge {
          background: rgba(var(--rgb-primary-text-color, 125, 125, 125), 0.06);
          border: 1.5px solid var(--ha-card-border-color, var(--divider-color, rgba(125, 125, 125, 0.15)));
          color: var(--primary-text-color, #212121);
          padding: 5px 11px;
          border-radius: 20px;
          font-size: 13.5px;
          font-weight: 700;
          display: flex;
          align-items: center;
          gap: 4px;
          white-space: nowrap;
        }
        .clickable-badge {
          cursor: pointer;
          transition: opacity 0.15s ease, filter 0.15s ease;
        }
        .clickable-badge:hover {
          opacity: 0.85;
          filter: brightness(1.2);
        }
        .clickable-metric {
          cursor: pointer;
          transition: background 0.15s ease, border-color 0.15s ease;
        }
        .clickable-metric:hover {
          background: rgba(var(--rgb-primary-text-color, 125, 125, 125), 0.09);
          border-color: var(--primary-color, #03a9f4);
        }

        /* SVG Schematic Container */
        .schematic-box {
          width: 100%;
          border-radius: 12px;
          overflow: hidden;
          margin-bottom: 12px;
          background: var(--secondary-background-color, rgba(var(--rgb-primary-text-color, 125, 125, 125), 0.04));
          border: 1px solid var(--ha-card-border-color, var(--divider-color, rgba(125, 125, 125, 0.12)));
        }
        .schematic-svg {
          display: block;
          width: 100%;
          height: auto;
        }

        /* SVG Theme Adaptive Classes */
        .chassis-outer {
          fill: #0d0d0d;
          stroke: #333333;
        }
        .chassis-inner {
          fill: #171717;
          stroke: #242424;
        }
        .core-diamond {
          fill: #111111;
        }
        .core-lamella {
          stroke: #2a2a2a;
        }
        .center-badge-bg {
          fill: rgba(20, 20, 20, 0.85);
        }
        .badge-bg {
          fill: rgba(18, 18, 18, 0.94);
        }
        .svg-val-white {
          fill: #ffffff;
        }
        .svg-lbl {
          fill: #94a3b8;
        }

        /* Light Theme Overrides */
        .theme-light .chassis-outer {
          fill: #ebeef2;
          stroke: #cbd5e1;
        }
        .theme-light .chassis-inner {
          fill: #ffffff;
          stroke: #e2e8f0;
        }
        .theme-light .core-diamond {
          fill: #f8fafc;
        }
        .theme-light .core-lamella {
          stroke: #e2e8f0;
        }
        .theme-light .center-badge-bg {
          fill: rgba(255, 255, 255, 0.92);
        }
        .theme-light .badge-bg {
          fill: rgba(255, 255, 255, 0.94);
        }
        .theme-light .svg-val-white {
          fill: #0f172a;
        }
        .theme-light .svg-lbl {
          fill: #64748b;
        }

        /* Metrics row */
        .metrics-row {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 8px;
          margin-bottom: 12px;
        }
        .metric-item {
          display: flex;
          align-items: center;
          gap: 10px;
          background: rgba(var(--rgb-primary-text-color, 125, 125, 125), 0.04);
          border: 1px solid var(--ha-card-border-color, var(--divider-color, rgba(125, 125, 125, 0.12)));
          border-radius: 10px;
          padding: 8px 12px;
          min-height: 52px;
          box-sizing: border-box;
          min-width: 0;
        }
        .metric-text {
          display: flex;
          flex-direction: column;
          min-width: 0;
          gap: 2px;
          line-height: 1.2;
        }
        .metric-item.filter-warning {
          background: rgba(245, 158, 11, 0.14);
          border: 1.5px solid #f59e0b;
          box-shadow: 0 0 10px rgba(245, 158, 11, 0.25);
        }
        .metric-item.filter-warning:hover {
          background: rgba(245, 158, 11, 0.22);
          border-color: #fbbf24;
        }
        .filter-reset-pill {
          background: #d97706;
          color: #ffffff;
          font-size: 11px;
          font-weight: 700;
          padding: 2px 7px;
          border-radius: 6px;
          border: 1px solid #f59e0b;
          white-space: nowrap;
          cursor: pointer;
          transition: background 0.15s ease;
        }
        .filter-reset-pill:hover {
          background: #b45309;
        }
        .metric-item ha-icon {
          --mdc-icon-size: 20px;
          flex-shrink: 0;
        }
        .metric-label {
          color: var(--secondary-text-color, #727272);
          font-size: 12px;
          font-weight: 500;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        .metric-value {
          font-weight: 700;
          font-size: 15px;
          color: var(--primary-text-color, #212121);
          white-space: nowrap;
        }

        /* Mode Selectors */
        .mode-grid {
          display: grid;
          grid-template-columns: repeat(5, minmax(0, 1fr));
          gap: 8px;
        }
        .mode-btn {
          background: rgba(var(--rgb-primary-text-color, 125, 125, 125), 0.04);
          border: 1px solid var(--ha-card-border-color, var(--divider-color, rgba(125, 125, 125, 0.12)));
          border-radius: 10px;
          padding: 10px 4px;
          color: var(--secondary-text-color, #727272);
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 5px;
          cursor: pointer;
          transition: all 0.2s ease;
          overflow: hidden;
        }
        .mode-btn ha-icon {
          --mdc-icon-size: 22px;
        }
        .mode-btn:hover {
          background: rgba(var(--rgb-primary-text-color, 125, 125, 125), 0.08);
          color: var(--primary-text-color, #212121);
        }
        .mode-btn.active {
          background: var(--primary-color, #03a9f4);
          border-color: var(--primary-color, #03a9f4);
          color: var(--text-primary-color, #ffffff);
          box-shadow: 0 0 10px rgba(3, 169, 244, 0.35);
        }
        .mode-btn span {
          font-size: 13.5px;
          font-weight: 600;
          white-space: nowrap;
          text-overflow: ellipsis;
          overflow: hidden;
        }
        @container parmair-card (max-width: 440px) {
          ha-card {
            padding: 12px;
          }
          .brand {
            font-size: 15.5px;
            gap: 6px;
          }
          .brand ha-icon {
            --mdc-icon-size: 20px;
          }
          .speed-badge, .status-pill {
            font-size: 12px;
            padding: 4px 9px;
          }
          .chip {
            font-size: 12px;
            padding: 3px 9px;
          }
          .metrics-row {
            gap: 6px;
          }
          .metric-item {
            padding: 7px 8px;
            gap: 6px;
            min-height: 48px;
          }
          .metric-item ha-icon {
            --mdc-icon-size: 18px;
          }
          .metric-label {
            font-size: 11px;
          }
          .metric-value {
            font-size: 13.5px;
          }
          .mode-btn span {
            font-size: 11px;
          }
          .mode-btn ha-icon {
            --mdc-icon-size: 19px;
          }
        }
        @media (max-width: 450px) {
          .brand {
            font-size: 15.5px;
            gap: 6px;
          }
          .speed-badge, .status-pill {
            font-size: 12px;
            padding: 4px 9px;
          }
          .chip {
            font-size: 12px;
            padding: 3px 9px;
          }
          .metrics-row {
            gap: 6px;
          }
          .metric-item {
            padding: 7px 8px;
            gap: 6px;
            min-height: 48px;
          }
          .metric-label {
            font-size: 11px;
          }
          .metric-value {
            font-size: 13.5px;
          }
          .mode-btn span {
            font-size: 11px;
          }
          .mode-btn ha-icon {
            --mdc-icon-size: 19px;
          }
        }
      </style>

      <ha-card>
        <div class="header">
          <div class="header-top">
            <div class="brand">
              <ha-icon icon="mdi:fan"></ha-icon>
              <span id="title">PARMAIR MAC</span>
            </div>
            <div class="header-primary">
              <div id="speed" class="speed-badge clickable-badge" title="Click to open speed details"><ha-icon icon="mdi:fan"></ha-icon> Speed --</div>
              <div id="state_pill" class="status-pill clickable-badge" title="Click to open status details">--</div>
            </div>
          </div>
          <div class="header-sub">
            <div id="chip_humidity" class="chip chip-humidity clickable-badge" title="Click to open humidity sensor details">💧 -- %</div>
            <div id="chip_co2" class="chip chip-co2 clickable-badge" title="Click to open CO2 sensor details" style="display: none;">🌱 -- ppm</div>
            <div id="chip_season" class="chip chip-season-winter clickable-badge" title="Click to open season details" style="display: none;">❄️ --</div>
          </div>
        </div>

        <div class="schematic-box">
          <svg class="schematic-svg" viewBox="25 15 750 438" preserveAspectRatio="xMidYMid meet">
            <defs>
              <linearGradient id="cardBgGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#18202c" />
                <stop offset="100%" stop-color="#10151e" />
              </linearGradient>

              <!-- Flow Gradients (Finnish HVAC / LVI Standard Colors) -->
              <!-- 1) Ulkoilma / Fresh Air: Finnish LVI Green -->
              <linearGradient id="freshAirGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#10b981" stop-opacity="0.9" />
                <stop offset="100%" stop-color="#059669" stop-opacity="0.9" />
              </linearGradient>
              <!-- 2) Poistoilma / Exhaust Air: Finnish LVI Yellow / Amber -->
              <linearGradient id="exhaustAirGrad" x1="100%" y1="0%" x2="0%" y2="0%">
                <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.9" />
                <stop offset="100%" stop-color="#d97706" stop-opacity="0.9" />
              </linearGradient>
              <!-- 3) Jäteilma / Waste Air: Finnish LVI Blue / Cool Slate -->
              <linearGradient id="wasteAirGrad" x1="100%" y1="0%" x2="0%" y2="0%">
                <stop offset="0%" stop-color="#3b82f6" stop-opacity="0.9" />
                <stop offset="100%" stop-color="#2563eb" stop-opacity="0.9" />
              </linearGradient>
              <!-- 4) Tuloilma / Supply Air: Finnish LVI Warm Red / Coral -->
              <linearGradient id="supplyAirGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#ef4444" stop-opacity="0.9" />
                <stop offset="100%" stop-color="#dc2626" stop-opacity="0.9" />
              </linearGradient>

              <linearGradient id="coreGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#1e293b" />
                <stop offset="50%" stop-color="#0f172a" />
                <stop offset="100%" stop-color="#1e293b" />
              </linearGradient>

              <!-- Crossing internal flow streams through LTO core -->
              <!-- Fresh (Top-Left) -> Supply (Bottom-Right) -->
              <linearGradient id="freshCoreFlow" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#10b981" />
                <stop offset="50%" stop-color="#fbbf24" />
                <stop offset="100%" stop-color="#ef4444" />
              </linearGradient>
              <!-- Exhaust (Top-Right) -> Waste (Bottom-Left) -->
              <linearGradient id="exhaustCoreFlow" x1="100%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#fbbf24" />
                <stop offset="50%" stop-color="#60a5fa" />
                <stop offset="100%" stop-color="#3b82f6" />
              </linearGradient>

              <!-- Glow filter for post-heater and direction arrows -->
              <filter id="heaterGlow" x="-30%" y="-30%" width="160%" height="160%">
                <feGaussianBlur stdDeviation="3.5" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
              <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="2.5" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
              <filter id="arrowGlow" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="2.5" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
              <filter id="badgeShadow" x="-20%" y="-20%" width="140%" height="140%">
                <feDropShadow dx="0" dy="2" stdDeviation="3.5" flood-color="#000000" flood-opacity="0.7" />
              </filter>
              <!-- Exact boundary clipPath for LTO diamond core (prevents lamellas from exceeding perimeter) -->
              <clipPath id="ltoCoreClip">
                <polygon points="0,-106 106,0 0,106 -106,0" />
              </clipPath>
            </defs>

            <!-- Machine Chassis -->
            <rect class="chassis-outer" x="200" y="52" width="400" height="366" rx="14" stroke-width="2.5" />
            <rect class="chassis-inner" x="214" y="66" width="372" height="338" rx="10" stroke-width="1.5" />

            <!-- CENTER: LTO Exchanger Core Diamond Base & Crossing Lamellas -->
            <g transform="translate(400, 235)">
              <polygon id="lto_core_diamond" class="core-diamond" points="0,-106 106,0 0,106 -106,0" stroke="#009fe3" stroke-width="2" />
              <!-- Symmetrical crossing heat transfer lamellas (Option B: 8 + 8 = 16 clipped precisely to diamond) -->
              <g clip-path="url(#ltoCoreClip)">
                <!-- Direction 1: parallel to SW-NE axis (slope +1) -->
                <line class="core-lamella" x1="-120" y1="-190" x2="120" y2="50" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="-170" x2="120" y2="70" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="-150" x2="120" y2="90" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="-130" x2="120" y2="110" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="-110" x2="120" y2="130" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="-90" x2="120" y2="150" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="-70" x2="120" y2="170" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="-50" x2="120" y2="190" stroke-width="1.5" opacity="0.65" />
                <!-- Direction 2: parallel to NW-SE axis (slope -1) -->
                <line class="core-lamella" x1="-120" y1="50" x2="120" y2="-190" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="70" x2="120" y2="-170" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="90" x2="120" y2="-150" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="110" x2="120" y2="-130" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="130" x2="120" y2="-110" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="150" x2="120" y2="-90" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="170" x2="120" y2="-70" stroke-width="1.5" opacity="0.65" />
                <line class="core-lamella" x1="-120" y1="190" x2="120" y2="-50" stroke-width="1.5" opacity="0.65" />
              </g>
            </g>

            <!-- Internal flow curves crossing through the core -->
            <path d="M 200 120 C 270 120, 320 150, 400 235 C 470 300, 520 348, 600 348"
                  stroke="url(#freshCoreFlow)" stroke-width="5.5" stroke-dasharray="8,5" fill="none" opacity="0.95" />
            <path d="M 600 120 C 530 120, 480 150, 400 235 C 330 300, 280 348, 200 348"
                  stroke="url(#exhaustCoreFlow)" stroke-width="5.5" stroke-dasharray="8,5" fill="none" opacity="0.95" />

            <!-- CENTER: Heat Recovery Exchanger Core Unified Metrics Badge (translucent frosted plate) -->
            <g transform="translate(400, 235)" id="badge_lto_center" class="clickable-badge">
              <!-- Unified Center Badge: Width 176px, Height 92px -->
              <rect class="center-badge-bg" x="-88" y="-46" width="176" height="92" rx="12" stroke="#009fe3" stroke-width="1.8" filter="url(#badgeShadow)" />
              <text class="svg-val-white" x="0" y="-18" font-size="16.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_recovery_eff">HR: -- %</text>
              <text x="0" y="7" text-anchor="middle" font-family="sans-serif" id="badge_lto_temp">
                <tspan class="svg-lbl" font-size="13.5" font-weight="600" id="lbl_lto_temp">Temperature: </tspan>
                <tspan fill="#34d399" font-size="15.5" font-weight="bold" id="svg_lto_temp">-- °C</tspan>
              </text>
              <text x="0" y="30" fill="#38bdf8" font-size="14.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_recovery_power">Heat Recovery: -- W</text>
            </g>

            <!-- LTO Defrost Active Pill (visible when defrost_state is active) -->
            <g transform="translate(400, 303)" id="badge_defrost" class="clickable-badge" style="display: none;" title="Click to open defrost details">
              <rect class="badge-bg" x="-52" y="-12" width="104" height="24" rx="12" stroke="#f59e0b" stroke-width="1.6" filter="url(#badgeShadow)" />
              <text x="0" y="4.5" fill="#f59e0b" font-size="12.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="lbl_defrost">❄️ Defrost</text>
            </g>

            <!-- ==================== 1) TOP-LEFT: OUTDOOR AIR ==================== -->
            <path d="M 35 120 L 200 120" stroke="#10b981" stroke-width="48" stroke-linecap="round" fill="none" opacity="0.16" />
            <path d="M 35 120 L 200 120" stroke="url(#freshAirGrad)" stroke-width="7" stroke-linecap="round" fill="none" />
            <!-- 3 Symmetrical Chevrons >>> ending BEFORE the badge with 16px gap (tips at 66, 80, 94) -->
            <path d="M 54 108 L 66 120 L 54 132" fill="none" stroke="#34d399" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <path d="M 68 108 L 80 120 L 68 132" fill="none" stroke="#34d399" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <path d="M 82 108 L 94 120 L 82 132" fill="none" stroke="#ffffff" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <!-- Stacked 2-line Badge: Width 90px, spans X=110..200 -->
            <g transform="translate(155, 120)" id="badge_fresh" class="clickable-badge">
              <rect class="badge-bg" x="-45" y="-22" width="90" height="44" rx="9" stroke="#10b981" stroke-width="1.8" filter="url(#badgeShadow)" />
              <text class="svg-lbl" x="0" y="-4" font-size="13" font-weight="600" font-family="sans-serif" text-anchor="middle" id="lbl_fresh">Outdoor Air</text>
              <text x="0" y="15" fill="#34d399" font-size="16.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_fresh">-- °C</text>
            </g>
            <!-- G4 Coarse Filter at Fresh Air Inlet -->
            <g transform="translate(230, 93)">
              <rect x="0" y="0" width="12" height="54" rx="2" fill="#059669" opacity="0.85" />
              <line x1="2" y1="5" x2="10" y2="49" stroke="#34d399" stroke-width="1.5" />
              <line x1="10" y1="5" x2="2" y2="49" stroke="#34d399" stroke-width="1.5" />
              <text x="6" y="70" class="svg-lbl" font-size="13" font-weight="bold" font-family="sans-serif" text-anchor="middle">G4</text>
            </g>

            <!-- ==================== 2) TOP-RIGHT: EXTRACT AIR ==================== -->
            <path d="M 765 120 L 600 120" stroke="#fbbf24" stroke-width="48" stroke-linecap="round" fill="none" opacity="0.16" />
            <path d="M 765 120 L 600 120" stroke="url(#exhaustAirGrad)" stroke-width="7" stroke-linecap="round" fill="none" />
            <!-- 3 Symmetrical Chevrons <<< ending BEFORE the badge with 16px gap (tips at 734, 720, 706) -->
            <path d="M 746 108 L 734 120 L 746 132" fill="none" stroke="#fbbf24" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <path d="M 732 108 L 720 120 L 732 132" fill="none" stroke="#fbbf24" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <path d="M 718 108 L 706 120 L 718 132" fill="none" stroke="#ffffff" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <!-- Stacked 2-line Badge: Width 90px, spans X=600..690 -->
            <g transform="translate(645, 120)" id="badge_exhaust" class="clickable-badge">
              <rect class="badge-bg" x="-45" y="-22" width="90" height="44" rx="9" stroke="#fbbf24" stroke-width="1.8" filter="url(#badgeShadow)" />
              <text class="svg-lbl" x="0" y="-4" font-size="13" font-weight="600" font-family="sans-serif" text-anchor="middle" id="lbl_exhaust">Extract Air</text>
              <text x="0" y="15" fill="#fbbf24" font-size="16.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_exhaust">-- °C</text>
            </g>
            <!-- G4 Coarse Filter at Extract Air Inlet -->
            <g transform="translate(558, 93)">
              <rect x="0" y="0" width="12" height="54" rx="2" fill="#d97706" opacity="0.85" />
              <line x1="2" y1="5" x2="10" y2="49" stroke="#fbbf24" stroke-width="1.5" />
              <line x1="10" y1="5" x2="2" y2="49" stroke="#fbbf24" stroke-width="1.5" />
              <text x="6" y="70" class="svg-lbl" font-size="13" font-weight="bold" font-family="sans-serif" text-anchor="middle">G4</text>
            </g>

            <!-- ==================== 3) BOTTOM-LEFT: WASTE AIR ==================== -->
            <!-- Extract Fan -->
            <g transform="translate(315, 348)" id="badge_exhaust_fan" class="clickable-badge" title="Click to open extract fan details">
              <circle cx="0" cy="0" r="23" fill="#1e293b" stroke="#3b82f6" stroke-width="1.8" />
              <circle cx="0" cy="0" r="5" fill="#60a5fa" />
              <path d="M 0,-17 Q 5,-7 0,0 Q -5,-7 0,-17" fill="#60a5fa" opacity="0.8" />
              <path d="M 17,0 Q 7,5 0,0 Q 7,-5 17,0" fill="#60a5fa" opacity="0.8" />
              <path d="M 0,17 Q -5,7 0,0 Q 5,7 0,17" fill="#60a5fa" opacity="0.8" />
              <path d="M -17,0 Q -7,-5 0,0 Q -7,5 -17,0" fill="#60a5fa" opacity="0.8" />
              <text x="0" y="32" class="svg-lbl" font-size="12.5" font-weight="600" font-family="sans-serif" text-anchor="middle" id="lbl_exhaust_fan">Extract Fan</text>
              <text x="0" y="50" fill="#60a5fa" font-size="15.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_exhaust_fan">-- %</text>
            </g>
            <path d="M 200 348 L 35 348" stroke="#3b82f6" stroke-width="48" stroke-linecap="round" fill="none" opacity="0.16" />
            <path d="M 200 348 L 35 348" stroke="url(#wasteAirGrad)" stroke-width="7" stroke-linecap="round" fill="none" />
            <!-- Stacked 2-line Badge: Width 90px, spans X=110..200 -->
            <g transform="translate(155, 348)" id="badge_waste" class="clickable-badge">
              <rect class="badge-bg" x="-45" y="-22" width="90" height="44" rx="9" stroke="#3b82f6" stroke-width="1.8" filter="url(#badgeShadow)" />
              <text class="svg-lbl" x="0" y="-4" font-size="13" font-weight="600" font-family="sans-serif" text-anchor="middle" id="lbl_waste">Waste Air</text>
              <text x="0" y="15" fill="#60a5fa" font-size="16.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_waste">-- °C</text>
            </g>
            <!-- 3 Symmetrical Chevrons <<< starting AFTER the badge with 16px gap (tips at 82, 68, 54) -->
            <path d="M 94 336 L 82 348 L 94 360" fill="none" stroke="#60a5fa" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <path d="M 80 336 L 68 348 L 80 360" fill="none" stroke="#60a5fa" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <path d="M 66 336 L 54 348 L 66 360" fill="none" stroke="#ffffff" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />

            <!-- ==================== 4) BOTTOM-RIGHT: SUPPLY AIR ==================== -->
            <!-- Supply Fan -->
            <g transform="translate(485, 348)" id="badge_supply_fan" class="clickable-badge" title="Click to open supply fan details">
              <circle cx="0" cy="0" r="23" fill="#1e293b" stroke="#ef4444" stroke-width="1.8" />
              <circle cx="0" cy="0" r="5" fill="#f87171" />
              <path d="M 0,-17 Q 5,-7 0,0 Q -5,-7 0,-17" fill="#f87171" opacity="0.8" />
              <path d="M 17,0 Q 7,5 0,0 Q 7,-5 17,0" fill="#f87171" opacity="0.8" />
              <path d="M 0,17 Q -5,7 0,0 Q 5,7 0,17" fill="#f87171" opacity="0.8" />
              <path d="M -17,0 Q -7,-5 0,0 Q -7,5 -17,0" fill="#f87171" opacity="0.8" />
              <text x="0" y="32" class="svg-lbl" font-size="12.5" font-weight="600" font-family="sans-serif" text-anchor="middle" id="lbl_supply_fan">Supply Fan</text>
              <text x="0" y="50" fill="#f87171" font-size="15.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_supply_fan">-- %</text>
            </g>

            <!-- F7 (ePM1) Hienosuodatin tuloilmalle puhaltimen ja lämmittimen välissä -->
            <g transform="translate(530, 321)">
              <rect x="0" y="0" width="12" height="54" rx="2" fill="#0284c7" opacity="0.85" />
              <line x1="2" y1="5" x2="10" y2="49" stroke="#38bdf8" stroke-width="1.5" />
              <line x1="10" y1="5" x2="2" y2="49" stroke="#38bdf8" stroke-width="1.5" />
              <text x="6" y="70" class="svg-lbl" font-size="13" font-weight="bold" font-family="sans-serif" text-anchor="middle">F7</text>
            </g>

            <!-- Kaksirivinen Lämmitin-laatikko: Täydellinen sovitus, ei koskaan leikkaannu! -->
            <g transform="translate(566, 276)" id="badge_heater" class="clickable-badge">
              <rect class="badge-bg" x="-38" y="-19" width="76" height="38" rx="8" stroke="#ea580c" stroke-width="1.6" id="svg_heater_badge" filter="url(#badgeShadow)" />
              <text class="svg-lbl" x="0" y="-3" font-size="12" font-weight="600" font-family="sans-serif" text-anchor="middle" id="lbl_heater">Heater</text>
              <text x="0" y="13" fill="#f97316" font-size="14.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_heater_power">0 W</text>
            </g>

            <!-- Post-Heater Coil Element -->
            <g transform="translate(568, 348)" id="heater_coil">
              <rect x="-9" y="-22" width="18" height="44" rx="4" fill="#181512" stroke="#ea580c" stroke-width="1.5" />
              <path d="M -4,-15 L 4,-9 L -4,-3 L 4,3 L -4,9 L 4,15" fill="none" stroke="#ea580c" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" id="heater_path" />
            </g>

            <path d="M 600 348 L 765 348" stroke="#ef4444" stroke-width="48" stroke-linecap="round" fill="none" opacity="0.16" />
            <path d="M 600 348 L 765 348" stroke="url(#supplyAirGrad)" stroke-width="7" stroke-linecap="round" fill="none" />
            <!-- Stacked 2-line Badge: Width 90px, spans X=600..690 -->
            <g transform="translate(645, 348)" id="badge_supply" class="clickable-badge">
              <rect class="badge-bg" x="-45" y="-22" width="90" height="44" rx="9" stroke="#ef4444" stroke-width="1.8" filter="url(#badgeShadow)" />
              <text class="svg-lbl" x="0" y="-4" font-size="13" font-weight="600" font-family="sans-serif" text-anchor="middle" id="lbl_supply">Supply Air</text>
              <text x="0" y="15" fill="#f87171" font-size="16.5" font-weight="bold" font-family="sans-serif" text-anchor="middle" id="svg_supply">-- °C</text>
            </g>
            <!-- 3 Symmetrical Chevrons >>> starting AFTER the badge with 16px gap (tips at 718, 732, 746) -->
            <path d="M 706 336 L 718 348 L 706 360" fill="none" stroke="#f87171" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <path d="M 720 336 L 732 348 L 720 360" fill="none" stroke="#f87171" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
            <path d="M 734 336 L 746 348 L 734 360" fill="none" stroke="#ffffff" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)" />
          </svg>
        </div>

        <div class="metrics-row">
          <div class="metric-item clickable-metric" id="metric_power">
            <ha-icon icon="mdi:flash" style="color: #38bdf8;"></ha-icon>
            <div class="metric-text">
              <span class="metric-label" id="lbl_power">Power</span>
              <span id="total_power" class="metric-value">-- W</span>
            </div>
          </div>
          <div class="metric-item clickable-metric" id="metric_energy">
            <ha-icon icon="mdi:counter" style="color: #fbbf24;"></ha-icon>
            <div class="metric-text">
              <span class="metric-label" id="lbl_energy">Today</span>
              <span id="total_energy" class="metric-value">-- kWh</span>
            </div>
          </div>
          <div class="metric-item clickable-metric" id="metric_filter" title="Click to acknowledge filter replacement or inspect details">
            <ha-icon icon="mdi:air-filter" id="filter_icon" style="color: #4ade80;"></ha-icon>
            <div class="metric-text">
              <span class="metric-label" id="lbl_filter">Filter</span>
              <div id="filter_val_wrap" style="display: flex; align-items: center; gap: 6px; flex-wrap: wrap;">
                <span id="filter_days" class="metric-value">OK</span>
                <span id="btn_filter_reset" class="filter-reset-pill" style="display: none;">✓ Acknowledge</span>
              </div>
            </div>
          </div>
        </div>

        <div class="mode-grid">
          <button class="mode-btn" data-mode="Away">
            <ha-icon icon="mdi:home-export-outline"></ha-icon>
            <span id="lbl_mode_away">Away</span>
          </button>
          <button class="mode-btn" data-mode="Home">
            <ha-icon icon="mdi:home"></ha-icon>
            <span id="lbl_mode_home">Home</span>
          </button>
          <button class="mode-btn" data-mode="Boost">
            <ha-icon icon="mdi:fan-chevron-up"></ha-icon>
            <span id="lbl_mode_boost">Boost</span>
          </button>
          <button class="mode-btn" data-mode="Sauna">
            <ha-icon icon="mdi:radiator"></ha-icon>
            <span id="lbl_mode_sauna">Sauna</span>
          </button>
          <button class="mode-btn" data-mode="Fireplace">
            <ha-icon icon="mdi:fire"></ha-icon>
            <span id="lbl_mode_fireplace">Fireplace</span>
          </button>
        </div>
      </ha-card>
    `;

    // Add click listeners to mode buttons
    const buttons = this.shadowRoot.querySelectorAll(".mode-btn");
    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const mode = btn.getAttribute("data-mode");
        this._setMode(mode);
      });
    });

    // Add click listeners to badges & metrics for more-info popup
    this._attachMoreInfo("badge_fresh", ["fresh_air_temperature", "fresh_air_temp"]);
    this._attachMoreInfo("badge_exhaust", ["exhaust_air_temperature", "exhaust_temp"]);
    this._attachMoreInfo("badge_lto_temp", [
      "supply_air_temperature_after_recovery",
      "supply_after_recovery_temp",
    ]);
    this._attachMoreInfo("badge_supply", ["supply_air_temperature", "supply_temp"]);
    this._attachMoreInfo("badge_waste", ["waste_air_temperature", "waste_temp"]);
    this._attachMoreInfo("badge_lto_center", [
      "heat_recovery_efficiency",
      "heat_recovery_power",
    ]);
    this._attachMoreInfo("badge_heater", ["post_heater_power", "heater_power"]);
    this._attachMoreInfo("metric_power", ["total_power"]);
    this._attachMoreInfo("metric_energy", ["daily_energy", "total_energy"]);
    
    // Filter click: prompt confirmation to reset or open more-info
    const metricFilter = this.shadowRoot.getElementById("metric_filter");
    if (metricFilter) {
      metricFilter.addEventListener("click", () => this._handleFilterClick());
    }

    this._attachMoreInfo("state_pill", ["operational_mode", "control_state", "state"]);
    this._attachMoreInfo("speed", ["current_speed", "actual_speed", "actual_fan_speed"]);
    this._attachMoreInfo("badge_supply_fan", ["supply_fan_speed"]);
    this._attachMoreInfo("badge_exhaust_fan", ["exhaust_fan_speed"]);
    this._attachMoreInfo("chip_humidity", ["humidity", "exhaust_humidity"]);
    this._attachMoreInfo("chip_co2", ["co2_exhaust", "co2_exhaust_air", "co2"]);
    this._attachMoreInfo("chip_season", ["season", "summer_mode_state"]);
    this._attachMoreInfo("badge_defrost", ["defrost_state"]);

    this.content = true;
  }

  _attachMoreInfo(id, suffixes) {
    const el = this.shadowRoot.getElementById(id);
    if (el) {
      el.addEventListener("click", () => this._fireMoreInfo(suffixes));
    }
  }

  _handleFilterClick() {
    if (!this._hass) return;
    const parmairEntities = this._getParmairEntities();
    const buttonEntity = Object.keys(parmairEntities).find(
      (id) =>
        id.startsWith("button.") &&
        (id.endsWith("filter_replaced") || id.includes("filter"))
    );

    const filterState = this._findValue(["filter_status", "filter_state"]);
    const lower = filterState ? String(filterState).toLowerCase() : "";
    const isWarning =
      lower.includes("replace reminder") ||
      lower === "replace" ||
      lower === "vaihda";

    const promptMsg = this._t("confirm_filter_reset");
    if (isWarning || buttonEntity) {
      if (window.confirm(promptMsg)) {
        if (buttonEntity) {
          this._hass.callService("button", "press", {
            entity_id: buttonEntity,
          });
          const elFilterDays = this.shadowRoot.getElementById("filter_days");
          const elResetBtn = this.shadowRoot.getElementById("btn_filter_reset");
          if (elFilterDays) {
            elFilterDays.textContent = this._t("filter_acknowledged");
          }
          if (elResetBtn) {
            elResetBtn.style.display = "none";
          }
        }
        return;
      }
    }
    this._fireMoreInfo(["filter_status", "filter_state"]);
  }

  _getParmairEntities() {
    if (this._cachedEntities && this._cachedHassStates === this._hass.states) {
      return this._cachedEntities;
    }
    this._cachedHassStates = this._hass.states;
    const map = {};
    if (this._hass && this._hass.states) {
      for (const [entityId, stateObj] of Object.entries(this._hass.states)) {
        if (entityId.includes("parmair_mac") || entityId.includes("parmair")) {
          map[entityId] = stateObj;
        }
      }
    }
    this._cachedEntities = map;
    return map;
  }

  _findEntityId(suffixes) {
    if (!this._hass || !this._hass.states) return null;
    const parmairEntities = this._getParmairEntities();
    const suffixList = Array.isArray(suffixes) ? suffixes : [suffixes];
    for (const suffix of suffixList) {
      for (const entityId of Object.keys(parmairEntities)) {
        if (entityId.endsWith(`_${suffix}`) || entityId.endsWith(`.${suffix}`)) {
          return entityId;
        }
      }
    }
    return null;
  }

  _fireMoreInfo(suffixes) {
    const entityId = this._findEntityId(suffixes);
    if (!entityId) return;
    const event = new CustomEvent("hass-more-info", {
      detail: { entityId },
      bubbles: true,
      composed: true,
    });
    this.dispatchEvent(event);
  }

  // Flexible entity getter across different device name conventions
  _findValue(suffixes) {
    if (!this._hass || !this._hass.states) return null;
    const parmairEntities = this._getParmairEntities();
    const suffixList = Array.isArray(suffixes) ? suffixes : [suffixes];

    for (const suffix of suffixList) {
      for (const [entityId, stateObj] of Object.entries(parmairEntities)) {
        if (entityId.endsWith(`_${suffix}`) || entityId.endsWith(`.${suffix}`)) {
          if (stateObj && stateObj.state !== "unavailable" && stateObj.state !== "unknown") {
            return stateObj.state;
          }
        }
      }
    }
    return null;
  }

  _getLanguage() {
    const rawLang =
      (this._hass && (this._hass.language || (this._hass.locale && this._hass.locale.language))) ||
      "en";
    return rawLang.toLowerCase().split("-")[0];
  }

  _t(key, lang = null) {
    const l = lang || this._getLanguage();
    const dict = TRANSLATIONS[l] || TRANSLATIONS["en"];
    return dict[key] || TRANSLATIONS["en"][key] || key;
  }

  _applyTranslations(lang) {
    const t = (k) => this._t(k, lang);
    const root = this.shadowRoot;
    if (!root) return;

    const setTxt = (id, text) => {
      const el = root.getElementById(id);
      if (el) el.textContent = text;
    };

    const setTitle = (id, title) => {
      const el = root.getElementById(id);
      if (el) el.setAttribute("title", title);
    };

    setTitle("chip_humidity", t("tip_humidity"));
    setTitle("chip_co2", t("tip_co2"));
    setTitle("chip_season", t("tip_season"));
    setTitle("badge_defrost", t("tip_defrost"));
    setTitle("speed", t("tip_speed"));
    setTitle("state_pill", t("tip_status"));
    setTitle("badge_exhaust_fan", t("tip_exhaust_fan"));
    setTitle("badge_supply_fan", t("tip_supply_fan"));
    setTxt("lbl_defrost", `❄️ ${t("defrost_active")}`);

    setTxt("lbl_lto_temp", t("temperature") + ": ");
    setTxt("lbl_fresh", t("fresh_air"));
    setTxt("lbl_exhaust", t("exhaust_air"));
    setTxt("lbl_waste", t("waste_air"));
    setTxt("lbl_supply", t("supply_air"));
    setTxt("lbl_exhaust_fan", t("exhaust_fan"));
    setTxt("lbl_supply_fan", t("supply_fan"));
    setTxt("lbl_heater", t("heater"));

    setTxt("lbl_power", t("power"));
    setTxt("lbl_energy", t("energy_today"));
    setTxt("lbl_filter", t("filter"));

    setTxt("lbl_mode_away", t("away"));
    setTxt("lbl_mode_home", t("home"));
    setTxt("lbl_mode_boost", t("boost"));
    setTxt("lbl_mode_sauna", t("sauna"));
    setTxt("lbl_mode_fireplace", t("fireplace"));
  }

  updateCard() {
    if (!this.shadowRoot || !this._hass) return;
    try {
      this._updateCardImpl();
    } catch (err) {
      console.warn("ParmairMacCard update error:", err);
    }
  }

  _updateCardImpl() {
    // Theme detection (Home Assistant official theme API + system prefers-color-scheme fallback)
    const isDark =
      (this._hass && this._hass.themes && this._hass.themes.darkMode !== undefined)
        ? Boolean(this._hass.themes.darkMode)
        : window.matchMedia("(prefers-color-scheme: dark)").matches;
    const cardEl = this.shadowRoot.querySelector("ha-card");
    if (cardEl) {
      cardEl.classList.toggle("theme-dark", isDark);
      cardEl.classList.toggle("theme-light", !isDark);
    }

    const lang = this._getLanguage();
    if (this._currentLang !== lang) {
      this._currentLang = lang;
      this._applyTranslations(lang);
    }

    // 0) Header Brand & Model
    const model = this._findValue(["model", "device_model", "hardware_model"]);
    const elTitle = this.shadowRoot.getElementById("title");
    if (elTitle) {
      if (model && model !== "unknown" && model !== "None") {
        const cleanModel = String(model).trim();
        const modelText = cleanModel.toUpperCase().startsWith("MAC")
          ? cleanModel
          : `MAC ${cleanModel}`;
        elTitle.textContent = "PARMAIR ";
        const badge = document.createElement("span");
        badge.className = "model-badge";
        badge.textContent = modelText;
        elTitle.appendChild(badge);
      } else {
        elTitle.textContent = "PARMAIR MAC";
      }
    }

    // 1) Mode & Speed
    // Distinguish active operational state (with boosts/cooling/defrost) from base user control setting (Home/Away/etc.)
    const opMode = this._findValue(["operational_mode"]);
    const ctrlState = this._findValue(["control_state", "state"]) || "Home";
    const defrostState = this._findValue(["defrost_state"]);
    const defrostLower = defrostState ? String(defrostState).toLowerCase() : "";
    const isDefrostActive =
      opMode === "defrost" ||
      defrostLower === "active" ||
      defrostLower === "aktiivinen" ||
      defrostLower === "on" ||
      defrostLower === "1";

    const currentMode = isDefrostActive ? "defrost" : opMode || ctrlState;
    const speed =
      this._findValue(["current_speed", "actual_speed", "actual_fan_speed"]) || "--";

    const statePill = this.shadowRoot.getElementById("state_pill");
    if (statePill) {
      const modeKey = currentMode.toLowerCase().replace(/[\s-]+/g, "_");
      const translatedMode = this._t(`mode_${modeKey}`);
      const label = translatedMode !== `mode_${modeKey}` ? translatedMode : currentMode;

      // Dynamic styling class for automated boost / cooling / winter / defrost modes
      statePill.classList.remove(
        "status-boost-humidity",
        "status-boost-co2",
        "status-summer",
        "status-boost",
        "status-defrost",
        "status-cold"
      );
      if (modeKey === "defrost") {
        statePill.textContent = `❄️ ${label}`;
        statePill.classList.add("status-defrost");
      } else if (modeKey === "cold_lowspeed") {
        statePill.textContent = `❄️ ${label}`;
        statePill.classList.add("status-cold");
      } else {
        statePill.textContent = label;
        if (modeKey === "humidity_boost") {
          statePill.classList.add("status-boost-humidity");
        } else if (modeKey === "co2_boost") {
          statePill.classList.add("status-boost-co2");
        } else if (modeKey === "summer" || modeKey === "summer_cooling") {
          statePill.classList.add("status-summer");
        } else if (modeKey === "boost") {
          statePill.classList.add("status-boost");
        }
      }
    }

    const badgeDefrost = this.shadowRoot.getElementById("badge_defrost");
    const coreDiamond = this.shadowRoot.getElementById("lto_core_diamond");
    if (badgeDefrost) {
      badgeDefrost.style.display = isDefrostActive ? "" : "none";
    }
    if (coreDiamond) {
      coreDiamond.setAttribute("stroke", isDefrostActive ? "#f59e0b" : "#009fe3");
    }

    const speedBadge = this.shadowRoot.getElementById("speed");
    if (speedBadge) {
      speedBadge.textContent = "";
      const icon = document.createElement("ha-icon");
      icon.setAttribute("icon", "mdi:fan");
      speedBadge.appendChild(icon);
      speedBadge.appendChild(document.createTextNode(` ${this._t("speed")} ${speed}`));
    }

    // Highlight active button based on the base user control setting (Home, Away, Boost, Sauna, Fireplace)
    const buttons = this.shadowRoot.querySelectorAll(".mode-btn");
    buttons.forEach((btn) => {
      const mode = btn.getAttribute("data-mode");
      if (mode && mode.toLowerCase() === ctrlState.toLowerCase()) {
        btn.classList.add("active");
      } else {
        btn.classList.remove("active");
      }
    });

    // 2) Temperatures (SVG Badges)
    const fresh = this._findValue(["fresh_air_temperature", "fresh_air_temp"]);
    const exhaust = this._findValue(["exhaust_air_temperature", "exhaust_temp"]);
    const ltoTemp = this._findValue([
      "supply_air_temperature_after_recovery",
      "supply_after_recovery_temp",
    ]);
    const supply = this._findValue(["supply_air_temperature", "supply_temp"]);
    const waste = this._findValue(["waste_air_temperature", "waste_temp"]);

    const elFresh = this.shadowRoot.getElementById("svg_fresh");
    const elExhaust = this.shadowRoot.getElementById("svg_exhaust");
    const elLtoTemp = this.shadowRoot.getElementById("svg_lto_temp");
    const elSupply = this.shadowRoot.getElementById("svg_supply");
    const elWaste = this.shadowRoot.getElementById("svg_waste");

    if (elFresh && fresh !== null) elFresh.textContent = `${fresh} °C`;
    if (elExhaust && exhaust !== null) elExhaust.textContent = `${exhaust} °C`;
    if (elLtoTemp && ltoTemp !== null) elLtoTemp.textContent = `${ltoTemp} °C`;
    if (elSupply && supply !== null) elSupply.textContent = `${supply} °C`;
    if (elWaste && waste !== null) elWaste.textContent = `${waste} °C`;

    // 3) Recovery (SVG Center Diamond)
    const eff = this._findValue([
      "heat_recovery_efficiency",
      "lto_heat_recovery_control",
    ]);
    const recPower = this._findValue(["heat_recovery_power"]);

    const elEff = this.shadowRoot.getElementById("svg_recovery_eff");
    const elRecPower = this.shadowRoot.getElementById("svg_recovery_power");

    if (elEff && eff !== null) elEff.textContent = `${this._t("hr_abbr")}: ${eff} %`;
    if (elRecPower && recPower !== null)
      elRecPower.textContent = `${this._t("heat_recovery")}: ${recPower} W`;

    // 4) Heater Power & Visual Glow
    const heaterPower =
      this._findValue(["post_heater_power", "heater_power"]) || "0";
    const elHeaterPower = this.shadowRoot.getElementById("svg_heater_power");
    const elHeaterBadge = this.shadowRoot.getElementById("svg_heater_badge");
    const elHeaterPath = this.shadowRoot.getElementById("heater_path");

    if (elHeaterPower) {
      elHeaterPower.textContent = `${heaterPower} W`;
      const pVal = parseFloat(heaterPower);
      if (!isNaN(pVal) && pVal > 0) {
        if (elHeaterBadge) {
          elHeaterBadge.setAttribute("stroke", "#f97316");
          elHeaterBadge.setAttribute("fill", "rgba(50, 20, 10, 0.95)");
        }
        if (elHeaterPath) {
          elHeaterPath.setAttribute("stroke", "#f97316");
          elHeaterPath.setAttribute("filter", "url(#heaterGlow)");
        }
      } else {
        if (elHeaterBadge) {
          elHeaterBadge.setAttribute("stroke", "#475569");
          elHeaterBadge.setAttribute("fill", "rgba(24, 21, 18, 0.95)");
        }
        if (elHeaterPath) {
          elHeaterPath.setAttribute("stroke", "#64748b");
          elHeaterPath.removeAttribute("filter");
        }
      }
    }

    // 5) Fan Speeds (SVG Fans)
    const supplyFan = this._findValue(["supply_fan_speed"]);
    const exhaustFan = this._findValue(["exhaust_fan_speed"]);

    const elSupplyFan = this.shadowRoot.getElementById("svg_supply_fan");
    const elExhaustFan = this.shadowRoot.getElementById("svg_exhaust_fan");

    if (elSupplyFan && supplyFan !== null) elSupplyFan.textContent = `${supplyFan} %`;
    if (elExhaustFan && exhaustFan !== null) elExhaustFan.textContent = `${exhaustFan} %`;

    // 6) Total Metrics (Bottom Row)
    const totalPower = this._findValue(["total_power"]);
    const dailyEnergy = this._findValue(["daily_energy"]);
    const totalEnergy = this._findValue(["total_energy"]);
    const filterState = this._findValue(["filter_status", "filter_state"]);

    const elTotalPower = this.shadowRoot.getElementById("total_power");
    const elTotalEnergy = this.shadowRoot.getElementById("total_energy");
    const elEnergyLabel = this.shadowRoot.getElementById("lbl_energy");
    const elFilterDays = this.shadowRoot.getElementById("filter_days");
    const elFilterItem = this.shadowRoot.getElementById("metric_filter");
    const elFilterIcon = this.shadowRoot.getElementById("filter_icon");
    const elResetBtn = this.shadowRoot.getElementById("btn_filter_reset");

    if (elTotalPower && totalPower !== null) {
      const pNum = parseFloat(totalPower);
      elTotalPower.textContent = !isNaN(pNum) ? `${Math.round(pNum)} W` : `${totalPower} W`;
    }
    const displayEnergy = dailyEnergy !== null ? dailyEnergy : totalEnergy;
    if (elEnergyLabel) {
      elEnergyLabel.textContent =
        dailyEnergy !== null ? this._t("energy_today") : this._t("energy");
    }
    if (elTotalEnergy && displayEnergy !== null) {
      const eNum = parseFloat(displayEnergy);
      if (!isNaN(eNum)) {
        const formatted = eNum < 10 ? eNum.toFixed(2) : eNum < 100 ? eNum.toFixed(1) : String(Math.round(eNum));
        elTotalEnergy.textContent = `${formatted} kWh`;
      } else {
        elTotalEnergy.textContent = `${displayEnergy} kWh`;
      }
    }
    if (elFilterDays && filterState !== null) {
      let displayFilter = filterState;
      const lower = String(filterState).toLowerCase();
      const isWarning =
        lower.includes("replace reminder") ||
        lower === "replace" ||
        lower === "vaihda";

      if (isWarning) {
        displayFilter = this._t("replace");
        if (elFilterItem) elFilterItem.classList.add("filter-warning");
        if (elFilterIcon) {
          elFilterIcon.style.color = "#f59e0b";
          elFilterIcon.setAttribute("icon", "mdi:alert-circle-outline");
        }
        if (elFilterDays) elFilterDays.style.color = "#fbbf24";
        if (elResetBtn) {
          elResetBtn.style.display = "";
          elResetBtn.textContent = `✓ ${this._t("btn_acknowledge")}`;
        }
      } else {
        if (lower === "ok") displayFilter = this._t("ok");
        if (elFilterItem) elFilterItem.classList.remove("filter-warning");
        if (elFilterIcon) {
          elFilterIcon.style.color = "#4ade80";
          elFilterIcon.setAttribute("icon", "mdi:air-filter");
        }
        if (elFilterDays) elFilterDays.style.color = "#4ade80";
        if (elResetBtn) elResetBtn.style.display = "none";
      }
      elFilterDays.textContent = displayFilter;
    }

    // 7) Environmental & Season Chips in Header (Humidity, CO2 & Season)
    const humidity = this._findValue(["humidity", "exhaust_humidity"]);
    const co2 = this._findValue(["co2_exhaust", "co2_exhaust_air", "co2"]);
    const season = this._findValue(["season", "summer_mode_state"]);

    const elHumidity = this.shadowRoot.getElementById("chip_humidity");
    const elCo2 = this.shadowRoot.getElementById("chip_co2");
    const elSeason = this.shadowRoot.getElementById("chip_season");

    if (elHumidity && humidity !== null) {
      elHumidity.textContent = `💧 ${humidity} %`;
    }
    if (elCo2) {
      if (co2 !== null && !isNaN(parseFloat(co2))) {
        const co2Val = Math.round(parseFloat(co2));
        elCo2.textContent = `🌱 ${co2Val} ppm`;
        elCo2.style.display = "";
      } else {
        elCo2.style.display = "none";
      }
    }
    if (elSeason) {
      if (season !== null) {
        const sLower = String(season).toLowerCase();
        elSeason.classList.remove("chip-season-winter", "chip-season-mid", "chip-season-summer");
        if (sLower === "winter" || sLower === "talvi" || sLower === "0") {
          elSeason.textContent = `❄️ ${this._t("season_winter")}`;
          elSeason.classList.add("chip-season-winter");
        } else if (sLower === "mid_season" || sLower === "välikausi" || sLower === "1") {
          elSeason.textContent = `🍂 ${this._t("season_mid_season")}`;
          elSeason.classList.add("chip-season-mid");
        } else if (sLower === "summer" || sLower === "kesä" || sLower === "2") {
          elSeason.textContent = `☀️ ${this._t("season_summer")}`;
          elSeason.classList.add("chip-season-summer");
        } else {
          elSeason.textContent = String(season);
          elSeason.classList.add("chip-season-mid");
        }
        elSeason.style.display = "";
      } else {
        elSeason.style.display = "none";
      }
    }
  }

  _setMode(mode) {
    if (!this._hass || !this._hass.states) return;
    const parmairEntities = this._getParmairEntities();
    const selectEntity = Object.keys(parmairEntities).find(
      (id) =>
        (id.endsWith("control_state") || id.endsWith("state")) &&
        id.startsWith("select.")
    );

    if (selectEntity) {
      this._hass.callService("select", "select_option", {
        entity_id: selectEntity,
        option: mode,
      });
    }
  }
}

class ParmairMacCardEditor extends HTMLElement {
  set hass(hass) {
    this._hass = hass;
    this.render();
  }

  setConfig(config) {
    this._config = config;
    this.render();
  }

  render() {
    const rawLang =
      (this._hass && (this._hass.language || (this._hass.locale && this._hass.locale.language))) ||
      "en";
    const lang = rawLang.toLowerCase().split("-")[0];
    const dict = TRANSLATIONS[lang] || TRANSLATIONS["en"];
    const title = dict.editor_title || TRANSLATIONS["en"].editor_title;
    const desc = dict.editor_desc || TRANSLATIONS["en"].editor_desc;

    this.innerHTML = `
      <div style="padding: 16px; font-family: inherit;">
        <p style="margin: 0 0 8px; font-weight: 600;">${title}</p>
        <p style="margin: 0; color: var(--secondary-text-color, #94a3b8); font-size: 13px;">
          ${desc}
        </p>
      </div>
    `;
  }
}

if (!customElements.get("parmair-mac-card-editor")) {
  customElements.define("parmair-mac-card-editor", ParmairMacCardEditor);
}
if (!customElements.get("parmair-mac-card")) {
  customElements.define("parmair-mac-card", ParmairMacCard);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "parmair-mac-card")) {
  window.customCards.push({
    type: "parmair-mac-card",
    name: "Parmair MAC Card",
    preview: true,
    description: "Interactive Scandinavian HVAC schematic card with live airflow, LTO heat recovery, and heating element controls for Parmair MAC.",
  });
}

console.info(
  "%c PARMAIR-MAC-CARD %c v1.2.0 ",
  "color: white; background: #0284c7; font-weight: 700; border-radius: 3px 0 0 3px;",
  "color: #0284c7; background: #e0f2fe; font-weight: 700; border-radius: 0 3px 3px 0;"
);
