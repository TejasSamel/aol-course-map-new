<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>Course Finder</title>
	<link rel="manifest" href="manifest.json" />
	<meta name="theme-color" content="#1d7ed0" />
	<meta name="mobile-web-app-capable" content="yes" />
	<meta name="apple-mobile-web-app-capable" content="yes" />
	<meta name="apple-mobile-web-app-title" content="Course Finder" />
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css" />
  <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css" />

  <style>
    .ashram-program-popup { max-height: 360px; overflow-y: auto; min-width: 220px; }
    .ashram-program-popup-meta { color: #64748b; font-size: 12px; margin-top: 4px; line-height: 1.35; }
    .ashram-program-popup-item { border-top: 1px solid #e2e8f0; padding: 9px 0; }
    .ashram-program-popup-title { font-weight: 700; font-size: 13px; line-height: 1.35; }
    .ashram-program-register, .ashram-program-ashram-link { display: inline-block; margin-top: 7px; color: #b45309; font-weight: 700; text-decoration: underline; font-size: 12px; }

    * { box-sizing: border-box; }

    :root {
      --blue: #1d7ed0;
      --green: #28a852;
      --whatsapp: #25D366;
      --text: #1f2937;
      --shadow: 0 8px 28px rgba(15, 23, 42, 0.18);
      --soft-shadow: 0 4px 18px rgba(15, 23, 42, 0.14);
    }

    html, body {
      height: 100%;
      margin: 0;
      font-family: Arial, sans-serif;
      background: #f5f7fb;
      color: var(--text);
      overflow: hidden;
    }

    #map {
      width: 100vw;
      height: 100vh;
      position: relative;
      isolation: isolate;
    }

    /* Stronger globe illusion without changing Leaflet's projection:
       bright central face, curved-looking shaded rim, and soft edge falloff. */
    #map::after {
      content: "";
      position: absolute;
      inset: 0;
      z-index: 450;
      pointer-events: none;
      background:
        radial-gradient(ellipse 68% 76% at 50% 45%,
          rgba(255,255,255,0) 43%,
          rgba(255,255,255,0.035) 53%,
          rgba(24,48,68,0.10) 72%,
          rgba(12,30,48,0.34) 100%),
        radial-gradient(ellipse 72% 82% at 50% 43%,
          rgba(255,255,255,0.10) 0%,
          rgba(255,255,255,0) 66%);
      box-shadow: inset 0 0 110px rgba(12,30,48,0.20);
    }
	
	.leaflet-popup-content {
	  max-height: 360px;
	  overflow-y: auto;
	}

    .top-panel {
	  position: fixed;
	  left: 14px;
	  bottom: 18px;
	  z-index: 1000;
	  width: min(520px, calc(100vw - 28px));
	  display: grid;
	  grid-template-columns: minmax(0, 1fr);
	  grid-template-areas: "actions" "search" "count" "credit";
	  gap: 8px;
	  align-items: center;
	  pointer-events: none;
	  background: transparent;
	  padding: 0;
	  box-shadow: none;
	  border-radius: 0;
	}
	
.search-card {
      position: relative;
      z-index: 1200;
      overflow: visible;
	  height: 58px;
	  background: linear-gradient(135deg, #f0f8ff 0%, #e5f2ff 100%);
	  border-radius: 20px;
	  box-shadow: 0 5px 16px rgba(39,101,151,.13);
	  overflow: hidden;
	  pointer-events: auto;
	  border: 1px solid #cfe5f7;
	  transition: box-shadow .18s ease, border-color .18s ease;
	}
	    .city-suggestions {
      display:none; position:absolute; top:calc(100% + 8px); left:0; right:0;
      max-height:min(340px,55vh); overflow-y:auto; padding:6px;
      border:1px solid #d9e8f5; border-radius:15px; background:rgba(255,255,255,.98);
      box-shadow:0 12px 30px rgba(31,70,105,.2); z-index:2000;
    }
    .city-suggestions.open { display:block; }
    .city-suggestion {
      display:flex; align-items:center; justify-content:space-between; gap:12px;
      width:100%; padding:10px 11px; border:0; border-radius:10px;
      background:transparent; color:#183b56; text-align:left; cursor:pointer;
    }
    .city-suggestion:hover,.city-suggestion:focus-visible,.city-suggestion.active { background:#edf6ff; outline:none; }
    .city-suggestion-main { min-width:0; display:flex; flex-direction:column; gap:2px; }
    .city-suggestion-name { font-size:13px; font-weight:750; }
    .city-suggestion-state { font-size:11px; color:#718096; }
    .city-suggestion-count { flex:0 0 auto; min-width:27px; padding:4px 7px; border-radius:999px; background:#e7f1fb; color:#28618f; font-size:10px; font-weight:800; text-align:center; }
    .city-suggestions-empty { padding:12px; color:#667085; font-size:12px; }

.search-card:focus-within {
	  border-color: #83bce8;
	  box-shadow: 0 0 0 3px rgba(59,130,246,.12), 0 7px 18px rgba(39,101,151,.16);
	}

	.search-row {
	  display: flex;
	  align-items: center;
	  gap: 11px;
	  height: 100%;
	  padding: 0 17px;
	}

    .search-icon {
      display:grid;
      place-items:center;
      width:30px;
      height:30px;
      border-radius:11px;
      background:#d5eaff;
      color:#2877b7;
      font-size:16px;
      flex:0 0 30px;
    }
	
	.credit-text {
	  grid-area: credit;
	  justify-self: start;
	  font-size: 9px;
	  font-weight: 600;
	  color: rgba(120, 78, 20, 0.75);
	  background: transparent;
	  border: none;
	  border-radius: 0;
	  padding: 0 0 0 2px;
	  pointer-events: none;
	  user-select: none;
	  white-space: nowrap;
	  text-shadow: 0 1px 2px rgba(255,255,255,0.75);
	}

    #searchInput {
      width: 100%;
      border: none;
      outline: none;
      font-size: 15px;
      color: var(--text);
      padding: 6px 2px;
      background: transparent;
    }

    #searchInput::placeholder {
      color: #98a2b3;
      font-weight: 400;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      letter-spacing: 0.1px;
    }

    .clear-search {
      border: none;
      background: #eef2f7;
      color: #475467;
      border-radius: 999px;
      width: 26px;
      height: 26px;
      cursor: pointer;
      font-weight: 800;
      display: none;
      flex: 0 0 auto;
    }

    .clear-search.show {
      display: block;
    }

    .count-pill {
	  grid-area: count;
	  justify-self: start;
	  display: inline-flex;
	  align-items: center;
	  width: fit-content;
	  max-width: max-content;
	  height: 30px;
	  padding: 0 10px;
	  background: rgba(255,255,255,0.96);
	  border-radius: 999px;
	  box-shadow: var(--soft-shadow);
	  color: #15466f;
	  font-size: 12px;
	  font-weight: 700;
	  pointer-events: auto;
	  white-space: nowrap;
	  border: 1px solid rgba(255,255,255,0.75);
	}
	 
  .course-filter-card { position: relative; overflow: visible; }
  .search-combo { grid-area:search; display:flex; align-items:stretch; min-width:0; width:100%; height:50px; overflow:visible; position:relative; pointer-events:auto; border-radius:999px; background:rgba(255,255,255,.97); border:1px solid #cfe0f1; box-shadow:0 7px 22px rgba(31,75,112,.18); }
  .search-combo .search-card { flex:7 1 70%; min-width:0; height:100%; border:0; border-radius:999px 0 0 999px; box-shadow:none; background:transparent; }
  .search-combo .search-card:focus-within { box-shadow:none; }
  .search-combo .course-filter-card { display:block !important; flex:3 1 30%; width:30%; min-width:0; border-left:1px solid #d9e5f1; border-radius:0 999px 999px 0; }
  .search-combo .course-filter-trigger { height:100%; min-height:0; border:0; border-radius:0 999px 999px 0; padding:0 8px; background:linear-gradient(135deg,#f2f6ff,#e9efff); color:#294d70; box-shadow:none; font-size:13px; font-weight:700; }
  .search-combo .course-filter-trigger::before { content:"☷"; width:22px; height:22px; flex-basis:22px; border-radius:8px; background:#dce8ff; color:#3869a7; }
  .search-combo .course-filter-trigger::after { color:#4775ae; }
  .search-combo .course-filter-menu { left:auto; right:0; }
  .course-filter-trigger {
    display:flex; align-items:center; justify-content:space-between; gap:10px;
    width:100%; min-width:0; height:58px; padding:0 16px; border:1px solid #ddd8f4;
    border-radius:20px; outline:none;
    background:linear-gradient(135deg, #f7f4ff 0%, #eeeaff 100%);
    color:#51466f; box-shadow:0 5px 16px rgba(91,74,143,.13);
    font:inherit; font-size:14px; text-align:left; cursor:pointer;
    transition:box-shadow .18s ease, border-color .18s ease;
  }
  .course-filter-trigger::before {
    content:"☷";
    display:grid;
    place-items:center;
    width:30px;
    height:30px;
    border-radius:11px;
    background:#e2dcff;
    color:#7055b8;
    font-size:18px;
    line-height:1;
    flex:0 0 30px;
  }
  .course-filter-trigger:hover { border-color:#bfb2eb; box-shadow:0 7px 18px rgba(91,74,143,.17); }
  .course-filter-trigger:focus-visible { outline:3px solid rgba(124,98,190,.16); }
  .course-filter-trigger::after { content:"⌄"; color:#795fc0; font-size:19px; line-height:1; flex:0 0 auto; }
  .course-filter-card.menu-open .course-filter-trigger::after { content:"⌃"; }
  .course-filter-menu {
    display:none; position:absolute; bottom:calc(100% + 10px); top:auto; left:0; right:auto;
    z-index:1200; width:230px; max-width:min(230px, calc(100vw - 36px));
    max-height:min(390px, 48vh); overflow:hidden;
    padding:9px; background:linear-gradient(160deg, #ffffff 0%, #f8faff 100%);
    border:1px solid rgba(148,163,184,.30); border-radius:18px;
    box-shadow:0 16px 38px rgba(15,23,42,.22), 0 2px 8px rgba(15,23,42,.07);
    backdrop-filter:blur(12px);
  }
  .course-filter-menu.open { display:flex; flex-direction:column; }
  .course-filter-option {
    display:flex; align-items:center; gap:11px; min-height:42px;
    padding:9px 10px; margin:2px 0; border:1px solid transparent;
    border-radius:12px; color:#253b50; font-size:14px; font-weight:600;
    line-height:1.2; cursor:pointer; transition:background .15s ease, border-color .15s ease;
  }
  .course-filter-option:hover { background:#eef5fc; border-color:#e1ebf5; }
  .course-filter-option:has(input:checked) {
    background:#eaf3ff; border-color:#c9def5; color:#155b91;
  }
  .course-filter-option input {
    width:18px; height:18px; margin:0; accent-color:#1671b8; flex:0 0 auto;
  }
  .course-filter-swatch {
    width:10px; height:10px; margin:0; border-radius:50%;
    flex:0 0 10px; box-shadow:0 0 0 3px rgba(16,24,40,.06);
  }
  #courseFilterOptions { min-height:0; overflow-y:auto; overscroll-behavior:contain; scrollbar-width:thin; scrollbar-color:#cbd5e1 transparent; }
  .date-filter-card { min-width:0; }
  .date-filter-trigger {
    width:100%; min-width:0; height:58px; padding:0 12px;
    justify-content:center; gap:0; font-size:13px; white-space:nowrap;
    border-radius:16px; background:#f1f7fc; border-color:#d5e5f1;
    color:#245b80;
  }
  .date-filter-trigger::before { display:none; }
  .date-filter-trigger::after { display:block; content:"⌄"; color:#245b80; font-size:19px; line-height:1; margin-left:8px; }
  .date-filter-trigger[aria-expanded="true"] { border-color:#75add4; background:#eaf4fb; }
  .date-filter-trigger[aria-expanded="true"]::after { content:"⌃"; }

  .date-filter-menu { min-width:220px; }
  .date-filter-presets { display:grid; grid-template-columns:1fr 1fr; gap:6px; }
  .date-filter-presets button, .date-filter-custom button { border:1px solid #dce6ef; border-radius:9px; background:#f8fafc; color:#344054; padding:9px 7px; font:inherit; font-size:12px; font-weight:650; cursor:pointer; }
  .date-filter-presets button.active { background:#eaf4ff; border-color:#8fc2ec; color:#155b91; }
  .date-filter-custom { display:grid; gap:7px; margin-top:12px; padding-top:10px; border-top:1px solid #edf0f4; }
  .date-filter-custom > span { font-size:12px; font-weight:750; color:#344054; }
  .date-filter-custom label { display:flex; align-items:center; justify-content:space-between; gap:8px; font-size:12px; color:#667085; }
  .date-filter-custom input { min-width:0; width:145px; padding:6px; border:1px solid #d9e1ea; border-radius:7px; font:inherit; color:#344054; }
  .date-filter-custom button { background:#1d7ed0; border-color:#1d7ed0; color:#fff; }
  .course-filter-menu-header {
    display:flex; align-items:center; justify-content:space-between; gap:8px;
    padding:3px 4px 9px; color:#344054; font-size:12px; font-weight:700;
    border-bottom:1px solid #edf0f4; margin-bottom:8px; flex:0 0 auto;
  }
  .course-filter-clear { border:0; background:transparent; color:#1671b8; font:inherit; font-weight:700; cursor:pointer; padding:4px 6px; }
  .course-filter-search { width:100%; height:38px; flex:0 0 auto; box-sizing:border-box; margin:0 0 7px; padding:0 11px; border:1px solid #d9e1ea; border-radius:9px; outline:none; background:#f8fafc; color:#344054; font:inherit; font-size:13px; }
  .course-filter-search:focus { border-color:#69a9df; background:#fff; box-shadow:0 0 0 2px rgba(22,113,184,.10); }
  #courseFilterOptions { min-height:0; overflow-y:auto; overscroll-behavior:contain; }
  .course-filter-option {
    display:flex; align-items:flex-start; gap:10px; padding:10px 7px;
    border-radius:8px; color:#344054; font-size:13px; line-height:1.35; cursor:pointer;
  }
  .course-filter-option:hover { background:#f3f7fb; }
  .course-filter-option input { width:17px; height:17px; margin:0; accent-color:#1671b8; flex:0 0 auto; }
  .course-filter-swatch {
    width:11px; height:11px; margin:3px 0 0 1px; border-radius:50%;
    flex:0 0 11px; box-shadow:0 0 0 2px rgba(255,255,255,.95), 0 0 0 3px rgba(16,24,40,.10);
  }

  .map-actions {
	  pointer-events: auto;
	  display: flex;
	  align-items: center;
	  gap: 10px;
	  justify-self: start;
	}

	.map-action {
	  display: flex;
	  flex-direction: column;
	  align-items: center;
	  gap: 4px;
	}

	.map-action-btn {
	  width: 46px;
	  height: 46px;
	  padding: 0;
	  border: none;
	  border-radius: 50%;
	  background: white;
	  color: #15466f;
	  box-shadow: var(--soft-shadow);
	  cursor: pointer;
	  display: grid;
	  place-items: center;
	  font-weight: 800;
	  border: 1px solid rgba(255,255,255,0.75);
	}

	.map-action-label {
	  background: rgba(255,255,255,0.96);
	  color: #15466f;
	  font-size: 11px;
	  font-weight: 800;
	  padding: 3px 7px;
	  border-radius: 999px;
	  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.12);
	}
	
	.search-card {
	  grid-area: search;
	}

	.course-filter-card {
	  grid-area: course-filter;
	  position: relative;
	  background: white;
	  border-radius: 18px;
	  box-shadow: var(--shadow);
	  overflow: visible;
	  pointer-events: auto;
	  border: 1px solid rgba(255,255,255,0.7);
	}

	#courseFilter {
	  display: block;
	  width: 100%;
	  min-width: 0;
	  height: 49px;
	  padding: 0 14px;
	  border: 0;
	  outline: none;
	  background: white;
	  color: #667085;
	  font: inherit;
	  font-size: 14px;
	  cursor: pointer;
	}

	.map-actions {
	  grid-area: actions;
	  justify-self: start;
	}

	.count-pill {
	  grid-area: count;
	}

    .near-me-blue-dot,
    .user-location-dot {
      width: 18px;
      height: 18px;
      background: #1a73e8;
      border: 3px solid white;
      border-radius: 50%;
      box-shadow:
        0 0 0 2px rgba(26, 115, 232, 0.25),
        0 0 0 8px rgba(26, 115, 232, 0.14);
    }


    
    .course-marker-pin {
      display: block;
      width: 26px;
      height: 34px;
      filter: drop-shadow(0 2px 3px rgba(15, 23, 42, 0.38));
    }

    .course-marker-pin svg {
      display: block;
      width: 26px;
      height: 34px;
      overflow: visible;
    }

    /* Keep city-wide views clean; permanent course labels appear when zoomed in. */
    .course-labels-hidden .leaflet-tooltip.date-label-tooltip {
      display: none !important;
    }
    .leaflet-tooltip.date-label-tooltip {
      background: transparent;
      border: 0;
      border-radius: 0;
      padding: 0;
      box-shadow: none;
      white-space: nowrap;
      text-align: center;
      contain: layout paint;
    }
    .course-label-card {
      display: block;
      position: relative;
      padding: 4px 8px 4px 9px;
      border: 1px solid rgba(255,255,255,.96);
      border-left: 3px solid var(--course-color, #64748b);
      border-radius: 8px;
      background: rgba(255,255,255,.94);
      box-shadow: 0 2px 7px rgba(15,23,42,.18);
      color: #183b56;
      line-height: 1.15;
      backdrop-filter: blur(3px);
    }
    /* Permanent Ashram landmarks: the supplied Vishalakshi Mantap photo is shared by all locations. */
    .ashram-landmark-icon { background: transparent; border: 0; }
    .ashram-landmark-ring {
      display: block; width: 40px; height: 40px; padding: 2px;
      border: 3px solid #397bc5; border-radius: 50%; overflow: hidden;
      background: #fff; box-shadow: 0 2px 8px rgba(15, 23, 42, .38);
    }
    .ashram-landmark-ring img {
      display: block; width: 100%; height: 100%; border-radius: 50%;
      object-fit: cover;
    }
    .ashram-column-heading-icon { background: transparent; border: 0; }
    .ashram-column-heading {
      box-sizing: border-box; width: 100%; padding: 7px 5px;
      border-radius: 9px; border: 1px solid #d5e3ef;
      background: rgba(255,255,255,.97); color: #174a78;
      box-shadow: 0 2px 7px rgba(15,23,42,.16);
      font-size: 10px; line-height: 1.15; font-weight: 850;
      text-align: center; white-space: normal;
    }
    .leaflet-tooltip.ashram-landmark-tooltip {
      border: 1px solid #c9ddf2; border-radius: 8px; padding: 5px 8px;
      color: #174a78; background: rgba(255,255,255,.97);
      box-shadow: 0 2px 8px rgba(15,23,42,.18); font-weight: 700;
    }

    .course-marker-dot {
      display:block;
      width:17px;
      height:17px;
      border:1.5px solid rgba(255,255,255,.98);
      border-radius:50%;
      box-sizing:border-box;
      background-image:
        radial-gradient(circle at 32% 26%,
          rgba(255,255,255,.98) 0%,
          rgba(255,255,255,.58) 13%,
          rgba(255,255,255,0) 34%),
        radial-gradient(circle at 68% 76%,
          rgba(0,0,0,.38) 0%,
          rgba(0,0,0,.12) 34%,
          rgba(0,0,0,0) 68%);
      box-shadow:
        inset 0 1px 2px rgba(255,255,255,.65),
        inset 0 -2px 3px rgba(0,0,0,.2),
        0 1px 4px rgba(15,23,42,.38);
    }
    .pin-course-label { display:block; font-size:10px; font-weight:800; color:#183b56; }
    .pin-date-label { display:block; margin-top:2px; font-size:8.5px; font-weight:650; color:#667085; }
	


    .leaflet-tooltip.date-label-tooltip::before {
      display: none;
    }

    .leaflet-popup-content-wrapper {
      border-radius: 20px;
      box-shadow: var(--shadow);
    }

    .leaflet-popup-content {
      margin: 0;
      width: 330px !important;
    }

    .popup {
	  padding: 14px 16px;
	  max-width: 330px;
	  position: relative;
	}

    .popup .course-code {
      position: absolute;
      top: 14px;
      right: 14px;
      color: #667085;
      background: #f2f4f7;
      border-radius: 999px;
      padding: 4px 8px;
      font-size: 11px;
      font-weight: 800;
    }

    .popup .badge {
      display: inline-block;
      padding: 5px 10px;
      border-radius: 999px;
      background: #e8f4ff;
      color: var(--blue);
      font-size: 12px;
      font-weight: 800;
      margin-bottom: 9px;
      max-width: 205px;
    }

    .popup h3 {
      margin: 0 0 9px;
      font-size: 18px;
      line-height: 1.16;
      color: var(--blue);
      letter-spacing: -0.01em;
      padding-right: 68px;
    }

    .popup .summary {
	  display: grid;
	  gap: 5px;
	  margin: 0 0 8px;
	}

	.popup .row {
	  font-size: 13.4px;
	  line-height: 1.28;
	  color: #344054;
	}

    .popup .label {
      font-weight: 800;
      color: #1f2937;
    }

    .popup .buttons {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 8px;
      margin-top: 12px;
    }

    .popup a.btn {
      display: block;
      text-align: center;
      padding: 8px 7px;
      border-radius: 10px;
      text-decoration: none;
      font-size: 12.5px;
      font-weight: 800;
      box-shadow: 0 2px 7px rgba(0,0,0,0.10);
      white-space: nowrap;
    }

    .popup a.register {
      background: var(--green);
      color: white;
    }

    .popup a.whatsapp {
      background: var(--whatsapp);
      color: white;
    }

    .popup a.course-share {
      position: absolute;
      top: 42px;
      right: 19px;
      width: 29px;
      height: 29px;
      display: flex;
      align-items: center;
      justify-content: center;
      border-radius: 50%;
      color: #128c7e;
      background: #e8f7f3;
      border: 1px solid #c8ebe2;
      text-decoration: none;
      transition: background 0.15s ease, transform 0.15s ease;
    }

    .popup a.course-share:hover {
      background: #d5f1e9;
      transform: scale(1.06);
    }

    .popup a.course-share svg {
      width: 16px;
      height: 16px;
      display: block;
    }

    .popup a.call {
      background: var(--blue);
      color: white;
    }

    .popup a.disabled {
      background: #e7eaf0;
      color: #7b8494;
      pointer-events: none;
      box-shadow: none;
    }

    .marker-cluster-small,
    .marker-cluster-medium,
    .marker-cluster-large {
      background-color: rgba(29,126,208,0.18);
    }

    .marker-cluster-small div,
    .marker-cluster-medium div,
    .marker-cluster-large div {
      background: linear-gradient(135deg, #ffd54f, #ff9f43);
      color: #27364a;
      font-weight: 800;
    }

    @media (max-width: 800px) {
       .search-combo { height:50px; }
      .search-combo .course-filter-card { flex-basis:124px; width:124px; }
      .search-combo .course-filter-trigger { height:100%; padding:0 8px; gap:5px; font-size:11px; white-space:nowrap; }
      .course-filter-menu { width:220px; max-width:calc(100vw - 36px); max-height:42vh; }
	  .top-panel {
		  left: 10px;
		  bottom: 12px;
		  width: calc(100vw - 20px);
		  max-width: 520px;
		  min-width: 0;
		  grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr) minmax(0, 1fr);
		  "actions" "search" "count" "credit";
		  gap: 7px;
		  background: transparent;
		  padding: 0;
		  box-shadow: none;
		  border-radius: 0;
		}
		
	  .search-card,
		.course-filter-card {
		  width: 100%;
		  min-width: 0;
		}

		#courseFilter {
		  height: 46px;
		  padding: 0 10px;
		  font-size: 12px;
		}

		.search-card input {
		  font-size: 14px;
		}

	  .search-row {
		padding: 0 12px;
	  }

      #searchInput {
        flex:1 1 0;
        min-width:0;
        width:0;
        font-size:14px;
      }

      .search-combo .course-filter-trigger { min-width:0; }

	 .count-pill {
	  grid-column: 1 / -1;
	  justify-self: start;
	  width: fit-content;
	  max-width: max-content;
	  height: 28px;
	  font-size: 11.5px;
	  padding: 0 9px;
	  background: rgba(255,255,255,0.96);
	  box-shadow: var(--soft-shadow);
	  border-radius: 999px;
	}

		 .map-actions {
		justify-self: start;
	  }

	  .map-action-btn {
		width: 46px;
		height: 46px;
		padding: 0;
		border-radius: 50%;
	  }

      

      .popup {
        padding: 14px;
      }

      .popup h3 {
        font-size: 17px;
        padding-right: 62px;
      }

      .popup .row {
        font-size: 13px;
      }

     .popup .buttons {
	  display: grid;
	  grid-template-columns: repeat(3, minmax(0, 1fr));
	  gap: 8px;
	  margin-top: 10px;
	}

      .popup a.btn {
	  height: 52px;
	  padding: 6px 4px;
	  border-radius: 13px;
	  font-size: 11px;
	  font-weight: 800;
	  display: flex;
	  flex-direction: column;
	  align-items: center;
	  justify-content: center;
	  gap: 3px;
	}
	
	.popup a.btn .btn-icon {
	  font-size: 17px;
	  line-height: 1;
	}
	
	.popup a.btn .btn-text {
	  font-size: 11px;
	  line-height: 1;
	}
	  
	 

  
.leaflet-tooltip.date-label-tooltip {
        font-size: 10px;
        padding: 4px 7px;
      }
	  
	  .leaflet-popup {
		  max-width: calc(100vw - 24px) !important;
		}

		.leaflet-popup-content-wrapper {
		  max-width: calc(100vw - 24px) !important;
		}

		.leaflet-popup-content {
		  width: calc(100vw - 40px) !important;
		  max-width: 292px !important;
		}
    }

    /* Mobile-first viewport, safe-area and touch refinements */
    html, body { min-height:100%; }
    #map { height:100vh; height:100dvh; }
    .top-panel {
      bottom:calc(12px + env(safe-area-inset-bottom, 0px) + var(--keyboard-inset, 0px));
    }
    .leaflet-control-zoom a {
      width:40px !important;
      height:40px !important;
      line-height:40px !important;
      font-size:22px !important;
    }
    button, input, .course-filter-option, .city-suggestion { touch-action:manipulation; }
    @media (max-width:800px) {
      .top-panel {
        left:50%;
        right:auto;
        transform:translateX(-50%);
        bottom:calc(10px + env(safe-area-inset-bottom, 0px) + var(--keyboard-inset, 0px));
        width:min(420px, calc(100vw - 56px));
        max-width:calc(100vw - 56px);
        display:grid;
        grid-template-columns:minmax(0, 1fr);
        grid-template-areas:
          "actions"
          "search"
          "course-filter"
          "count"
          "credit";
        gap:6px;
      }
      .top-panel .search-card {
        width:100%;
        min-width:0;
      }
      .top-panel .course-filter-card {
        width:min(180px, 52%);
        max-width:180px;
        min-width:0;
        justify-self:start;
      }
      /* Date filtering remains available on larger screens; remove its
         large trigger from the compact phone layout as requested. */
      .top-panel .date-filter-card {
        display:none;
      }
      .top-panel .course-filter-trigger,
      .top-panel .date-filter-trigger {
        width:100%;
        justify-content:space-between;
      }
      .search-card, .course-filter-trigger { height:44px; min-height:44px; }
      .search-row { gap:8px; padding:0 10px; min-height:44px; }
      .search-icon { width:28px; height:28px; flex-basis:28px; }
      #searchInput { font-size:16px; } /* prevents iOS focus zoom */
      .clear-search { width:32px; height:32px; }
      .course-filter-trigger { justify-content:space-between; height:44px; min-height:44px; padding:0 9px; font-size:12px; border-radius:14px; }
      .course-filter-trigger::before { width:24px; height:24px; flex-basis:24px; border-radius:8px; font-size:15px; }
      .course-filter-trigger::after { font-size:16px; }
      .course-filter-menu {
        max-height:min( min(62dvh, 520px), calc(100dvh - 190px - env(safe-area-inset-top, 0px)) );
        bottom:calc(100% + 8px);
      }
      .course-filter-option { min-height:44px; align-items:center; padding:10px 8px; }
      .course-filter-option input { width:20px; height:20px; }
      .course-filter-search { height:44px; font-size:16px; }
      .course-filter-clear { min-height:40px; padding:8px; }
      .map-action-btn { width:48px; height:48px; }
      .map-action-label { font-size:11px; padding:4px 8px; }
      .count-pill { min-height:30px; }
      .leaflet-control-zoom { margin-top:12px !important; margin-right:10px !important; }
      .leaflet-control-zoom a { width:44px !important; height:44px !important; line-height:44px !important; }
      .leaflet-popup-content { max-height: min(48dvh, 360px); overflow-y:auto; }
      .leaflet-popup-close-button { width:36px !important; height:36px !important; font-size:24px !important; }
    }
    @media (max-width:380px) {
      .top-panel { left:50%; right:auto; width:calc(100vw - 40px); max-width:calc(100vw - 40px); gap:6px; }
      .course-filter-trigger { gap:5px; height:44px; min-height:44px; padding:0 7px; font-size:11.5px; }
      .search-row { padding:0 8px; }
      .search-icon { width:26px; height:26px; flex-basis:26px; }
      .credit-text { font-size:8px; }
    }
    @media (max-height:520px) and (orientation:landscape) {
      .top-panel { gap:5px; bottom:calc(6px + env(safe-area-inset-bottom, 0px) + var(--keyboard-inset, 0px)); }
      .map-actions { display:none; }
      .search-card, .course-filter-trigger { height:46px; min-height:44px; }
      .count-pill { height:24px; }
      .credit-text { display:none; }
      .course-filter-menu { max-height:55dvh; }
    }
  
    /* Unified search capsule: keep the course control embedded in the input shell. */
    .top-panel {
      display:grid !important;
      grid-template-columns:minmax(0,1fr) !important;
      grid-template-areas:"actions" "search" "count" "credit" !important;
      gap:8px !important;
    }
    .search-combo { grid-area:search !important; width:100%; }
    .top-panel .search-card { width:auto; min-width:0; }
    .top-panel .course-filter-card { width:148px; max-width:none; min-width:0; }
    @media (max-width:800px) {
      .top-panel {
        left:50%;
        right:auto;
        transform:translateX(-50%);
        bottom:calc(12px + env(safe-area-inset-bottom, 0px) + var(--keyboard-inset, 0px));
        width:min(420px, calc(100vw - 40px));
        max-width:min(420px, calc(100vw - 40px));
      }
      .search-combo {
        height:52px;
        width:100%;
        border-radius:999px;
        overflow:visible;
      }
      .search-combo .search-card {
        flex:1 1 auto;
        min-width:0;
        border-radius:999px;
      }
      .top-panel .course-filter-card {
        flex:0 0 116px;
        width:116px;
        border:0;
        border-radius:999px;
        padding:4px 4px 4px 0;
        background:transparent;
      }
      .search-combo .course-filter-trigger {
        width:100%;
        height:100%;
        min-height:0;
        border:0;
        border-radius:999px;
        padding:0 10px;
        background:linear-gradient(135deg,#edf4ff,#e2edff);
        box-shadow:inset 0 1px 2px rgba(45,87,130,.08);
        font-size:12px;
      }
      .search-combo .course-filter-trigger::before {
        width:23px;
        height:23px;
        flex-basis:23px;
        border-radius:50%;
      }
      .search-combo .course-filter-trigger::after { font-size:16px; }
      .search-row { padding:0 10px; gap:7px; }
      #searchInput { font-size:16px; }
    }

  </style>
  <!-- Google Analytics -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-B3FD80G096"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag("js", new Date());
  gtag("config", "G-B3FD80G096");
</script>
</head>

<body>
  <div id="map"></div>



	  <div class="top-panel">
      <div class="search-combo">
        <div class="search-card">
          <div class="search-row">
            <span class="search-icon">🔍</span>
            <input id="searchInput" type="text" placeholder="" autocomplete="off" aria-autocomplete="list" aria-controls="citySuggestions" />
            <button id="clearSearchBtn" class="clear-search" onclick="resetFilters()" title="Clear search">×</button>
            <div id="citySuggestions" class="city-suggestions" role="listbox" aria-label="City suggestions"></div>
          </div>
        </div>
        <div class="course-filter-card" id="courseFilterCard">
          <button id="courseFilterTrigger" class="course-filter-trigger" type="button" aria-label="Course Type" aria-expanded="false" aria-controls="courseFilterMenu">Course Type</button>
          <div id="courseFilterMenu" class="course-filter-menu" role="group" aria-label="Course filters"><div id="courseFilterOptions"></div></div>
        </div>
      </div>
      <div class="map-actions">
		<div class="map-action">
		  <button class="map-action-btn" onclick="goToMyLocation()" title="Near Me">
			<span class="near-me-blue-dot"></span>
		  </button>
		  <div class="map-action-label">Near Me</div>
		</div>
	  </div>

	  <div id="stats" class="count-pill">Loading courses...</div>
	  <div class="credit-text">Designed by Tejas Samel for greater good</div>
	</div>

  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/@turf/turf@7/turf.min.js"></script>

  <script>
    let allCourses = [];
    // Presentation-only selection state. Source course records are never rewritten.
    let selectedCourseCategories = new Set();
    let activeDateFilter = null;
    const coursePresentationCache = new WeakMap();
    const courseSearchTextCache = new WeakMap();
    let knownTeacherSearchNames = [];
    let knownCourseSearchTerms = [];
    let selectableCourseCount = 0;
    let markerCluster;
    let map;
    let courseMarkerEntries = [];
    let ashramProgramRecords = [];
    let indiaFocusOverlay = null;
    let indiaBoundaryLayer = null;
    let indiaBoundaryFeature = null;
    let indiaBoundaryReady = null;
    // Keep the currently displayed marker set so searches only add/remove
    // changed markers instead of clearing and rebuilding the whole cluster.
    let activeMapMarkers = new Set();
    let lastRenderedSearchTerm = null;
	let searchTrackTimer = null;
	let lastTrackedSearch = "";

    let userLocationMarker = null;
    let nearMeLocationRequested = false;
    let userAccuracyCircle = null;
    let hasCenteredOnUser = false;

    const userLocationIcon = L.divIcon({
      className: "",
      html: '<div class="user-location-dot"></div>',
      iconSize: [18, 18],
      iconAnchor: [9, 9]
    });

    const courseTypeNames = {
      "74889": "Happiness Program",
      "313040": "Happiness Program",
      "56368": "Rural Happiness Program",
      "510212": "Happiness Program For Youth",
      "377155": "Happiness Program For Youth"
    };
	
	function trackEvent(eventName, params = {}) {
	  if (typeof gtag === "function") {
		gtag("event", eventName, params);
	  }
	}

    function indiaBoundaryPath(width, height) {
      if (!indiaBoundaryFeature || !map) return "";
      const geometry = indiaBoundaryFeature.geometry;
      const polygons = geometry.type === "Polygon" ? [geometry.coordinates] : geometry.coordinates;
      const commands = [];
      polygons.forEach(polygon => {
        polygon.forEach(ring => {
          ring.forEach((coordinate, index) => {
            const point = map.latLngToContainerPoint([coordinate[1], coordinate[0]]);
            commands.push((index === 0 ? "M" : "L") + point.x.toFixed(1) + " " + point.y.toFixed(1));
          });
          commands.push("Z");
        });
      });
      return commands.join(" ");
    }

    function updateIndiaFocusMask() {
      if (!map || !indiaFocusOverlay || !indiaBoundaryFeature) return;
      const size = map.getSize();
      const path = indiaBoundaryPath(size.x, size.y);
      // CSS mask images use the SVG image's alpha channel in Chromium.
      // Build the outside area as a white even-odd path with India cut out;
      // an SVG <mask> using black fill alone can remain opaque in alpha mode.
      const outsidePath = 'M0 0 H' + size.x + ' V' + size.y + ' H0 Z ' + path;
      const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + size.x + '" height="' + size.y + '" viewBox="0 0 ' + size.x + ' ' + size.y + '">' +
        '<path d="' + outsidePath + '" fill="white" fill-rule="evenodd" clip-rule="evenodd"/></svg>';
      const maskUrl = 'url("data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg) + '")';
      indiaFocusOverlay.style.webkitMaskImage = maskUrl;
      indiaFocusOverlay.style.maskImage = maskUrl;
      indiaFocusOverlay.style.webkitMaskSize = "100% 100%";
      indiaFocusOverlay.style.maskSize = "100% 100%";
    }

    async function initIndiaFocus() {
      try {
        const response = await fetch("india-boundary-simplified.geojson", { cache: "force-cache" });
        if (!response.ok) throw new Error("India boundary file could not be loaded");
        const boundaryData = await response.json();
        if (!window.turf || !boundaryData.features?.length) throw new Error("Boundary geometry or Turf library unavailable");

        // Dissolve state/UT polygons so the focus mask follows the national
        // outline only, without creating blur seams along internal state borders.
        indiaBoundaryFeature = turf.union(turf.featureCollection(boundaryData.features));
        // Keep the national outline above the outside-focus overlay.
        if (!map.getPane("indiaBoundaryPane")) {
          map.createPane("indiaBoundaryPane");
          map.getPane("indiaBoundaryPane").style.zIndex = "460";
          map.getPane("indiaBoundaryPane").style.pointerEvents = "none";
        }
        indiaBoundaryLayer = L.geoJSON(indiaBoundaryFeature, {
          pane: "indiaBoundaryPane",
          interactive: false,
          style: { color: "#f28c28", weight: 1.5, opacity: 0.95, fillOpacity: 0 }
        }).addTo(map);

        // Outside-country blur intentionally disabled; keep only the India outline.
      } catch (error) {
        console.error("India focus effect could not be applied:", error);
      }
    }

    function getDefaultMapZoom() {
      // A portrait phone needs a wider initial view to fit India's west and
      // east edges; retain the existing closer framing on desktop/tablet.
      return window.matchMedia("(max-width: 700px)").matches ? 4 : 5;
    }

    function initMap() {
      // Start focused on India, but allow users to pan out to neighbouring
      // countries. Use one zoom level wider on portrait/mobile-sized screens
      // so the full country is visible on first load.
      map = L.map("map", {
        zoomControl: false,
        tap: true,
        touchZoom: true,
        doubleClickZoom: true
      }).setView([22.8, 82.0], getDefaultMapZoom());
      // Zoom is handled by pinch/touch gestures; omit +/- buttons to keep the map clear.

      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        minZoom: 3,
        maxZoom: 19,
        attribution: "&copy; OpenStreetMap contributors"
      }).addTo(map);

      indiaBoundaryReady = initIndiaFocus();

     markerCluster = L.markerClusterGroup({
        showCoverageOnHover: false,
        maxClusterRadius: 45,
        spiderfyOnMaxZoom: true,
        zoomToBoundsOnClick: true,
        animate: false,
        animateAddingMarkers: false,
        chunkedLoading: true,
        removeOutsideVisibleBounds: true
      });

      map.addLayer(markerCluster);

      map.on("zoomend moveend", scheduleCourseLabelLayout);
    }

    function startLiveLocation() {
      if (!navigator.geolocation) {
        alert("Location is not supported by this browser.");
        return;
      }

      navigator.geolocation.watchPosition(
        position => {
          const lat = position.coords.latitude;
          const lng = position.coords.longitude;
          const accuracy = position.coords.accuracy || 0;

          if (!userLocationMarker) {
            userLocationMarker = L.marker([lat, lng], {
              icon: userLocationIcon,
              zIndexOffset: 1000
            }).addTo(map);

            userLocationMarker.bindPopup("You are here");
          } else {
            userLocationMarker.setLatLng([lat, lng]);
          }

          if (!userAccuracyCircle) {
            userAccuracyCircle = L.circle([lat, lng], {
              radius: accuracy,
              weight: 1,
              fillOpacity: 0.08
            }).addTo(map);
          } else {
            userAccuracyCircle.setLatLng([lat, lng]);
            userAccuracyCircle.setRadius(accuracy);
          }

          if (!hasCenteredOnUser) {
            map.setView([lat, lng], 13);
            hasCenteredOnUser = true;
          }
          if (parseSmartCourseSearch(document.getElementById("searchInput")?.value)?.isNearMe) { lastRenderedSearchTerm = ""; renderMarkers(); }
        },
        error => {
          nearMeLocationRequested = false;
          console.log("Location permission not granted or unavailable.", error);
          if (parseSmartCourseSearch(document.getElementById("searchInput")?.value)?.isNearMe) document.getElementById("stats").textContent = "Allow location access to find nearby courses.";
        },
        {
          enableHighAccuracy: true,
          maximumAge: 10000,
          timeout: 15000
        }
      );
    }

    function goToMyLocation() {
	  trackEvent("near_me_click");

	  const searchInput = document.getElementById("searchInput");
	  if (searchInput) {
		searchInput.value = "";
	  }

	  renderMarkers();

	  if (userLocationMarker) {
		map.setView(userLocationMarker.getLatLng(), 14);
	  } else {
		startLiveLocation();
	  }
	}
    function clean(value) {
      if (value === null || value === undefined) return "";
      return String(value).trim();
    }

    function escapeHtml(value) {
      return clean(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
    }

    // Only these user-facing groups appear in the filter. Internal
    // categories remain unchanged for search and marker classification.
    const COURSE_CATEGORY_ORDER = [
      "Happiness Program",
      "Advance Meditation Program",
      "Sahaj Samadhi",
      "Sanyam 1",
      "Sanyam 2",
      "VTP",
      "DSN",
      "Blessings Program",
      "Sri Sri Yoga Courses",
      "Intuition Process",
      "Shakti Kriya",
      "Wellness Program"
    ];

    const COURSE_CATEGORY_LABELS = {
      "Happiness Program": "Happiness",
      "Advance Meditation Program": "AMP",
      "Blessings Program": "Blessings",
      "Sri Sri Yoga Courses": "Yoga",
      "Intuition Process": "Intuition",
      "Wellness Program": "Wellness"
    };

    // Returns display metadata only; never adds or changes properties on source records.
    function classifyCourseTitle(rawTitle) {
      const title = clean(rawTitle);
      const t = title.toLowerCase();
      if (!t) return null;

      if (/^sssk\b|sri sri sanskar/.test(t)) {
        const label = /ramayan/.test(t) ? "SSSK Ramayan"
          : /foundation/.test(t) ? "SSSK Foundation" : "SSSK Program";
        return { category: "SSSK", label };
      }
      if (/^yltp\b/.test(t)) return { category: "Happiness Program", label: "YLTP" };
      if (/^wltp\b/.test(t)) return { category: "Happiness Program", label: "WLTP" };
      if (/happiness/.test(t)) {
        return { category: "Happiness Program", label: /youth/.test(t) ? "HP – Youth" : /rural/.test(t) ? "Rural HP" : "HP" };
      }
      if (/sahaj samadhi|dhyana yoga/.test(t)) return { category: "Sahaj Samadhi", label: "Sahaj" };
      // Intuition Process is its own program family, not a generic Kids Programs alias.
      // Match all published IP age groups and vacation variants under one category.
      if (/^ip\s*junior\b/.test(t)) return { category: "Intuition Process", label: "IP Junior" };
      if (/^ip\s*kids\b/.test(t)) return { category: "Intuition Process", label: "IP Kids" };
      if (/^ip\s*teens\b/.test(t)) return { category: "Intuition Process", label: "IP Teens" };
      if (/^ip\s*2\b|^ip2\b/.test(t)) return { category: "Intuition Process", label: "IP2" };
      if (/medha/.test(t)) return { category: "Intuition Process", label: "Medha" };
      if (/utkarsh/.test(t)) return { category: "Intuition Process", label: "Utkarsh" };
      if (/^kyc$/.test(t)) return { category: "Kids Programs", label: "KYC" };
      if (/^kyt$/.test(t)) return { category: "Kids Programs", label: "KYT" };
      if (/rural artexcel/.test(t)) return { category: "Kids Programs", label: "Rural ArtExcel" };
      if (/rural yes/.test(t)) return { category: "Kids Programs", label: "Rural YES" };

      if (/amp|advance(?:d)? meditation program|advance course/.test(t)) {
        const duration = t.match(/\b([457])\s*[- ]?\s*days?\b/);
        const label = /intensive/.test(t) ? "Intensive AMP"
          : /busy\s*bee/.test(t) ? "BusyBee AMP"
          : /rural/.test(t) ? "Rural AMP"
          : /youth/.test(t) ? "Youth AMP"
          : /weekly/.test(t) ? "Weekly AMP"
          : duration && duration[1] !== "4" ? duration[1] + "-Day AMP" : "AMP";
        return { category: "Advance Meditation Program", label };
      }
      if (/^dsn\b/.test(t) || /\bdsn youth\b/.test(t)) return { category: "DSN", label: /youth/.test(t) ? "DSN Youth" : "DSN" };
      if (/^vtp\b|rural vtp/.test(t)) return { category: "VTP", label: /rural/.test(t) ? "Rural VTP" : "VTP" };
      if (/sanyam/.test(t)) return { category: /\blevel\s*2\b|\bsanyam\s*2\b/.test(t) ? "Sanyam 2" : "Sanyam 1", label: /\blevel\s*2\b|\bsanyam\s*2\b/.test(t) ? "Sanyam 2" : "Sanyam 1" };
      if (/blessing/.test(t)) return { category: "Blessings Program", label: "Blessing" };
      if (/wellness program|wp-su|quit\s*tobacco|tobacco cessation|quit\s*smoking/.test(t)) return { category: "Wellness Program", label: /substance|wp-su|rehab/.test(t) ? "Wellness – Substance Users" : /quit\s*tobacco|tobacco cessation|quit\s*smoking/.test(t) ? "Quit Tobacco" : "Wellness Program" };
      if (/eternity process/.test(t)) return { category: "Eternity", label: "Eternity" };
      if (/shakti kriya/.test(t)) return { category: "Shakti Kriya", label: "Shakti Kriya" };

      if (/ssy\s?-|sri sri yoga|yoga ttc|yoga teacher training|hatha yoga|lemurrian yoga|padmasadhana|spine\s?care yoga|face yoga/.test(t)) {
        const label = /face yoga/.test(t) ? "Face Yoga"
          : /spine\s?care/.test(t) ? "Spine Care Yoga"
          : /padmasadhana/.test(t) ? "Padmasadhana Training"
          : /lemurrian/.test(t) ? "Lemurrian Yoga"
          : /deep dive/.test(t) ? "Yoga Deep Dive"
          : /hatha yoga/.test(t) ? "Hatha Yoga"
          : /200h/.test(t) ? "200H Yoga TTC"
          : /300h/.test(t) ? "300H Yoga TTC"
          : /prenatal/.test(t) ? "Prenatal Yoga TTC"
          : /children yoga/.test(t) ? "Children Yoga TTC"
          : /hybrid/.test(t) ? "Hybrid Yoga TTC"
          : /yoga ttc level 1/.test(t) ? "Yoga TTC Level 1"
          : /yoga ttc level 2/.test(t) ? "Yoga TTC Level 2"
          : /teacher training/.test(t) ? "Yoga TTC"
          : "Sri Sri Yoga";
        return { category: "Sri Sri Yoga Courses", label };
      }

      // Follow Up, Satsang, agriculture, knowledge/meditation/puja, YPDS,
      // retreats, Beyond Breath, Others and unknown titles are intentionally
      // absent from the selector. Their source records remain untouched.
      return null;
    }

    function getCoursePresentation(course) {
      if (coursePresentationCache.has(course)) return coursePresentationCache.get(course);
      const presentation = classifyCourseTitle(course && course.title) ||
        (course && course.is_ashram_programme ? { category: "Ashram Programmes", label: "Ashram Programme" } : null);
      coursePresentationCache.set(course, presentation);
      return presentation;
    }

    function getCourseType(course) {
      const ctype = clean(course.ctype);
      return courseTypeNames[ctype] || clean(course.title) || "Course";
    }

    function normalizePhoneForLink(phone) {
      const digits = clean(phone).replace(/\D/g, "");

      if (!digits) return "";
      if (digits.length === 10) return "91" + digits;
      if (digits.length > 10 && digits.startsWith("91")) return digits;

      return digits;
    }

    function shortDateLabel(startDate, endDate) {
      const start = clean(startDate);
      if (!start) return "";

      // Keep permanent map labels compact; the popup retains the full date.
      const isoDate = start.match(/^(\d{4})-(\d{2})-(\d{2})$/);
      if (isoDate) {
        const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
        const monthIndex = Number(isoDate[2]) - 1;
        const day = Number(isoDate[3]);
        if (monthIndex >= 0 && monthIndex < 12 && day >= 1 && day <= 31) {
          return `${day} ${months[monthIndex]}`;
        }
      }

      const startParts = start.split(" ");
      if (startParts.length >= 2) {
        return `${startParts[0]} ${startParts[1]}`;
      }
      return start;
    }

    function createWhatsAppMessage(course) {
	  const title = clean(course.title || getCourseType(course) || "Art of Living Program");
	  const startDate = clean(course.start_date);
	  const address = clean(course.address);

	  let message = "Hi, I want to know more about this Art of Living program.";
	  message += "\n\nCourse: " + title;

	  if (startDate) message += "\nDate: " + startDate;
	  if (address) message += "\nAddress: " + address;

	  return encodeURIComponent(message);
	}

    function createShareMessage(course) {
      const title = clean(course.title || getCourseType(course));
      const startDate = clean(course.start_date);
      const endDate = clean(course.end_date);
      const timings = clean(course.weekday_timings || course.weekend_timings);
      const address = clean(course.address);
      const city = clean(course.city);
      const contactName = clean(course.contact_name);
      const phone = clean(course.phone);
      const registerUrl = clean(course.register_url);

      const lines = [
        "🌿 ART OF LIVING COURSE",
        "✨ " + title,
        "",
        startDate ? "📅 Date: " + startDate + (endDate && endDate !== startDate ? " to " + endDate : "") : "",
        timings ? "🕒 Time: " + timings : "",
        address ? "📍 Address: " + address : "",
        city ? "City: " + city : "",
        "",
        contactName || phone ? "📞 CONTACT" : "",
        contactName ? "Contact person: " + contactName : "",
        phone ? "Phone: " + phone : "",
        "",
        registerUrl ? "🔗 Register here: " + registerUrl : ""
      ];

      return lines.filter((line, index) => line || (index > 0 && lines[index - 1] && lines.slice(index + 1).some(Boolean))).join("\n");
    }

    function createPopup(course) {
      const titleRaw = clean(course.title || getCourseType(course));
		const title = escapeHtml(titleRaw);
      const courseCode = escapeHtml(course.course_id || course.id || course.sao_id || "");

      const startDate = escapeHtml(course.start_date);
      const endDate = escapeHtml(course.end_date);
      const weekday = escapeHtml(course.weekday_timings);
      const weekend = escapeHtml(course.weekend_timings);
      const address = escapeHtml(course.address);
      const city = escapeHtml(course.city);
      const pincode = escapeHtml(course.pincode);
      const teachers = escapeHtml(course.teachers);
      const phone = escapeHtml(course.phone);
      const fee = escapeHtml(course.course_fee);
      const currency = escapeHtml(course.currency || "INR");

      // All programmes at the VVKI / Kailash Ashram venue in the
      // Gopalpur–Palampur area must go through the Ashram Linktree.
      // Do not expose individual course registration links for this venue.
      const dharamshalaVenueText = [
        course.ashram_name, course.address, course.address_short,
        course.center_name, course.city, course.location
      ].map(clean).join(" ");
      const isDharamshalaAshram = !!course.is_ashram_programme && (
        /kailash|dharamshala|vvki|gujrehra|gopalpur/i.test(dharamshalaVenueText)
      );
      const moreDetailsUrl = "https://linktr.ee/KailashAshram";
      const registerUrl = isDharamshalaAshram ? "" : clean(course.register_url);
      const phoneRaw = clean(course.phone);
      const phoneLink = normalizePhoneForLink(phoneRaw);
      const whatsappMessage = createWhatsAppMessage(course);

      const whatsappUrl = phoneLink
        ? `https://wa.me/${phoneLink}?text=${whatsappMessage}`
        : `https://wa.me/?text=${whatsappMessage}`;
      const shareUrl = `https://wa.me/?text=${encodeURIComponent(createShareMessage(course))}`;

      return `
        <div class="popup">
          ${courseCode ? `<div class="course-code">${courseCode}</div>` : ""}
          <a class="course-share" href="${shareUrl}" target="_blank" rel="noopener noreferrer" onclick="trackEvent('course_share_click', { course_id: '${escapeHtml(course.course_id || course.id || course.sao_id || '')}' })" aria-label="Share this course on WhatsApp" title="Share course on WhatsApp">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <circle cx="18" cy="5" r="3"></circle>
              <circle cx="6" cy="12" r="3"></circle>
              <circle cx="18" cy="19" r="3"></circle>
              <path d="M8.7 10.6 15.3 6.4M8.7 13.4l6.6 4.2"></path>
            </svg>
          </a>

          <h3>${title}</h3>

          <div class="summary">
            ${startDate || endDate ? `<div class="row"><span class="label">Date:</span> ${startDate}${endDate ? " to " + endDate : ""}</div>` : ""}
            ${weekday ? `<div class="row"><span class="label">Time:</span> ${weekday}</div>` : ""}
			${weekend && weekend !== weekday ? `<div class="row"><span class="label">Weekend:</span> ${weekend}</div>` : ""}
            ${course.is_ashram_programme ? `<div class="row"><span class="label">Programme:</span> Ashram programme</div>` : ""}
            ${address ? `<div class="row"><span class="label">Ashram / Address:</span> ${address}</div>` : ""}
            ${city ? `<div class="row"><span class="label">City:</span> ${city} ${pincode ? "- " + pincode : ""}</div>` : ""}
            ${teachers ? `<div class="row"><span class="label">Teacher:</span> ${teachers}</div>` : ""}
            ${phone ? `<div class="row"><span class="label">Phone:</span> ${phone}</div>` : ""}
            ${fee ? `<div class="row"><span class="label">Contribution:</span> ${currency} ${fee}</div>` : ""}
          </div>

          <div class="buttons">
              ${isDharamshalaAshram
                ? `<a class="btn register" href="${moreDetailsUrl}" target="_blank" rel="noopener noreferrer"><span class="btn-icon">ℹ️</span><span class="btn-text">More Details</span></a>`
                : registerUrl ? `<a class="btn register" href="${registerUrl}" target="_blank" rel="noopener noreferrer"><span class="btn-icon">📝</span><span class="btn-text">Register</span></a>` : `<a class="btn disabled"><span class="btn-icon">📝</span><span class="btn-text">Register</span></a>`}

			  ${phoneLink ? `<a class="btn call" href="tel:+${phoneLink}"><span class="btn-icon">📞</span><span class="btn-text">Call</span></a>` : `<a class="btn disabled"><span class="btn-icon">📞</span><span class="btn-text">Call</span></a>`}

			  <a class="btn whatsapp" href="${whatsappUrl}" target="_blank" rel="noopener noreferrer"><span class="btn-icon">💬</span><span class="btn-text">WhatsApp</span></a>
			</div>
        </div>
      `;
    }


    let citySuggestionIndex = [];
    let activeCitySuggestion = -1;

    function getCourseState(course) {
      const parts = clean(course.address).split(",").map(part => part.trim()).filter(Boolean);
      const indiaIndex = parts.findIndex(part => /^india$/i.test(part));
      return indiaIndex > 0 ? parts[indiaIndex - 1] : "";
    }

    function buildCitySuggestionIndex() {
      const cities = new Map();
      allCourses.forEach(course => {
        const city = clean(course.city);
        if (!city) return;
        const key = city.toLocaleLowerCase();
        if (!cities.has(key)) cities.set(key, { city, state: getCourseState(course), count: 0 });
        const item = cities.get(key);
        item.count++;
        if (!item.state) item.state = getCourseState(course);
      });
      citySuggestionIndex = [...cities.values()].sort((a,b) => a.city.localeCompare(b.city,undefined,{sensitivity:"base"}));
    }

    function closeCitySuggestions() {
      const menu = document.getElementById("citySuggestions");
      if (menu) menu.classList.remove("open");
      activeCitySuggestion = -1;
    }

    function chooseCitySuggestion(city) {
      const input = document.getElementById("searchInput");
      input.value = city;
      closeCitySuggestions();
      renderMarkers();
      input.blur();
      trackEvent("city_suggestion_select", { city });
    }

    function renderCitySuggestions(query) {
      const menu = document.getElementById("citySuggestions");
      if (!menu) return;
      const term = clean(query).toLocaleLowerCase();
      if (!term) { closeCitySuggestions(); return; }
      const matches = citySuggestionIndex.filter(item =>
        item.city.toLocaleLowerCase().includes(term) || item.state.toLocaleLowerCase().includes(term)
      ).slice(0,8);
      menu.innerHTML = "";
      activeCitySuggestion = -1;
      if (!matches.length) {
        const empty = document.createElement("div");
        empty.className = "city-suggestions-empty";
        empty.textContent = "No matching cities found";
        menu.appendChild(empty);
      } else matches.forEach(item => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "city-suggestion";
        button.setAttribute("role","option");
        const main = document.createElement("span");
        main.className = "city-suggestion-main";
        const name = document.createElement("span");
        name.className = "city-suggestion-name";
        name.textContent = item.city;
        main.appendChild(name);
        if (item.state) {
          const state = document.createElement("span");
          state.className = "city-suggestion-state";
          state.textContent = item.state;
          main.appendChild(state);
        }
        const count = document.createElement("span");
        count.className = "city-suggestion-count";
        count.textContent = String(item.count);
        button.append(main,count);
        button.addEventListener("click",() => chooseCitySuggestion(item.city));
        menu.appendChild(button);
      });
      menu.classList.add("open");
    }

    function handleCitySearchKeydown(event) {
      const menu = document.getElementById("citySuggestions");
      if (!menu || !menu.classList.contains("open")) return;
      const options = [...menu.querySelectorAll(".city-suggestion")];
      if (event.key === "Escape") { closeCitySuggestions(); return; }
      if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        if (!options.length) return;
        event.preventDefault();
        activeCitySuggestion = (activeCitySuggestion + (event.key === "ArrowDown" ? 1 : -1) + options.length) % options.length;
        options.forEach((option,index) => {
          option.classList.toggle("active",index===activeCitySuggestion);
          option.setAttribute("aria-selected",String(index===activeCitySuggestion));
        });
        options[activeCitySuggestion].scrollIntoView({block:"nearest"});
      } else if (event.key === "Enter" && activeCitySuggestion >= 0 && options[activeCitySuggestion]) {
        event.preventDefault();
        options[activeCitySuggestion].click();
      }
    }

    function prepareSearchIndexes() {
      const teacherNames = new Set();
      allCourses.forEach(course => {
        clean(course.teachers).split(/[,;|&]+/).map(name => clean(name)).filter(name => name.length >= 3).forEach(name => {
          teacherNames.add(name.toLowerCase());
        });
        const searchText = [
          course.course_id,
          course.id,
          course.sao_id,
          course.title,
          course.city,
          course.center_name,
          course.address,
          course.address_short,
          course.street_address_1,
          course.street_address_2,
          course.pincode,
          course.teachers,
          course.phone,
          course.language,
          course.register_url
        ].map(clean).join(" ").toLowerCase();
        courseSearchTextCache.set(course, searchText);
      });
      knownTeacherSearchNames = [...teacherNames].sort((a, b) => b.length - a.length);

      // Build searchable course names from the same title classifier that
      // controls map grouping. Search therefore stays aligned with the full
      // regular + Ashram programme catalogue.
      const courseTerms = new Map();
      allCourses.forEach(course => {
        const presentation = getCoursePresentation(course);
        if (!presentation || !presentation.label) return;
        const normalized = clean(presentation.label).toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
        if (normalized.length >= 2 && !courseTerms.has(normalized)) courseTerms.set(normalized, presentation);
      });
      knownCourseSearchTerms = [...courseTerms.entries()]
        .map(([term, presentation]) => ({ term, category: presentation.category, label: presentation.label }))
        .sort((a, b) => b.term.length - a.term.length);
    }

        // Safety filter for the currently published dataset. The build script also
    // excludes these venues; remove this guard after the next data rebuild.
    function isInsideIndia(course) {
      const lat = parseFloat(course.final_map_latitude);
      const lng = parseFloat(course.final_map_longitude);
      if (!Number.isFinite(lat) || !Number.isFinite(lng) || !indiaBoundaryFeature || !window.turf) return false;

      // Use the dissolved India national boundary, not a rectangular
      // latitude/longitude box, so coastlines and Ladakh are handled correctly.
      try {
        return turf.booleanPointInPolygon(turf.point([lng, lat]), indiaBoundaryFeature);
      } catch (error) {
        console.warn("Could not validate course coordinates against India boundary:", error);
        return false;
      }
    }

    function isAshramVenue(course) {
      const venues = [
        clean(course.address).split(",")[0].trim(),
        clean(course.address_short).split(",")[0].trim(),
        clean(course.center_name)
      ].filter(Boolean);

      return venues.some(venue => {
        if (/\\binternational cent(?:re|er)\\b/i.test(venue)) return true;
        if (!/\\bashram(?:am)?\\b/i.test(venue)) return false;
        if (/\\b(near|next\\s+to|beside|opposite|behind|in front of)\\b.*\\bashram/i.test(venue)) return false;
        if (/\\b(?:ashram|ashramam)\\s+(?:road|chowk|para)\\s*$/i.test(venue)) return false;
        return true;
      });
    }

    const COURSE_CATEGORY_COLORS = {
      "Happiness Program": "#2563EB",
      "Sahaj Samadhi": "#65A30D",
      "Intuition Process": "#7C3AED",
      "Kids Programs": "#9333EA",
      "Advance Meditation Program": "#EA580C",
      "DSN": "#DC2626",
      "VTP": "#0891B2",
      "Sanyam 1": "#DB2777",
      "Sanyam 2": "#A16207",
      "Sri Sri Yoga Courses": "#0F766E",
      "Blessings Program": "#7C3AED",
      "Wellness Program": "#475569",
      "Eternity": "#C2410C",
      "Shakti Kriya": "#0E7490",
      "SSSK": "#4D7C0F"
    };

    function getCourseMarkerColor(course) {
      const presentation = getCoursePresentation(course);
      const categoryColor = presentation && COURSE_CATEGORY_COLORS[presentation.category];
      if (categoryColor) return categoryColor;

      const key = clean(course.ctype) || getCourseType(course);
      let hash = 0;
      for (let i = 0; i < key.length; i++) {
        hash = (hash * 31 + key.charCodeAt(i)) >>> 0;
      }
      const hue = Math.round((hash * 137.508) % 360);
      return `hsl(${hue}, 72%, 38%)`;
    }

    function buildMarkerCache() {
      courseMarkerEntries = [];

      allCourses.forEach(course => {
        const lat = parseFloat(course.final_map_latitude);
        const lng = parseFloat(course.final_map_longitude);

        if (!Number.isFinite(lat) || !Number.isFinite(lng)) return;

        const markerColor = getCourseMarkerColor(course);
        const markerIcon = L.divIcon({
          className: "",
          html: `<span class="course-marker-dot" style="background:${markerColor}" aria-hidden="true"></span>`,
          iconSize: [16, 16],
          iconAnchor: [8, 8]
        });
        const marker = L.marker([lat, lng], { icon: markerIcon });
        // Build popup HTML only when a visitor opens this marker. Most of the
        // thousands of map markers are never opened, so eager popup creation
        // needlessly increases initial CPU time and memory use.
        marker.bindPopup(() => createPopup(course), {
          // Keep the complete course card inside the visible map area. On
          // phones, reserve space at the bottom for the floating Search,
          // Course and Dates controls so the popup is not hidden behind them.
          autoPan: true,
          keepInView: true,
          autoPanPaddingTopLeft: [18, 24],
          autoPanPaddingBottomRight: [
            18,
            window.matchMedia("(max-width: 700px)").matches ? 250 : 24
          ],
          maxHeight: 360
        });

        marker.on("popupopen", () => {
          trackEvent("course_view", {
            course_id: clean(course.course_id || course.id || course.sao_id),
            course_title: clean(course.title),
            city: clean(course.city),
            pincode: clean(course.pincode)
          });
        });

        const presentation = getCoursePresentation(course);
        const dateText = shortDateLabel(course.start_date, course.end_date);
        if (presentation || dateText) {
          const tooltipHtml = '<span class="course-label-card" style="--course-color:' + markerColor + '">' +
            (presentation ? '<span class="pin-course-label">' + escapeHtml(presentation.label) + '</span>' : "") +
            (dateText ? '<span class="pin-date-label">' + escapeHtml(dateText) + '</span>' : "") +
            '</span>';
          marker.bindTooltip(tooltipHtml, {
            // Keep course name/date labels visible at all times.
            permanent: true,
            direction: "top",
            offset: [0, -10],
            className: "date-label-tooltip",
            opacity: 1,
            interactive: true
          });
          marker.on("tooltipopen", event => {
            const element = event.tooltip.getElement();
            if (!element || element.dataset.courseClickBound === "true") return;
            element.dataset.courseClickBound = "true";
            element.style.cursor = "pointer";
            element.setAttribute("role", "button");
            element.setAttribute("tabindex", "0");
            element.addEventListener("click", clickEvent => {
              clickEvent.preventDefault();
              clickEvent.stopPropagation();
              marker.openPopup();
            });
            element.addEventListener("keydown", keyEvent => {
              if (keyEvent.key === "Enter" || keyEvent.key === " ") {
                keyEvent.preventDefault();
                marker.openPopup();
              }
            });
          });
        }

        courseMarkerEntries.push({ course, marker, lat, lng });
      });
    }

    // Reposition permanent course labels to avoid collisions in dense areas.
    let courseLabelConnectors = null;
    let labelLayoutQueued = false;

    function scheduleCourseLabelLayout() {
      if (labelLayoutQueued) return;
      labelLayoutQueued = true;
      requestAnimationFrame(() => {
        labelLayoutQueued = false;
        layoutCourseLabels();
      });
    }

    function layoutCourseLabels() {
      if (!map || !courseMarkerEntries.length) return;

      // Show labels for every marker that is individually visible at the
      // current zoom. Clustered markers keep their cluster count instead of
      // competing labels; when a marker separates from its cluster, its own
      // course/date label appears automatically. This works for any result
      // count and every course family, not just small searches.
      const showIndividualLabels = map.getZoom() >= 5;
      map.getContainer().classList.toggle("course-labels-hidden", !showIndividualLabels);

      // At country/region zoom, clusters represent groups of courses. Do not
      // draw individual-label connectors across the map at those zoom levels.
      if (map.getZoom() < 9 || !showIndividualLabels) {
        if (courseLabelConnectors) {
          map.removeLayer(courseLabelConnectors);
          courseLabelConnectors = null;
        }
        return;
      }

      if (courseLabelConnectors) map.removeLayer(courseLabelConnectors);
      courseLabelConnectors = L.layerGroup().addTo(map);

      const mapSize = map.getSize();
      const items = courseMarkerEntries
        .filter(entry =>
          markerCluster.hasLayer(entry.marker) &&
          markerCluster.getVisibleParent(entry.marker) === entry.marker &&
          entry.marker.getTooltip()
        )
        .map(entry => {
          const tooltip = entry.marker.getTooltip();
          const element = tooltip.getElement();
          if (!element) return null;
          const rect = element.getBoundingClientRect();
          const point = map.latLngToContainerPoint(entry.marker.getLatLng());
          return {
            entry, tooltip, width: rect.width, height: rect.height,
            pin: { x: point.x, y: point.y },
            x: point.x - rect.width / 2,
            y: point.y - rect.height - 9
          };
        })
        .filter(Boolean);

      if (!items.length) return;

      // For the Kailash / Dharamshala Ashram search, organise individual
      // clickable labels into three readable columns. Pins stay at their
      // geographic positions; only their labels are repositioned.
      const activeSearch = clean(document.getElementById("searchInput")?.value).toLowerCase();
      const ashramVenueItems = items.filter(item => {
        const course = item.entry.course;
        const venue = [course.ashram_name, course.address, course.venue, course.location, course.center_name, course.city]
          .map(clean).join(" ");
        return !!course.is_ashram_programme ||
          /vvki art of living yoga and meditation centre|village gujrehra|kailash ashram/i.test(venue);
      });

      // Group the Ashram's own courses even when the location search also
      // returns nearby non-Ashram courses. Those other labels retain the
      // normal collision-avoidance layout.
      if ((/dharamshala/.test(activeSearch) && ashramVenueItems.length >= 5) ||
          (/kailash\s+ashram/.test(activeSearch) && ashramVenueItems.length > 0)) {
        const groupedItems = ashramVenueItems;
        const buckets = [
          { title: "HAPPINESS PROGRAMMES", test: item => getCoursePresentation(item.entry.course)?.category === "Happiness Program" },
          { title: "ADVANCE MEDITATION PROGRAMMES", test: item => getCoursePresentation(item.entry.course)?.category === "Advance Meditation Program" },
          { title: "OTHER PROGRAMMES", test: item => !["Happiness Program", "Advance Meditation Program"].includes(getCoursePresentation(item.entry.course)?.category) }
        ];
        const groups = buckets.map(bucket => ({
          title: bucket.title,
          items: groupedItems.filter(bucket.test).sort((a, b) =>
            clean(a.entry.course.start_date).localeCompare(clean(b.entry.course.start_date))
          )
        })).filter(group => group.items.length);

        const sidePad = 14;
        const gap = 12;
        const colWidth = (mapSize.x - sidePad * 2 - gap * (groups.length - 1)) / groups.length;
        const headerY = 18;
        const firstRowY = 62;
        const rowGap = 5;
        const rowStep = Math.max(39, Math.min(48, (mapSize.y - firstRowY - 26) / Math.max(...groups.map(g => g.items.length))));
        groups.forEach((group, columnIndex) => {
          const left = sidePad + columnIndex * (colWidth + gap);
          const centerX = left + colWidth / 2;
          const headerIcon = L.divIcon({
            className: "ashram-column-heading-icon",
            html: '<div class="ashram-column-heading">' + escapeHtml(group.title) + '</div>',
            iconSize: [colWidth, 30],
            iconAnchor: [colWidth / 2, 0]
          });
          L.marker(map.containerPointToLatLng([centerX, headerY]), {
            icon: headerIcon, interactive: false, keyboard: false, zIndexOffset: 1200
          }).addTo(courseLabelConnectors);

          group.items.forEach((item, rowIndex) => {
            const x = centerX;
            const y = firstRowY + rowIndex * (rowStep + rowGap);
            item.tooltip.setLatLng(map.containerPointToLatLng([x, y + item.height]));
            item.x = x - item.width / 2;
            item.y = y;
            const element = item.tooltip.getElement();
            if (element) {
              element.style.maxWidth = Math.max(105, colWidth - 8) + "px";
              element.style.whiteSpace = "normal";
              element.style.textAlign = "center";
              element.style.pointerEvents = "auto";
              element.style.cursor = "pointer";
              element.title = clean(item.entry.course.title);
            }
            L.polyline([
              item.entry.marker.getLatLng(),
              map.containerPointToLatLng([x, y + item.height + 5])
            ], {
              color: "#64748b", weight: 1, opacity: 0.34, interactive: false
            }).addTo(courseLabelConnectors);
          });
        });
        return;
      }

      // Place each label near its own pin. Candidate positions are tested in
      // increasing distance from the natural position; the least-displaced
      // position that avoids other labels wins. Pins themselves never move.
      const placed = [];
      const cellSize = 128;
      const placedCells = new Map();
      const pinCells = new Map();
      const cellKey = (x, y) => Math.floor(x / cellSize) + ":" + Math.floor(y / cellSize);
      const addToCells = (cells, item, x, y) => {
        const key = cellKey(x, y);
        if (!cells.has(key)) cells.set(key, []);
        cells.get(key).push(item);
      };
      const nearbyCells = (cells, left, top, right, bottom) => {
        const found = new Set();
        for (let cx = Math.floor(left / cellSize); cx <= Math.floor(right / cellSize); cx++) {
          for (let cy = Math.floor(top / cellSize); cy <= Math.floor(bottom / cellSize); cy++) {
            (cells.get(cx + ":" + cy) || []).forEach(item => found.add(item));
          }
        }
        return found;
      };
      items.forEach(item => addToCells(pinCells, item, item.pin.x, item.pin.y));
      // Arrange dense-city labels in a wider, even orbit around their real pins.
      // Place the most crowded neighbourhoods first so their labels get first choice.
      const nearbyPinCount = item => nearbyCells(
        pinCells, item.pin.x - 190, item.pin.y - 190,
        item.pin.x + 190, item.pin.y + 190
      ).size;
      items.forEach(item => { item.localDensity = nearbyPinCount(item); });
      items.sort((a, b) =>
        b.localDensity - a.localDensity ||
        a.pin.y - b.pin.y ||
        a.pin.x - b.pin.x
      );

      // Sixteen directions and wider rings give labels room to form tidy rows
      // around dense clusters instead of exhausting the old 90px search radius.
      const rings = [0, 24, 48, 72, 96, 120, 144, 168, 192, 216, 240];
      const directions = [
        [0, -1], [0.383, -0.924], [0.707, -0.707], [0.924, -0.383],
        [1, 0], [0.924, 0.383], [0.707, 0.707], [0.383, 0.924],
        [0, 1], [-0.383, 0.924], [-0.707, 0.707], [-0.924, 0.383],
        [-1, 0], [-0.924, -0.383], [-0.707, -0.707], [-0.383, -0.924]
      ];

      items.forEach(item => {
        const baseX = item.pin.x - item.width / 2;
        const baseY = item.pin.y - item.height - 9;
        let best = null;

        rings.forEach(radius => {
          directions.forEach(([dx, dy]) => {
            if (radius === 0 && (dx !== 0 || dy !== -1)) return;
            const x = baseX + dx * radius;
            const y = baseY + dy * radius;
            const leftOverflow = Math.max(0, 8 - x);
            const rightOverflow = Math.max(0, x + item.width - (mapSize.x - 8));
            const topOverflow = Math.max(0, 8 - y);
            const bottomOverflow = Math.max(0, y + item.height - (mapSize.y - 8));
            const overflow = leftOverflow + rightOverflow + topOverflow + bottomOverflow;

            let overlapArea = 0;
            const nearbyLabels = nearbyCells(placedCells, x - 3, y - 3, x + item.width + 3, y + item.height + 3);
            nearbyLabels.forEach(other => {
              const overlapWidth = Math.max(0, Math.min(x + item.width + 5, other.x + other.width + 5) - Math.max(x - 5, other.x));
              const overlapHeight = Math.max(0, Math.min(y + item.height + 5, other.y + other.height + 5) - Math.max(y - 5, other.y));
              overlapArea += overlapWidth * overlapHeight;
            });

            let coversPin = 0;
            nearbyCells(pinCells, x - 3, y - 3, x + item.width + 3, y + item.height + 3).forEach(other => {
              if (other !== item && other.pin.x >= x - 3 && other.pin.x <= x + item.width + 3 &&
                  other.pin.y >= y - 3 && other.pin.y <= y + item.height + 3) coversPin++;
            });

            const displacement = Math.hypot(x - baseX, y - baseY);
            const score = displacement + overlapArea * 250 + coversPin * 8000 + overflow * 20000;
            if (!best || score < best.score) best = { x, y, score, overlapArea, overflow };
          });
          if (best && best.overlapArea === 0 && best.overflow === 0 && best.score <= radius + 1) return;
        });

        item.x = best ? best.x : baseX;
        item.y = best ? best.y : baseY;
        placed.push(item);
        addToCells(placedCells, item, item.x + item.width / 2, item.y + item.height / 2);
      });

      // Connect shifted labels to their own true pin coordinates.
      items.forEach(item => {
        const anchorPoint = [item.x + item.width / 2, item.y + item.height + 9];
        item.tooltip.setLatLng(map.containerPointToLatLng(anchorPoint));

        const edgeX = Math.max(item.x, Math.min(item.pin.x, item.x + item.width));
        const edgeY = Math.max(item.y, Math.min(item.pin.y, item.y + item.height));
        if (Math.hypot(edgeX - item.pin.x, edgeY - item.pin.y) > 13) {
          L.polyline([
            item.entry.marker.getLatLng(),
            map.containerPointToLatLng([edgeX, edgeY])
          ], {
            color: "#64748b",
            weight: 1,
            opacity: 0.48,
            interactive: false
          }).addTo(courseLabelConnectors);
        }
      });
    }

    function parseCourseDate(value) {
      const text = clean(value);
      if (!text) return null;
      const iso = text.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/);
      if (iso) return new Date(Number(iso[1]), Number(iso[2]) - 1, Number(iso[3]));
      const named = text.match(/^(\d{1,2})\s+([a-z]{3,9})\s+(\d{4})$/i);
      if (named) { const months=["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]; const m=months.indexOf(named[2].slice(0,3).toLowerCase()); if(m>=0)return new Date(Number(named[3]),m,Number(named[1])); }
      const dmy = text.match(/^(\d{1,2})[\/-](\d{1,2})[\/-](\d{4})$/);
      if (dmy) return new Date(Number(dmy[3]), Number(dmy[2]) - 1, Number(dmy[1]));
      return null;
    }
    function getPresetDateRange(preset) {
      const from = new Date(); from.setHours(0,0,0,0);
      const endWeek = new Date(from); endWeek.setDate(from.getDate() + (7 - (from.getDay() || 7)));
      if (preset === "today") return { from, to: from };
      if (preset === "week") return { from, to: endWeek };
      if (preset === "next-week") { const start=new Date(endWeek); start.setDate(start.getDate()+1); const to=new Date(start); to.setDate(to.getDate()+6); return {from:start,to}; }
      if (preset === "month") return { from, to:new Date(from.getFullYear(),from.getMonth()+1,0) };
      if (preset === "next-3-months") return { from, to:new Date(from.getFullYear(),from.getMonth()+3,from.getDate()) };
      return null;
    }
    function dateFilterMatches(course) {
      if (!activeDateFilter) return true;
      const start=parseCourseDate(course.start_date), end=parseCourseDate(course.end_date)||start;
      return !!start && !!end && start <= activeDateFilter.to && end >= activeDateFilter.from;
    }
    function updateDateFilterLabel() {
      const trigger=document.getElementById("dateFilterTrigger"); if(!trigger)return;
      trigger.textContent=activeDateFilter ? activeDateFilter.label : "Choose Date";
      document.querySelectorAll("[data-date-preset]").forEach(button=>button.classList.toggle("active",!!activeDateFilter && button.dataset.datePreset===activeDateFilter.preset));
    }
    function applyDatePreset(preset) {
      const range=getPresetDateRange(preset);
      activeDateFilter=range ? {...range,preset,label:({today:"Today",week:"This week","next-week":"Next week",month:"This month","next-3-months":"Next 3 months"})[preset]} : null;
      updateDateFilterLabel(); renderMarkers();
    }

    function parseSearchDate(value) {
      const text = clean(value);
      // Regular course records use "25 Dec 2026"; Ashram programme
      // records use ISO dates such as "2026-12-26". Support both formats.
      const iso = text.match(/^(\d{4})-(\d{2})-(\d{2})$/);
      if (iso) {
        const year = Number(iso[1]), month = Number(iso[2]), day = Number(iso[3]);
        const parsed = new Date(year, month - 1, day);
        return parsed.getFullYear() === year && parsed.getMonth() === month - 1 && parsed.getDate() === day
          ? parsed : null;
      }
      const match = text.match(/^(\d{1,2})\s+([a-z]{3,9})\s+(\d{4})$/i);
      if (!match) return null;
      const months = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"];
      const month = months.findIndex(item => item === match[2].slice(0,3).toLowerCase());
      if (month < 0) return null;
      const year = Number(match[3]), day = Number(match[1]);
      const parsed = new Date(year, month, day);
      return parsed.getFullYear() === year && parsed.getMonth() === month && parsed.getDate() === day
        ? parsed : null;
    }

    function parseSmartCourseSearch(rawQuery) {
      // Keep "bhaiya" until teacher aliases are checked (e.g. "Kashi Bhaiya").
      const raw = clean(rawQuery).toLowerCase().replace(/[,-]/g, " ").replace(/\b(?:ji|didi)\b/g, " ").split(/\s+/).filter(Boolean).join(" ");
      if (!raw) return null;

      let remaining = " " + raw + " ";
      let durationDays = null;
      let sanyamLevel = null;
      const pincodeMatch = remaining.match(/\b([1-9]\d{5})\b/);
      const pincode = pincodeMatch ? pincodeMatch[1] : "";
      if (pincodeMatch) remaining = remaining.replace(pincodeMatch[0], " ");
      const sanyamMatch = remaining.match(/\bsanyam(?:\s+level)?(?:\s+(1|2|one|two))?\b/i);
      if (sanyamMatch) {
        const levelToken = (sanyamMatch[1] || "").toLowerCase();
        sanyamLevel = levelToken === "one" ? "1" : levelToken === "two" ? "2" : levelToken;
        remaining = remaining.replace(sanyamMatch[0], " ");
      }
      const durationMatch = remaining.match(/\b([1-9])\s*[- ]?\s*days?\b/);
      if (durationMatch) {
        durationDays = Number(durationMatch[1]);
        remaining = remaining.replace(durationMatch[0], " ");
      }

      const aliases = [
        { category: "Advance Meditation Program", terms: ["advanced meditation program", "advance meditation program", "advanced meditation", "advance meditation", "advanced course", "advance course", "amp"] },
        { category: "Happiness Program", terms: ["happiness program", "rural happiness program", "rural happiness", "happiness", "rural hp", "hp"] },
        { category: "Sahaj Samadhi", terms: ["sahaj samadhi", "dhyana yoga", "sahaj"] },
        { category: "DSN", terms: ["dsn"] },
        { category: "VTP", terms: ["vtp"] },
        { category: "Intuition Process", terms: ["intuition process junior", "intuition process kids", "intuition process teens", "intuition process", "intution process", "intuition program", "intuition", "utkarsh yoga", "utkarsh", "ip junior", "ip kids", "ip teens", "ip2", "ip 2", "ip"] },
        { category: "Kids Programs", terms: ["kids programs"] },
        { category: "Intuition Process", terms: ["medha yoga", "medha"] },
        { category: "Sri Sri Yoga Courses", terms: ["sri sri yoga", "yoga ttc", "ssy"] },
        { category: "SSSK", terms: ["sri sri sanskar", "sssk"] },
        { category: "Blessings Program", terms: ["blessings program", "blessing program", "blessings course", "blessing course", "blessings", "blessing"] },
        { category: "Wellness Program", terms: ["wellness program", "quit tobacco"] },
        { category: "Eternity", terms: ["eternity process", "eternity"] },
        { category: "Shakti Kriya", terms: ["shakti kriya"] }
      ];

      let category = null;
      let subtype = null;
      let courseLabel = null;

      // Recognise established multi-word aliases first (e.g. "Sahaj Samadhi").
      // Then use labels derived from every classified catalogue record for
      // course names not explicitly listed here (e.g. KYC, KYT, Hatha Yoga).
      const courseTermSource = remaining;
      let matchedAliasLength = 0;
      for (const alias of aliases) {
        const term = [...alias.terms].sort((x, y) => y.length - x.length).find(item =>
          (" " + remaining + " ").includes(" " + item + " ")
        );
        if (term) {
          category = alias.category;
          matchedAliasLength = term.length;
          if (category === "Intuition Process") {
            subtype = /(?:ip\s*junior|intuition process junior)$/.test(term) ? "IP Junior"
              : /(?:ip\s*kids|intuition process kids)$/.test(term) ? "IP Kids"
              : /(?:ip\s*teens|intuition process teens)$/.test(term) ? "IP Teens"
              : /^(ip2|ip\s*2)$/.test(term) ? "IP2"
              : /^(utkarsh yoga|utkarsh)$/.test(term) ? "Utkarsh" : null;
          }
          remaining = remaining.replace(" " + term + " ", " ");
          break;
        }
      }

      {
        const normalizedSource = courseTermSource.toLowerCase().replace(/[^a-z0-9]+/g, " ").replace(/\s+/g, " ").trim();
        const matchedCourseTerm = knownCourseSearchTerms.find(item =>
          (" " + normalizedSource + " ").includes(" " + item.term + " ")
        );
        // A specific catalogue label may refine a broad alias only when it
        // contains more information than the alias itself. Otherwise a generic
        // query such as "AMP" would be narrowed to the plain "AMP" label and
        // wrongly exclude variants such as "AMP BusyBee".
        if (matchedCourseTerm && matchedCourseTerm.term.length > matchedAliasLength) {
          category = matchedCourseTerm.category;
          courseLabel = matchedCourseTerm.label;
          const safeTerm = matchedCourseTerm.term.split(" ").join("\\s+");
          remaining = courseTermSource.replace(new RegExp("\\b" + safeTerm + "\\b", "i"), " ");
        }
      }

      let vacationOnly = false;
      if (category === "Intuition Process" && /\bvacation\b/.test(remaining)) {
        vacationOnly = true;
        remaining = remaining.replace(/\bvacation\b/g, " ");
      }

      let teacher = "";
      let teacherAll = [];
      // AOL community names map to canonical teacher names in the course data.
      // Check the longest alias first: Bawa Dinesh refers to both teachers.
      const teacherAliases = [
        { query: "bawa dinesh", teachers: ["khurshed batliwala", "dinesh ghodke"] },
        { query: "dinesh kashikar", teachers: ["swami kaushik"] },
        { query: "yogi umesh", teachers: ["umesh pradhan"] },
        { query: "umesh pradhan", teachers: ["umesh pradhan"] },
        { query: "kashi bhaiya", teachers: ["swami kaushik"] },
        { query: "kashi", teachers: ["swami kaushik"] },
        { query: "bawa", teachers: ["khurshed batliwala"] }
      ];
      remaining = remaining.replace(/\b(?:with|by|teacher|instructor)\b/gi, " ");
      let normalizedRemaining = " " + remaining.replace(/\s+/g, " ").trim() + " ";
      const matchedAlias = teacherAliases.find(alias => normalizedRemaining.includes(" " + alias.query + " "));
      if (matchedAlias) {
        teacherAll = matchedAlias.teachers;
        teacher = teacherAll[0];
        const aliasIndex = remaining.toLowerCase().indexOf(matchedAlias.query);
        if (aliasIndex >= 0) remaining = remaining.slice(0, aliasIndex) + " " + remaining.slice(aliasIndex + matchedAlias.query.length);
      } else {
        const directTeacher = knownTeacherSearchNames.find(name => normalizedRemaining.includes(" " + name + " "));
        if (directTeacher) {
          teacher = directTeacher;
          teacherAll = [directTeacher];
          const teacherIndex = remaining.toLowerCase().indexOf(directTeacher);
          if (teacherIndex >= 0) remaining = remaining.slice(0, teacherIndex) + " " + remaining.slice(teacherIndex + directTeacher.length);
        } else {
          const remainingWords = remaining.toLowerCase().match(/[a-z]+/g) || [];
          const teacherWords = new Set(knownTeacherSearchNames.flatMap(name => name.split(/\s+/)));
          const partialTeacher = remainingWords.find(word => word.length >= 3 && teacherWords.has(word));
          if (partialTeacher) {
            teacher = partialTeacher;
            teacherAll = [partialTeacher];
            remaining = remaining.replace(new RegExp("\\b" + partialTeacher + "\\b", "i"), " ");
          }
        }
      }
      // Strip honorifics after checking aliases that contain them.
      remaining = remaining.replace(/\b(?:ji|didi|bhaiya)\b/gi, " ");

      const languageAliases = {
        english: "en", hindi: "hi", marathi: "mr", gujarati: "gu",
        bengali: "bn", kannada: "kn", tamil: "ta", telugu: "te",
        malayalam: "ml", odia: "or", punjabi: "pa", assamese: "as",
        nepali: "ne", konkani: "kok", manipuri: "mni", sanskrit: "sa"
      };
      let language = "";
      for (const [name, code] of Object.entries(languageAliases)) {
        const pattern = new RegExp("\\b(?:in\\s+)?" + name + "\\b", "i");
        if (pattern.test(remaining)) {
          language = code;
          remaining = remaining.replace(pattern, " ");
          break;
        }
      }

      let dateRange = null;
      let dateStartOnly = false;
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      const addDays = (date, days) => { const next = new Date(date); next.setDate(next.getDate() + days); return next; };

      // Holi 2027 falls on 22 March. "After Holi week" means courses
      // starting after the following seven-day celebration window (from 28 March).
      const holiWeekMatch = remaining.match(/\\b(?:after|post)\\s+holi(?:\\s+week)?\\b/);
      if (holiWeekMatch) {
        const holiWeekEnd = new Date(2027, 2, 27);
        const firstDayAfterHoliWeek = addDays(holiWeekEnd, 1);
        dateRange = { from: firstDayAfterHoliWeek, to: new Date(2099, 11, 31) };
        dateStartOnly = true;
        remaining = remaining.replace(holiWeekMatch[0], " ");
      }

      // Parse week ranges before individual weekdays. "Next week" is the
      // next Monday through Sunday in the visitor's local calendar.
      const nextWeekMatch = remaining.match(/\bnext\s+week\b/i);
      const thisWeekMatch = remaining.match(/\bthis\s+week\b/i);
      if (!dateRange && nextWeekMatch) {
        const daysUntilMonday = (8 - today.getDay()) % 7 || 7;
        const monday = addDays(today, daysUntilMonday);
        dateRange = { from: monday, to: addDays(monday, 6) };
        remaining = remaining.replace(nextWeekMatch[0], " ");
      } else if (!dateRange && thisWeekMatch) {
        const daysSinceMonday = (today.getDay() + 6) % 7;
        const monday = addDays(today, -daysSinceMonday);
        dateRange = { from: today, to: addDays(monday, 6) };
        remaining = remaining.replace(thisWeekMatch[0], " ");
      }

      const weekdayNames = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"];
      const weekdayMatch = remaining.match(/\b(?:(starting|starts?|from)\s+)?(?:(next|coming|this)\s+)?(sunday|monday|tuesday|wednesday|thursday|friday|saturday)\b/);
      if (weekdayMatch) {
        const prefix = weekdayMatch[1] || "";
        const qualifier = weekdayMatch[2] || "";
        const targetDay = weekdayNames.indexOf(weekdayMatch[3]);
        let offset = (targetDay - today.getDay() + 7) % 7;
        if (qualifier === "next") offset = offset === 0 ? 7 : offset + (offset < 7 ? 0 : 0);
        else if (qualifier === "coming" || (!qualifier && offset === 0)) offset = offset || 7;
        const targetDate = addDays(today, offset);
        dateStartOnly = !!prefix;
        dateRange = { from: targetDate, to: dateStartOnly ? new Date(2099, 11, 31) : targetDate };
        remaining = remaining.replace(weekdayMatch[0], " ");
      }
      if (!dateRange && /\btomorrow\b/.test(remaining)) {
        const d = addDays(today, 1); dateRange = { from: d, to: d };
        remaining = remaining.replace(/\btomorrow\b/, " ");
      } else if (!dateRange && /\btoday\b/.test(remaining)) {
        dateRange = { from: today, to: today };
        remaining = remaining.replace(/\btoday\b/, " ");
      } else if (!dateRange && /\bthis weekend\b/.test(remaining)) {
        const daysToSaturday = (6 - today.getDay() + 7) % 7;
        const saturday = addDays(today, daysToSaturday);
        dateRange = { from: saturday, to: addDays(saturday, 1) };
        remaining = remaining.replace(/\bthis weekend\b/, " ");
      } else if (!dateRange && /\bnext month\b/.test(remaining)) {
        const first = new Date(today.getFullYear(), today.getMonth() + 1, 1);
        dateRange = { from: first, to: new Date(first.getFullYear(), first.getMonth() + 1, 0) };
        remaining = remaining.replace(/\bnext month\b/, " ");
      }

      if (!dateRange) {
        const monthNames = ["january","february","march","april","may","june","july","august","september","october","november","december"];
        const monthIndex = monthNames.findIndex(name => new RegExp("\\b" + name + "\\b", "i").test(remaining));
        if (monthIndex >= 0) {
          let year = today.getFullYear();
          if (monthIndex < today.getMonth()) year++;
          dateRange = { from: new Date(year, monthIndex, 1), to: new Date(year, monthIndex + 1, 0) };
          remaining = remaining.replace(new RegExp("\\b" + monthNames[monthIndex] + "\\b", "i"), " ");
        } else {
          const dateMatch = remaining.match(/\b(?:from|starting|starts?)?\s*(\d{1,2})\s+(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)(?:\s+(\d{4}))?\b/i);
          if (dateMatch) {
            const monthShort = dateMatch[2].slice(0,3).toLowerCase();
            const monthIndex2 = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"].indexOf(monthShort);
            let year = dateMatch[3] ? Number(dateMatch[3]) : today.getFullYear();
            let d = new Date(year, monthIndex2, Number(dateMatch[1]));
            if (!dateMatch[3] && d < today) d = new Date(year + 1, monthIndex2, Number(dateMatch[1]));
            dateStartOnly = /^(?:from|starting|starts?)\s+/i.test(dateMatch[0].trim());
            dateRange = { from: d, to: dateStartOnly ? new Date(2099, 11, 31) : d };
            remaining = remaining.replace(dateMatch[0], " ");
          }
        }
      }

      // An explicit Ashram query means the Ashram itself, not every course
      // in the surrounding city. Keep this intent for the marker filter below.
      const isAshramSearch = /\b(?:ashram|ashramam)\b/i.test(raw);
      const isNearMe = /\bnear\s+me\b/i.test(raw);
      const locationText = remaining
        .replace(/\b(?:in|at|near|me|around|within|course|courses|program|programs|ashram|ashramam|city|district|area|on|starting|starts|from)\b/gi, " ")
        .replace(/\s+/g, " ").trim();

      // Support alternative locations: "DSN in Pune or Nagpur".
      // Each city is checked independently and matching is OR-based.
      const locationAliases = {
        gujrat: "gujarat", gujarath: "gujarat",
        banglore: "bangalore", bengaluru: "bengaluru",
        waked: "wakad",
        "dharamshala ashram": "dharamshala",
        "kailash ashram": "dharamshala",
        kailash: "dharamshala"
      };
      const locations = locationText
        .split(/\s+\bor\b\s+/i)
        .map(value => value.trim())
        .filter(Boolean)
        .map(value => {
          const aliased = locationAliases[value] || value;
          // Resolve small city-name typos against the supported city index.
          // This is deliberately limited to known place names so ordinary
          // course/teacher words are not silently reinterpreted as locations.
          const knownPlace = Object.keys(SEARCH_CITY_CENTRES).find(place =>
            place === aliased || fuzzyWordMatch(aliased, place)
          );
          return knownPlace || aliased;
        });
      const location = locations.length ? locations.join(" or ") : "";

      if (!category && !teacher && !language && !dateRange && !durationDays && !sanyamMatch && !locations.length && !pincode && !isNearMe) return null;
      return { category, subtype, courseLabel, vacationOnly, isAshramSearch, isNearMe, location, locations, pincode, durationDays, sanyamLevel, sanyamOnly: !!sanyamMatch, teacher, teacherAll, language, dateRange, dateStartOnly };
    }

    function fuzzyWordMatch(queryWord, candidateWord) {
      if (queryWord === candidateWord) return true;
      if (queryWord.length < 5 || candidateWord.length < 5 || Math.abs(queryWord.length - candidateWord.length) > 1) return false;
      let previous = Array.from({ length: candidateWord.length + 1 }, (_, i) => i);
      for (let i = 1; i <= queryWord.length; i++) {
        const current = [i];
        for (let j = 1; j <= candidateWord.length; j++) {
          current[j] = Math.min(current[j - 1] + 1, previous[j] + 1, previous[j - 1] + (queryWord[i - 1] === candidateWord[j - 1] ? 0 : 1));
        }
        previous = current;
      }
      return previous[candidateWord.length] <= 1;
    }

    function matchesFuzzySearch(course, searchTerm) {
      const queryWords = clean(searchTerm).toLowerCase().split(/\s+/).filter(word => word && !["in","at","near","with","by","the","a","an","course","courses","program","programs","for","on","from","starting"].includes(word));
      const searchableWords = (courseSearchTextCache.get(course) || "").split(/[^a-z0-9]+/).filter(Boolean);
      return queryWords.length > 0 && queryWords.every(word => searchableWords.some(candidate => fuzzyWordMatch(word, candidate)));
    }

    function courseMatchesSearchLocation(course, location) {
      // Treat the Ashram's public names as aliases for its city, even if a
      // caller passes the full display name rather than the parsed city alias.
      const rawLocationKey = clean(location).toLowerCase().replace(/\\s+ashram$/i, "");
      const locationKey = rawLocationKey === "kailash" ? "dharamshala"
        : rawLocationKey === "waked" ? "wakad" : rawLocationKey;
      const cityText = clean(course.city).toLowerCase();
      const addressText = [course.address, course.venue, course.location, course.center_name, course.ashram_name, course.ashram]
        .map(value => clean(value).toLowerCase()).join(" ")
        // Do not treat a district reference (for example "Indapur, Dist Pune")
        // as if the course were located in Pune city.
        .replace(/\\bdist(?:rict)?\\s+pune\\b/g, " ");

      // VVKI Art of Living Yoga and Meditation Centre is the Dharamshala
      // Ashram venue, although its source city field says Gujrehra/Gopalpur/
      // Palampur. Treat every course at this exact venue as Dharamshala.
      if (locationKey === "dharamshala" &&
          /vvki art of living yoga and meditation centre|village gujrehra/i.test(addressText + " " + cityText)) {
        return true;
      }

      // For Pune, coordinates take priority over broad source labels such as
      // "Pune district" or a city field that incorrectly names Lonavala as Pune.
      // This also includes suburb-labelled courses such as Kothrud and Baner.
      if (locationKey === "pune" || locationKey === "wakad") {
        const lat = Number(course.final_map_latitude);
        const lng = Number(course.final_map_longitude);
        if (Number.isFinite(lat) && Number.isFinite(lng)) {
          const centre = locationKey === "wakad" ? [18.5975, 73.7898] : [18.5204, 73.8567];
          const distanceKm = distanceBetweenCoordinatesKm(lat, lng, centre[0], centre[1]);
          // Wakad searches include nearby Pune/PCMC course venues, but stay
          // local to the Wakad area rather than expanding across Pune district.
          return distanceKm <= (locationKey === "wakad" ? 15 : 25);
        }
      }
      // Match complete place-name tokens, not arbitrary substrings.
      // For example, "Goa" must not match "Vadagaon" or another village name.
      const normalizeLocationText = value => " " + clean(value).toLowerCase()
        .replace(/[^a-z0-9]+/g, " ").replace(/\s+/g, " ").trim() + " ";
      const wantedLocation = normalizeLocationText(locationKey);
      return normalizeLocationText(cityText).includes(wantedLocation) ||
        normalizeLocationText(addressText).includes(wantedLocation);
    }

    // Approximate centres for common Indian cities. Used only when a requested
    // city has no matching course; nearby courses are then offered as fallback.
    const SEARCH_CITY_CENTRES = {
      agartala:[23.8315,91.2868], agra:[27.1767,78.0081], ahmedabad:[23.0225,72.5714],
      aizawl:[23.7271,92.7176], ajmer:[26.4499,74.6399], akola:[20.7002,77.0082],
      aligarh:[27.8974,78.0880], allahabad:[25.4358,81.8463], prayagraj:[25.4358,81.8463],
      amravati:[20.9374,77.7796], amritsar:[31.6340,74.8723], aurangabad:[19.8762,75.3433],
      bareilly:[28.3670,79.4304], belgaum:[15.8497,74.4977], belagavi:[15.8497,74.4977],
      bengaluru:[12.9716,77.5946], bangalore:[12.9716,77.5946], bhagalpur:[25.2425,86.9842],
      bhavnagar:[21.7645,72.1519], bhilai:[21.2095,81.4285], bhilwara:[25.3407,74.6313],
      bhopal:[23.2599,77.4126], bhubaneswar:[20.2961,85.8245], bikaner:[28.0229,73.3119],
      bilaspur:[22.0797,82.1391], chandigarh:[30.7333,76.7794], chennai:[13.0827,80.2707],
      coimbatore:[11.0168,76.9558], cuttack:[20.4625,85.8830], dehradun:[30.3165,78.0322],
      delhi:[28.6139,77.2090], dhanbad:[23.7957,86.4304], dharamshala:[32.2190,76.3234], dharwad:[15.4589,75.0078],
      dibrugarh:[27.4728,94.9120], durg:[21.1904,81.2849], erode:[11.3410,77.7172],
      faridabad:[28.4089,77.3178], firozabad:[27.1592,78.3957], gangtok:[27.3389,88.6065],
      gaya:[24.7955,84.9994], ghaziabad:[28.6692,77.4538], gorakhpur:[26.7606,83.3732],
      gurgaon:[28.4595,77.0266], gurugram:[28.4595,77.0266], guwahati:[26.1445,91.7362],
      gwalior:[26.2183,78.1828], hubli:[15.3647,75.1240], hyderabad:[17.3850,78.4867],
      imphal:[24.8170,93.9368], indore:[22.7196,75.8577], jabalpur:[23.1815,79.9864],
      jaipur:[26.9124,75.7873], jalandhar:[31.3260,75.5762], jalgaon:[21.0077,75.5626],
      jammu:[32.7266,74.8570], jamshedpur:[22.8046,86.2029], jodhpur:[26.2389,73.0243],
      kanpur:[26.4499,80.3319], kochi:[9.9312,76.2673], kolhapur:[16.7050,74.2433],
      kolkata:[22.5726,88.3639], kollam:[8.8932,76.6141], kota:[25.2138,75.8648],
      kozhikode:[11.2588,75.7804], lucknow:[26.8467,80.9462], ludhiana:[30.9010,75.8573],
      madurai:[9.9252,78.1198], mangaluru:[12.9141,74.8560], meerut:[28.9845,77.7064],
      mumbai:[19.0760,72.8777],
      // Navi Mumbai localities: use locality-level centres so a search such
      // as "Turbhe" can surface a course in nearby Ghansoli.
      turbhe:[19.0783,73.0180], ghansoli:[19.1240,72.9990],
      vashi:[19.0771,72.9986], koparkhairane:[19.1020,73.0000],
      airoli:[19.1590,72.9986], sanpada:[19.0610,73.0120],
      nerul:[19.0330,73.0197], belapur:[19.0160,73.0390],
      seawoods:[19.0210,73.0160], juinagar:[19.0470,73.0170],
      mysuru:[12.2958,76.6394], mysore:[12.2958,76.6394],
      nagpur:[21.1458,79.0882], nashik:[19.9975,73.7898], nellore:[14.4426,79.9865],
      noida:[28.5355,77.3910], panaji:[15.4909,73.8278], patna:[25.5941,85.1376],
      pondicherry:[11.9416,79.8083], puducherry:[11.9416,79.8083], pune:[18.5204,73.8567], wakad:[18.5975,73.7898],
      raipur:[21.2514,81.6296], rajkot:[22.3039,70.8022], ranchi:[23.3441,85.3096],
      rourkela:[22.2604,84.8536], salem:[11.6643,78.1460], shimla:[31.1048,77.1734],
      siliguri:[26.7271,88.3953], surat:[21.1702,72.8311], thane:[19.2183,72.9781],
      thiruvananthapuram:[8.5241,76.9366], thrissur:[10.5276,76.2144], tiruchirappalli:[10.7905,78.7047],
      udaipur:[24.5854,73.7125], ujjain:[23.1793,75.7849], vadodara:[22.3072,73.1812],
      varanasi:[25.3176,82.9739], vellore:[12.9165,79.1325], vijayawada:[16.5062,80.6480],
      visakhapatnam:[17.6868,83.2185], warangal:[17.9689,79.5941]
    };

    function getSearchCityCentre(location) {
      const key = clean(location).toLowerCase().replace(/\s+/g, " ").trim();
      return SEARCH_CITY_CENTRES[key] || null;
    }

    function distanceBetweenCoordinatesKm(lat1, lng1, lat2, lng2) {
      const radians = value => value * Math.PI / 180;
      const dLat = radians(lat2 - lat1);
      const dLng = radians(lng2 - lng1);
      const a = Math.sin(dLat / 2) ** 2
        + Math.cos(radians(lat1)) * Math.cos(radians(lat2)) * Math.sin(dLng / 2) ** 2;
      return 6371 * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    }

    // Build PIN-code geographic clusters from trusted course coordinates.
    // PIN numbers are not sequential geography, so nearby PINs are included
    // by distance from the searched PIN's robust median coordinate, never by
    // arithmetic on the six-digit PIN itself.
    let pincodeSearchCentres = new Map();

    function getCoursePincode(course) {
      const direct = clean(course.pincode).match(/\b[1-9]\d{5}\b/);
      if (direct) return direct[0];
      const address = [course.address, course.address_short, course.street_address_1, course.street_address_2]
        .map(clean).join(" ");
      const matches = address.match(/\b[1-9]\d{5}\b/g);
      return matches ? matches[matches.length - 1] : "";
    }

    function buildPincodeSearchIndex() {
      const pointsByPincode = new Map();
      allCourses.forEach(course => {
        const pin = getCoursePincode(course);
        const lat = Number(course.final_map_latitude), lng = Number(course.final_map_longitude);
        if (!pin || !Number.isFinite(lat) || !Number.isFinite(lng) || !isInsideIndia(course)) return;
        if (!pointsByPincode.has(pin)) pointsByPincode.set(pin, []);
        pointsByPincode.get(pin).push([lat, lng]);
      });
      pincodeSearchCentres = new Map();
      pointsByPincode.forEach((points, pin) => {
        const median = index => {
          const values = points.map(point => point[index]).sort((a,b)=>a-b);
          const mid = Math.floor(values.length / 2);
          return values.length % 2 ? values[mid] : (values[mid - 1] + values[mid]) / 2;
        };
        pincodeSearchCentres.set(pin, [median(0), median(1)]);
      });
    }

    function courseMatchesPincode(course, pincode) {
      const centre = pincodeSearchCentres.get(pincode);
      if (!centre) return getCoursePincode(course) === pincode;
      const lat = Number(course.final_map_latitude), lng = Number(course.final_map_longitude);
      if (!Number.isFinite(lat) || !Number.isFinite(lng)) return getCoursePincode(course) === pincode;
      // Eight kilometres captures adjoining neighbourhood PINs while
      // preventing distant PINs with numerically adjacent codes from leaking in.
      return distanceBetweenCoordinatesKm(lat, lng, centre[0], centre[1]) <= 8;
    }

    function courseMatches(course, searchTerm, smartSearch, ignoreLocation = false) {
      if (smartSearch) {
        if (smartSearch.pincode && !courseMatchesPincode(course, smartSearch.pincode)) return false;
        if (smartSearch.sanyamOnly) {
          const title = clean(course.title);
          if (!/\bsanyam\b/i.test(title)) return false;
          if (smartSearch.sanyamLevel && !new RegExp("\\bsanyam(?:\\s+level)?\\s+" + smartSearch.sanyamLevel + "\\b", "i").test(title)) return false;
        }
        if (smartSearch.category) {
          const presentation = getCoursePresentation(course);
          if (!presentation || presentation.category !== smartSearch.category) return false;
        }
        if (smartSearch.subtype) {
          const presentation = getCoursePresentation(course);
          if (!presentation || presentation.label !== smartSearch.subtype) return false;
        }
        if (smartSearch.courseLabel) {
          const presentation = getCoursePresentation(course);
          if (!presentation || presentation.label !== smartSearch.courseLabel) return false;
        }
        if (smartSearch.vacationOnly && !/\bvacation\b/i.test(clean(course.title))) return false;
        if (smartSearch.durationDays) {
          const durationPattern = new RegExp("\\b" + smartSearch.durationDays + "\\s*[- ]?\\s*days?\\b", "i");
          if (!durationPattern.test(clean(course.title))) return false;
        }
        if (smartSearch.teacherAll && smartSearch.teacherAll.length) {
          const courseTeachers = clean(course.teachers).toLowerCase();
          if (!smartSearch.teacherAll.every(name => courseTeachers.includes(name))) return false;
        } else if (smartSearch.teacher && !clean(course.teachers).toLowerCase().includes(smartSearch.teacher)) return false;
        if (smartSearch.language) {
          const languages = clean(course.language).toLowerCase().split(/[,\s]+/).filter(Boolean);
          if (!languages.includes(smartSearch.language)) return false;
        }
        if (smartSearch.dateRange) {
          const start = parseSearchDate(course.start_date);
          const end = parseSearchDate(course.end_date) || start;
          if (!start || !end) return false;
          if (smartSearch.dateStartOnly) {
            if (start < smartSearch.dateRange.from || start > smartSearch.dateRange.to) return false;
          } else if (end < smartSearch.dateRange.from || start > smartSearch.dateRange.to) return false;
        }
        const searchLocations = smartSearch.locations && smartSearch.locations.length
          ? smartSearch.locations
          : (smartSearch.location ? [smartSearch.location] : []);
        if (smartSearch.isNearMe) { const point = userLocationMarker?.getLatLng(); const lat = Number(course.final_map_latitude), lng = Number(course.final_map_longitude); if (!point || !Number.isFinite(lat) || !Number.isFinite(lng) || distanceBetweenCoordinatesKm(point.lat, point.lng, lat, lng) > 50) return false; }
        if (!ignoreLocation && searchLocations.length && !searchLocations.some(location => courseMatchesSearchLocation(course, location))) return false;
        if (smartSearch.category || smartSearch.teacher || smartSearch.language || smartSearch.dateRange || smartSearch.durationDays || smartSearch.sanyamOnly || smartSearch.pincode || searchLocations.length || smartSearch.isNearMe) return true;
      }
      if (!searchTerm) return true;
      return (courseSearchTextCache.get(course) || "").includes(searchTerm) || matchesFuzzySearch(course, searchTerm);
    }

    function renderMarkers() {
      const searchInput = document.getElementById("searchInput");
      const clearBtn = document.getElementById("clearSearchBtn");
      const rawSearch = clean(searchInput.value);
      const searchTerm = rawSearch.toLowerCase();
      const smartSearch = parseSmartCourseSearch(rawSearch);
      if (smartSearch?.isNearMe && !userLocationMarker && !nearMeLocationRequested) { nearMeLocationRequested = true; startLiveLocation(); }
      const selectedCategoriesKey = [...selectedCourseCategories].sort().join("||");
      const filterKey = (activeDateFilter ? activeDateFilter.preset + ":" + activeDateFilter.from.getTime() + ":" + activeDateFilter.to.getTime() : "all-dates") + "|" + searchTerm + "|" + (smartSearch ? [smartSearch.category, smartSearch.subtype, smartSearch.courseLabel, smartSearch.vacationOnly, smartSearch.isAshramSearch, smartSearch.pincode, smartSearch.sanyamOnly, smartSearch.sanyamLevel, (smartSearch.locations || [smartSearch.location]).join(" OR "), smartSearch.teacher, (smartSearch.teacherAll || []).join("+"), smartSearch.durationDays, smartSearch.language, smartSearch.dateRange ? smartSearch.dateRange.from.getTime() + ":" + smartSearch.dateRange.to.getTime() : ""].join("@") : "") + "|" + selectedCategoriesKey;

      if (searchTerm.length >= 3 && searchTerm !== lastTrackedSearch) {
        clearTimeout(searchTrackTimer);
        searchTrackTimer = setTimeout(() => {
          lastTrackedSearch = searchTerm;
          trackEvent("area_search", { search_term: searchTerm });
        }, 900);
      }

      clearBtn.classList.toggle("show", !!searchTerm);
      if (filterKey === lastRenderedSearchTerm) return;
      lastRenderedSearchTerm = filterKey;

      let shown = 0;
      let usedNearbyFallback = false;
      const visibleLatLngs = [];
      const visibleMarkers = [];
      const searchLocations = smartSearch && (smartSearch.locations?.length || smartSearch.location)
        ? (smartSearch.locations?.length ? smartSearch.locations : [smartSearch.location])
        : [];

      const baseCandidates = courseMarkerEntries.filter(entry => {
        if (smartSearch?.isAshramSearch) {
          const ashramVenueText = [
            entry.course.ashram_name, entry.course.address, entry.course.venue,
            entry.course.location, entry.course.center_name, entry.course.city
          ].map(clean).join(" ");
          const isKnownDharamshalaAshramVenue =
            /vvki art of living yoga and meditation centre|village gujrehra|kailash ashram/i.test(ashramVenueText);
          if (!entry.course.is_ashram_programme && !isKnownDharamshalaAshramVenue) return false;
        }
        if (!courseMatches(entry.course, searchTerm, smartSearch, searchLocations.length > 0)) return false;
        if (!dateFilterMatches(entry.course)) return false;
        const presentation = getCoursePresentation(entry.course);
        if (!presentation) return false;
        if (!smartSearch?.category && selectedCourseCategories.size && !selectedCourseCategories.has(presentation.category)) return false;
        return true;
      });

      let resultEntries = [];
      if (searchLocations.length) {
        const included = new Set();
        searchLocations.forEach(location => {
          const exact = baseCandidates.filter(entry => courseMatchesSearchLocation(entry.course, location));
          let chosen = exact;
          const locationKey = clean(location).toLowerCase();
          const includeNearbyDharamshalaAmps =
            locationKey === "dharamshala" &&
            smartSearch?.category === "Advance Meditation Program";
          const includeNearbyLocalityCourses = [
            "turbhe","ghansoli","vashi","koparkhairane","airoli","sanpada",
            "nerul","belapur","seawoods","juinagar"
          ].includes(locationKey);

          // Nearby results are additive for locality searches and Dharamshala
          // AMP searches: preserve exact matches and add qualifying nearby
          // courses rather than using proximity only as an empty-result fallback.
          if (!exact.length || includeNearbyDharamshalaAmps || includeNearbyLocalityCourses) {
            const centre = getSearchCityCentre(location);
            if (centre) {
              const localityKeys = new Set([
                "turbhe","ghansoli","vashi","koparkhairane","airoli","sanpada",
                "nerul","belapur","seawoods","juinagar"
              ]);
              const isLocalitySearch = localityKeys.has(clean(location).toLowerCase());
              const nearbyRadiusKm = includeNearbyDharamshalaAmps ? 50 : isLocalitySearch ? 10 : 50;
              const nearbyRanked = baseCandidates
                .filter(entry => !courseMatchesSearchLocation(entry.course, location))
                .filter(entry => !includeNearbyDharamshalaAmps || !entry.course.is_ashram_programme)
                .map(entry => ({
                  entry,
                  distance: distanceBetweenCoordinatesKm(centre[0], centre[1], entry.lat, entry.lng)
                }))
                .filter(item => Number.isFinite(item.distance) && item.distance <= nearbyRadiusKm)
                .sort((a, b) => a.distance - b.distance);
              // Dharamshala AMP search shows every qualifying nearby
              // non-Ashram AMP; other fallback searches retain the top ten.
              const nearby = (includeNearbyDharamshalaAmps ? nearbyRanked : nearbyRanked.slice(0, 10))
                .map(item => item.entry);
              if (nearby.length) {
                chosen = [...exact, ...nearby];
                usedNearbyFallback = true;
              }
            }
          }
          chosen.forEach(entry => {
            if (!included.has(entry.marker)) {
              included.add(entry.marker);
              resultEntries.push(entry);
            }
          });
        });
      } else {
        resultEntries = baseCandidates;
      }

      resultEntries.forEach(entry => {
        visibleMarkers.push(entry.marker);
        visibleLatLngs.push([entry.lat, entry.lng]);
        shown++;
      });

      const nextMarkerSet = new Set(visibleMarkers);
      const markersToRemove = [];
      const markersToAdd = [];
      activeMapMarkers.forEach(marker => {
        if (!nextMarkerSet.has(marker)) markersToRemove.push(marker);
      });
      nextMarkerSet.forEach(marker => {
        if (!activeMapMarkers.has(marker)) markersToAdd.push(marker);
      });
      if (markersToRemove.length) markerCluster.removeLayers(markersToRemove);
      if (markersToAdd.length) markerCluster.addLayers(markersToAdd);
      activeMapMarkers = nextMarkerSet;

      scheduleCourseLabelLayout();
      document.getElementById("stats").textContent = usedNearbyFallback
        ? `${shown} courses (including nearby, within ${clean(searchLocations[0]).toLowerCase() === "dharamshala" ? 50 : ["turbhe","ghansoli","vashi","koparkhairane","airoli","sanpada","nerul","belapur","seawoods","juinagar"].includes(clean(searchLocations[0]).toLowerCase()) ? 10 : 50} km)`
        : `${shown} of ${selectableCourseCount} programmes`;

      if ((searchTerm || smartSearch) && visibleLatLngs.length > 1) {
        map.stop();
        map.fitBounds(L.latLngBounds(visibleLatLngs), {
          padding: [60, 60],
          maxZoom: 13,
          animate: false
        });
      }
    }

    function syncCourseFilterCheckboxes(categories) {
      const optionsContainer = document.getElementById("courseFilterOptions");
      if (!optionsContainer) return;
      optionsContainer.querySelectorAll("input[data-course-category]").forEach(input => {
        input.checked = selectedCourseCategories.has(input.value);
      });
      const allBox = optionsContainer.querySelector("input[value='__ALL__']");
      if (allBox) allBox.checked = categories.length > 0 && categories.every(category => selectedCourseCategories.has(category));
    }

    function updateCourseFilterLabel() {
      const trigger = document.getElementById("courseFilterTrigger");
      if (trigger) trigger.textContent = "Course Type";
      const categories = COURSE_CATEGORY_ORDER.filter(category =>
        allCourses.some(course => getCoursePresentation(course)?.category === category)
      );
      syncCourseFilterCheckboxes(categories);
    }

    function populateCourseFilter() {
      const optionsContainer = document.getElementById("courseFilterOptions");
      if (!optionsContainer) return;
      const availableCategories = new Set();
      allCourses.forEach(course => {
        const presentation = getCoursePresentation(course);
        if (presentation) availableCategories.add(presentation.category);
      });
      const categories = COURSE_CATEGORY_ORDER.filter(category => availableCategories.has(category));
      if (selectedCourseCategories.size === 0) selectedCourseCategories = new Set(categories);
      optionsContainer.innerHTML = "";

      const addOption = (category, index, isAll = false) => {
        const label = document.createElement("label");
        label.className = "course-filter-option";
        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.value = isAll ? "__ALL__" : category;
        checkbox.id = "courseFilterOption" + index;
        if (!isAll) checkbox.dataset.courseCategory = "true";
        const representativeCourse = isAll ? null : allCourses.find(course => {
          const presentation = getCoursePresentation(course);
          return presentation && presentation.category === category;
        });
        const categoryColor = isAll ? "#1671b8" : getCourseMarkerColor(representativeCourse);
        checkbox.style.accentColor = categoryColor;
        checkbox.addEventListener("change", () => {
          if (isAll) {
            // All is a master switch: checked means every category is included.
            selectedCourseCategories = checkbox.checked ? new Set(categories) : new Set();
          } else {
            const allWereSelected = categories.length > 0 &&
              categories.every(item => selectedCourseCategories.has(item));
            if (allWereSelected) {
              // First category click from the All state starts a focused selection.
              selectedCourseCategories = new Set([category]);
            } else if (checkbox.checked) {
              // From a focused selection, additional categories can be added.
              selectedCourseCategories.add(category);
            } else {
              selectedCourseCategories.delete(category);
            }
          }
          syncCourseFilterCheckboxes(categories);
          renderMarkers();
        });
        const swatch = document.createElement("span");
        swatch.className = "course-filter-swatch";
        swatch.style.backgroundColor = categoryColor;
        const text = document.createElement("span");
        text.textContent = isAll ? "All" : (COURSE_CATEGORY_LABELS[category] || category);
        label.appendChild(checkbox);
        label.appendChild(swatch);
        label.appendChild(text);
        optionsContainer.appendChild(label);
      };
      addOption("__ALL__", 0, true);
      categories.forEach((category, index) => addOption(category, index + 1));
      syncCourseFilterCheckboxes(categories);
      updateCourseFilterLabel();
    }

    function resetFilters() {
      document.getElementById("searchInput").value = "";
      closeCitySuggestions();
      selectedCourseCategories = new Set(COURSE_CATEGORY_ORDER.filter(category => allCourses.some(course => getCoursePresentation(course)?.category === category)));
      activeDateFilter = null;
      const menu = document.getElementById("courseFilterMenu");
      const trigger = document.getElementById("courseFilterTrigger");
      if (menu) menu.querySelectorAll('input[type="checkbox"]').forEach(input => { input.checked = false; });
      if (menu) menu.classList.remove("open");
      const filterCard = document.getElementById("courseFilterCard");
      if (filterCard) filterCard.classList.remove("menu-open");
      const filterSearch = document.getElementById("courseFilterSearch");
      if (filterSearch) filterSearch.value = "";
      if (menu) menu.querySelectorAll(".course-filter-option").forEach(option => { option.style.display = "flex"; });
      if (trigger) trigger.setAttribute("aria-expanded", "false");
      if (menu) menu.querySelectorAll('input[type="checkbox"]').forEach(input => { input.checked = input.value === "__ALL__" || selectedCourseCategories.has(input.value); });
      updateCourseFilterLabel();
      renderMarkers();
      map.setView([22.9734, 78.6569], getDefaultMapZoom());
    }

    async function loadAshramProgrammes() {
      const [programmesResponse, ashramsResponse] = await Promise.all([
        fetch("ashram_programs.json"),
        fetch("ashrams.json")
      ]);
      if (!programmesResponse.ok) throw new Error("Could not load ashram_programs.json");
      if (!ashramsResponse.ok) throw new Error("Could not load ashrams.json");
      const payload = await programmesResponse.json();
      const ashrams = await ashramsResponse.json();
      const normalize = value => clean(value).toLowerCase().replace(/[^a-z0-9]+/g, "");
      const coordinates = new Map();
      ashrams.forEach(ashram => {
        const key = normalize(ashram.name);
        if (key) coordinates.set(key, ashram);
      });
      const sourceAliases = {
        "bodh gaya ashram": "Bodhgaya Ashram",
        "triveni ashram": "Pune Ashram",
        "vidarbha ashram": "Nagpur Ashram",
        "farrukhabad ashram": "Farrukhabad Gurukul Ashram",
        "ssu gurukul": "Sri Sri University"
      };
      const getAshram = record => {
        const sourceName = clean(record.ashram_name).split(",")[0];
        const canonicalName = sourceAliases[sourceName.toLowerCase()] || sourceName;
        const wanted = normalize(canonicalName);
        return coordinates.get(wanted) || [...coordinates.values()].find(item =>
          normalize(item.name) === wanted || normalize(item.name).startsWith(wanted)
        );
      };
      ashramProgramRecords = (payload.records || []).filter(record =>
        ["approved", "published", "active", "pushed_to_gws"].includes(clean(record.workflow_status).toLowerCase()) &&
        clean(record.visibility).toLowerCase() === "public"
      ).flatMap(record => {
        const ashram = getAshram(record);
        if (!ashram) return [];
        const start = clean(record.course_dates?.start);
        const end = clean(record.course_dates?.end);
        return [{
          course_id: "ASHRAM-" + clean(record.event_id),
          title: clean(record.course_name || record.course_type || "Ashram Programme"),
          ctype: clean(record.course_type),
          start_date: start.split(" ")[0],
          end_date: end.split(" ")[0],
          weekday_timings: [start.split(" ")[1], end.split(" ")[1]].filter(Boolean).join(" – "),
          address: clean(record.ashram_name),
          address_short: clean(record.ashram_name),
          center_name: clean(record.ashram_name),
          city: clean(ashram.city),
          teachers: clean(record.teacher_name),
          phone: clean(record.contact),
          register_url: clean(record.registration_link),
          final_map_latitude: ashram.latitude,
          final_map_longitude: ashram.longitude,
          course_fee: "",
          currency: "INR",
          is_ashram_programme: true,
          ashram_name: clean(record.ashram_name),
          event_id: record.event_id
        }];
      });
      console.info("Approved Ashram programmes prepared for map: " + ashramProgramRecords.length);
      return ashramProgramRecords;
    }

    async function loadCourses() {
      try {
        const response = await fetch("courses_for_map_final.json");

        if (!response.ok) {
          throw new Error("Could not load courses_for_map_final.json");
        }

        const fetchedCourses = await response.json();
        const fetchedAshramProgrammes = await loadAshramProgrammes();

        // The map is India-only. Validate plotted coordinates against the
        // actual national boundary to exclude overseas and mis-geocoded records.
        // Wait for the boundary geometry before filtering, so no outside markers
        // can flash briefly while the map is loading.
        if (indiaBoundaryReady) await indiaBoundaryReady;
        const nonAshramCourses = fetchedCourses.filter(course => !isAshramVenue(course));
        const regularIndiaCourses = nonAshramCourses.filter(isInsideIndia);
        const ashramIndiaProgrammes = fetchedAshramProgrammes.filter(isInsideIndia);
        allCourses = [...regularIndiaCourses, ...ashramIndiaProgrammes];
        const outsideIndiaCount = nonAshramCourses.length - regularIndiaCourses.length;
        console.info(`India-only map: ${regularIndiaCourses.length} regular courses and ${ashramIndiaProgrammes.length} Ashram programmes retained; ${outsideIndiaCount} regular records outside India or with invalid coordinates excluded.`);
        selectableCourseCount = allCourses.filter(course => !!getCoursePresentation(course)).length;
        populateCourseFilter();

        buildCitySuggestionIndex();
        buildPincodeSearchIndex();
        prepareSearchIndexes();
        buildMarkerCache();
        renderMarkers();

        let searchDebounceTimer = null;

        const citySearchInput = document.getElementById("searchInput");
        citySearchInput.placeholder = "City";
		citySearchInput.addEventListener("input", () => {
          clearTimeout(searchDebounceTimer);
          renderCitySuggestions(citySearchInput.value);
          searchDebounceTimer = setTimeout(renderMarkers, 350);
        });
        citySearchInput.addEventListener("keydown", handleCitySearchKeydown);
        citySearchInput.addEventListener("focus", () => {
          if (clean(citySearchInput.value)) renderCitySuggestions(citySearchInput.value);
        });
        document.addEventListener("click", event => {
          const searchCard = document.querySelector(".search-card");
          if (searchCard && !searchCard.contains(event.target)) closeCitySuggestions();
        });

        const courseFilterTrigger = document.getElementById("courseFilterTrigger");
        const courseFilterMenu = document.getElementById("courseFilterMenu");
        courseFilterTrigger.addEventListener("click", () => {
          const isOpen = courseFilterMenu.classList.toggle("open");
          document.getElementById("courseFilterCard").classList.toggle("menu-open", isOpen);
          courseFilterTrigger.setAttribute("aria-expanded", String(isOpen));
          if (isOpen) {
            // Do not summon the mobile keyboard just by opening the filter.
            // Users can tap the optional filter-search field when they want to type.
            const activeElement = document.activeElement;
            if (activeElement && activeElement !== courseFilterTrigger &&
                (activeElement.id === "searchInput" || activeElement.id === "courseFilterSearch")) {
              activeElement.blur();
            }
          }
        });
        document.addEventListener("click", event => {
          const card = document.getElementById("courseFilterCard");
          if (card && !card.contains(event.target)) {
            courseFilterMenu.classList.remove("open");
            document.getElementById("courseFilterCard").classList.remove("menu-open");
            courseFilterTrigger.setAttribute("aria-expanded", "false");
          }
        });

      } catch (error) {
        document.getElementById("stats").textContent =
          "Error loading map data. Please refresh and check the console.";
        console.error("Course Finder data loading failed:", error);
      }
    }

    // Keep the map and floating controls aligned with mobile browser chrome
    // and move the bottom controls above the on-screen keyboard when it opens.
    (function setupMobileViewport() {
      const viewport = window.visualViewport;
      const updateViewport = () => {
        let keyboardInset = 0;
        if (viewport && document.activeElement &&
            (document.activeElement.id === "searchInput" || document.activeElement.id === "courseFilterSearch")) {
          keyboardInset = Math.max(0, window.innerHeight - viewport.height - viewport.offsetTop);
          if (keyboardInset < 100) keyboardInset = 0;
        }
        document.documentElement.style.setProperty("--keyboard-inset", keyboardInset + "px");
        if (map) map.invalidateSize({ pan: false });
      };
      if (viewport) {
        viewport.addEventListener("resize", updateViewport);
        viewport.addEventListener("scroll", updateViewport);
      }
      window.addEventListener("resize", updateViewport, { passive: true });
      window.addEventListener("orientationchange", () => setTimeout(updateViewport, 250), { passive: true });
      document.addEventListener("focusin", updateViewport);
      document.addEventListener("focusout", () => setTimeout(updateViewport, 120));
      updateViewport();
    })();

    initMap();
    loadCourses();
  </script>
	  <script>
	  if ("serviceWorker" in navigator) {
		window.addEventListener("load", () => {
		  navigator.serviceWorker.register("service-worker.js").catch(console.error);
		});
	  }
	</script>
</body>
</html>

# 21 December 2026 — Mobile search capsule refinement
- Centered the unified search capsule horizontally on phone-sized screens, preserving its bottom safe-area and keyboard-inset positioning.
- Replaced the rotating example placeholder with the static label `City`.
- Kept the Course Type control embedded inside the same outer pill, with a softly inset rounded treatment rather than a separate adjacent card.
- Synchronized root and website HTML copies; both have the same blob SHA. Visual browser/device verification remains pending. Production untouched.


### Partial multi-word teacher search fix — 21 December 2026
- Teacher matching now recognises consecutive partial name tokens by prefix, so a query such as `ladoo kum` resolves to the canonical teacher name `ladoo kumawat` instead of leaving the final partial token to be misinterpreted.
- Single-token prefixes of known teacher-name words (minimum three characters) also resolve to the canonical teacher, supporting searches such as `kum`.
- Full-name, teacher-alias, course, city and other smart-search paths remain in place. Root and `website/` HTML copies are synchronized; service-worker cache advanced to v70.
- Code-path checks completed for the new prefix matcher. Live browser/data verification remains pending; production untouched.
 

### Lonavala city autocomplete — 21 December 2026
- Added Lonavala as a recognised Maharashtra city suggestion even when the current course feed has no exact Lonavala city-field record.
- Added Lonavala's geographic centre so the existing nearby-course fallback can work for this destination when exact city matches are absent.
- Root and `website/` HTML copies synchronized; service-worker cache advanced to v71. Production untouched.


### Low-zoom labels for focused search results — 21 December 2026
- Course labels now remain visible below zoom level 5 when an active search has narrowed the visible marker set to 1–20 courses.
- The unfiltered country/India overview still hides individual labels at low zoom to prevent map clutter; existing collision layout and marker positions are unchanged.
- Root and website HTML copies synchronized; service-worker cache advanced to v72. Production untouched.


### Teacher search for Ashram programme titles — 21 December 2026
- Fixed Ashram programme records whose `teacher_name` is blank but whose course title contains an instructor after "with".
- The four Triveni Ashram, Pune events with Rishi Vidhyadhar in their titles now populate the teacher field and enter the existing teacher search index.
- Normalises trailing "Ji" honorific and joined "Vidhyadharji" spelling for consistent matching.
- Root and website HTML copies synchronized; service-worker cache advanced to v73. Production untouched.


### Correct Yogi Umesh Ashram teacher indexing — 21 December 2026
- Clarified and fixed the full cause: Moodadi event 3703 has an empty structured `teacher_name`; the instructor appears only in `course_name` as "4 Days Amp with Yogi Umesh ji".
- The map conversion now extracts that title-only teacher and canonicalizes "Yogi Umesh" to the regular catalogue teacher name "Umesh Pradhan", matching the existing search alias.
- This fixes both the missing teacher-index value and the cross-dataset alias mismatch. Cache v74; production untouched.


### Multi-teacher Ashram title indexing — 21 December 2026
- Fixed title-derived teacher extraction to split co-teachers separated by ampersand or "and", rather than storing the entire co-teacher phrase as one teacher.
- Removes parenthetical aliases and attached/separate "Ji" honorifics per teacher; canonicalizes Hasan Tafti to Hassan Tafti and retains Yogi Umesh → Umesh Pradhan.
- This makes single-teacher searches such as "Tafti" match Ashram events that list Hassan/Hasan Tafti alongside another teacher.
- Root and website HTML copies synchronized; service-worker cache advanced to v75. Production untouched.


### Rishikesh Swarg Dham visibility audit — 21 December 2026
- Added a source-name alias from "Rishikesh Swarg Dham (Ved Nikethan)" to the existing "Ved Niketan Rishikesh" map location.
- Static audit now resolves all 586 public approved/pushed Ashram records to a known Ashram location (previously 12 Rishikesh records were silently dropped).
- Identified one source date anomaly, event 5442 (start 29 Jan 2027, end 3 Jan 2027); left source data unchanged pending verification.
- Root and website HTML copies synchronized; service-worker cache advanced to v76. Production untouched.


### Conservative teacher inference from Ashram titles — 21 December 2026
- Added a fallback for Ashram records with blank teacher fields and no "with" phrase: match exact full teacher names against the existing regular-course teacher catalogue.
- Static audit identified four recoverable cases (Supriya Khule, Manoj Rao, Sunil Gambhir, Prashant Rajore); all four now resolve without guessing from single surnames.
- Service-worker cache advanced to v77; production untouched.


### Teacher-search filter reset — 21 December 2026
- When the smart search parser recognises a new teacher (including a different teacher or multi-teacher alias), the course-type filter automatically returns to All categories.
- Prevents a previous city/course filter (e.g. Pune + AMP) from hiding other course types when the user switches to a teacher search (e.g. Tarun Kathuria).
- Clearing the search resets the teacher-change detector; manually selected course filters continue to work until another teacher search is recognised.
- Root and website HTML copies synchronized; service-worker cache advanced to v78. Production untouched.


### Teacher search with final initial — 21 December 2026
- Partial multi-word teacher matching now accepts a one-letter final initial when preceding typed name tokens have at least three characters.
- "Tarun K" resolves to "Tarun Kathuria" (the only canonical teacher in the current catalogue matching that prefix), so all matching courses are included.
- Other one-letter tokens in earlier positions remain disallowed to avoid broad false positives.
- Service-worker cache advanced to v79. Production untouched.


### Single-token teacher surname search — 21 December 2026
- Fixed single-word teacher searches to collect all canonical teacher names containing the typed token, instead of selecting the first matching name only.
- Single-token searches use OR matching across those teacher identities; multi-teacher aliases such as Bawa Dinesh retain their existing AND semantics.
- "Rajendran" now matches Anand Rajendran, Meenaka Rajendran, T K Rajendran, and any other catalogue teacher with that surname, instead of arbitrarily returning one teacher's programmes.
- Service-worker cache advanced to v81. Production untouched.


### One-fetch VVMVP Ashram indexing — 26 December 2026
- Normalized the embedded shared VVMVP event collection as either an array or keyed object and added checks for missing/duplicate event IDs.
- Standardized VVMVP output names from the curated Ashram registry; corrected Vasad to use its VVMVP Ashram page.
- Added public pushed_to_gws events to the eligible workflow statuses while retaining visibility and upcoming-start filtering; the source enabled flag remains ignored.
- Replaced each successful VVMVP Ashram partition from the current shared snapshot so stale records absent from the source do not remain in the separate dataset.
- Marked Bengal and Amravati inactive for indexing. Dharamshala, Siliguri and Itanagar keep their source-specific adapters.
- Kept the Ashram dataset separate from the regular course feed; live workflow refresh and staging validation remain pending. Production untouched.

### VVMVP source validation — 26 December 2026
- Resolved duplicate Kollam portal metadata using current feed event counts before prior-record counts; the uploaded feed shows ID 16 has six events and ID 27 has none.
- Skip eligible records with missing or inverted event dates and report the count per Ashram. This excludes malformed Diphu event 5442 until the source dates are fixed.
- Flagged six Kollam events with empty link tokens for destination verification; their generated numeric event URLs have not been live-checked.

### Fail closed on partial VVMVP HTML — 26 December 2026
- The first automatic Actions run revealed that Python's page fetch saw only 5 VVMVP events covering 1/21 active Ashrams. The output was reduced to 27 records.
- Restored root and website Ashram snapshots to the prior 587-record Library copy.
- Added a completeness gate so short/low-coverage shared feeds abort before writing data, and changed extraction to select the largest valid embedded event object.
- Current limitation: the latest extraction method has not yet been proven to return the 533-event payload in Actions; do not merge the separate dataset into the final map feed.

### REST fallback validation — 26 December 2026
- Tried the page-advertised REST URL with its nonce after the HTML supplied only five events; Actions still returned five.
- The completeness gate stopped the run without a write. Both static Ashram JSON copies remain restored at 587 records.
- Waiting for the exact request code behind the 533-record sample before another source-specific change.

### Mac India refresh and unified map data — 26 December 2026
- Confirmed India-side shared VVMVP extraction, 533 source events; Mac refresh uploaded 553 public Ashram records including 184 Bangalore and 39 Vasad. Two adapters retained previous records on failure. Installed network-aware 72-hour Mac refresh; first unattended upload pending.
- Added validated combined data builder and optimization workflow push trigger; independently refreshed sources now produce one map feed. First CI build #22 passed: 6,162 regular + 553 Ashram records, 6,715 combined.
- Website now fetches only course_map_data.json for all course and Ashram data; cache v82. Corrected public registry source URLs, kept existing Rishikesh campus display/search identity and existing SSU exclusion. Existing search, course filters and coordinates retained.
- Verified live preview fetch calls and search counts: Bangalore 184, both Rishikesh campuses 35, Vasad 39. Production and main untouched.

### Finish source adapter validation — 26 December 2026
- Corrected Siliguri Manonmani adapter to follow official external Art of Living event detail links and validate structured event metadata. Two dated AMPs with Amit Dhanuka (7–10 Jan and 11–14 Feb 2027); both registration links work.
- Fixed Itanagar structured programme parser; distinguished actual venues from repeated organizer address, excluded Tezu/Naharlagun and online events. Zero newly scheduled campus courses, retained one ongoing Dec 24–27 AMP until expiry. No invented registration link.
- Independently refreshed both sources successfully; all 550 other records intact, total 553. All six Kollam numeric event links validated. Combined workflow #23 succeeded. Optimization only, production untouched.

### Regular data publication safeguards — 26 December 2026
- Added regular completeness guard (empty or >50% shrink rejected); preserves previous snapshot on failure. Added duplicate regular identity rejection and exact shared official registration event-ID dedup. Filters invalid/inverted/expired regular rows and expired Ashram rows in combined output; raw inputs retained. Frontend filters current dates on load including stale cached map data.
- Local tests passed; GitHub combined publication #24 succeeded: 6,153 current regular + 553 Ashram = 6,706, from 6,162 + 553 raw records. Only optimization modified; Mac 72h refresh and combined JSON architecture unchanged.
- Daily 08:00 IST scheduling remains pending verified deployment/default-branch settings and first full manual/scheduled regular fetch. GitHub default still main as at audit. Original production repo and deployment untouched.

### Special Ashram programme search — 26 December 2026
- Fixed Experiential Wisdom With Gurudev (existing VVMVP 5370) not matching national programme search; added dynamic source-type search fallback, all-selection visibility, corrected Intuition/VTP/AMP/HP classification for 38 previously unclassified real Ashram records, dynamic search for six special records, and exclusion of one literal test placeholder from map (raw retained). Fixed date precedence and teacher extraction. All three regression suites passed; regular course classification unchanged. No source dataset or refresh schedule changes; optimization only.


### Comprehensive search QA — 26 December 2026 (optimization)
- Snapshot: combined JSON contained 6,326 records (5,773 regular + 553 Ashram); actual frontend boundary, venue, expiry and presentation checks yielded 5,686 searchable programmes before cross-source deduplication. Exact VVMVP event IDs 4260, 4562 and 5032 occurred in both feeds; prefer the eligible Ashram record, leaving 5,683 searchable programmes on this snapshot. JSON and fetching pipelines unchanged.
- Full inventory (before removing those three copies): 3,504 indexed teacher names (zero omissions), 1,269 indexed cities (two raw-label discrepancies), 23 populated campuses and all 15 classified regular categories (zero omissions). Five Pune-labelled records are outside the intentional 25 km radius; the sixth, Rishikesh, was duplicate event 4260. No radius or coordinates changed. After deduplication the catalogue has 1,267 city labels; all 12 regression tests passed with the final HTML, including all 55 data-indexed course terms and special labels in this snapshot.
- Search fixes: exact city takes precedence over fuzzy prefixes and teacher surnames, canonical city aliases, exact full teacher names before course keywords, normalized teacher spacing/honorifics and aliases, All includes all classified courses without adding dropdown choices, invalid calendar dates return no results, specific named date ranges supported, India calendar day, fixed Holi and voice regex escaping. Voice text normalization tested but actual microphone/audio recognition not exercised.
- Browser verified Experiential Wisdom 30 Jan–1 Feb 2027 (VVMVP 5370), Raipur 28, Baroda/Vadodara 90 each, Utkarsh Gupta 2, impossible date 0, Rishikesh umbrella 35 (23 + 12) on deployed optimization HTML before duplicate suppression. Dataset/date-dependent counts are diagnostics.
- Only TejasSamel/aol-course-map-new optimization; original production, single combined JSON, regular fetch schedule, Mac 72-hour process and visible UI layout unchanged. Search changes 532c65f, 69416a8; test files added/updated; isolated search-regression GitHub Actions workflow a4c35ad.

- Follow-up: 461 distinctive full Ashram titles (four or more normalized words, excluding general indexed aliases) tested automatically. Fixed exact title recognition including Rishikesh Special Winter Fiesta Youth AMP (event 4562); all 13 regression tests pass. Commits 0fd7860 and fcff5cf. Final deduplicated deployment showed 5,683 programmes; the six targeted browser searches were repeated successfully after deduplication. Initial GitHub regression workflow run 51932878074 succeeded. Combined JSON remained byte-identical.


### 26 Dec 2026 — Verified course coordinate corrections
- Added 58 manual corrections, preserving previous CSV rows. Applied them when building the unified feed, including push-only updates; exact verified full address + PIN matches can correct recurring courses with new IDs only when >15 km away. Explicit manual overrides take precedence; conflicting addresses are excluded from venue reuse.
- Added automated nationwide geography diagnostics and five regression tests. No changes to UI/search, regular schedule, Mac Ashram refresh or unified JSON architecture.


- Changed combined course data service-worker caching to network-first with offline fallback so verified coordinates appear on the next online visit instead of a subsequent reload. Other assets are unchanged.

### 26 Dec 2026 — Responsive Course Finder interface
- New compact map control dock, high-contrast search/filter, larger location and Ashram controls, refined cluster counts and programme popups, safe-area/keyboard/landscape layout. Retained the unified search capsule, existing photo markers and all popup actions. Mobile country framing and search viewport padding refined. Bumped PWA shell cache to v84; network-first combined JSON still unchanged.

- Follow-up visual preference: removed the enclosing rectangular dock; search, course filter, Near Me, Ashram switch and programme count are independent floating capsules. Round controls and popup action pills retain the existing handlers, colours, map and responsive behaviour.


### 26 Dec 2026 — Half-sun voice feedback
- Added listening-only sunrise and floating interim transcript without changing capsules, aliases, recognition language, silence duration or normal auto-search. Removed competing microphone pulse while retaining the listening indicator. Handles failed restart without leaving listening state stuck; reduced-motion users see static rays.
- Added five deterministic voice tests and desktop, narrow mobile and landscape browser viewport checks; bumped the app-shell cache to v85, leaving the combined data caching and pipelines unchanged.

Verification: GitHub Actions run 51984274874 passed all 23 Node regressions and real Chromium viewport checks at 1440×900, 390×844, 320×568 and 844×390 with simulated speech. Published coursefinder2.pages.dev browser inspection confirmed the overlay is hidden by default, seven rays, 3s animation duration and 5,683 visible programmes at 1363×936. Real microphone/physical-device verification remains pending. Original production was not modified.


### 26 Dec 2026 — Orange clusters, programme detail card and Kailash source consistency
Restored the original #ffd54f → #ff9f43 orange gradient on all cluster sizes; regular popup uses a clear date/time panel, aligned details, highlighted contribution and preserved rounded registration/contact/share actions. Empty-result recommendations now stay local or nearby; no country-wide or clear-all buttons, and no suggestion heading when there is no suitable alternative. Kailash remains Linktree-only: audited 23 regular entries at the verified VVKI venue, including 17 exact cross-feed event IDs and six not on Linktree. All 19 approved Linktree programmes retained; regular entries at that campus removed from presentation only, including the six unlisted batches. Exact ID match preserves full teacher names from the corresponding regular event. Genuine nearby town programmes are not suppressed. Snapshot public count 5,660 (previously 5,683); Bawa March programme appears once at the campus. Local 22 regression tests pass; browser CI extends existing viewport checks. No changes to fetch, Mac refresh, combined JSON, or original production.

Live verification: coursefinder2.pages.dev displayed 5,660 programmes and Bawa search returned 8, with exactly one Dharamshala campus item (11–14 March, event 1070078). Randeep Wala opened the exact Rajkot K87865 card; all three buttons visible and content fit without scrolling on desktop. Unknown query showed no nationwide alternatives. Fixed a missing empty-results hint element caught during deployment and increased responsive regular popup height with a sticky action row. App shell cache v88; no data pipeline changes.


### Kailash Ashram supplemental batches — 26 Dec 2026
User approved including regular-feed programmes at the exact verified VVKI campus venue that are not yet listed on Linktree. Exact matching event IDs still prefer the Linktree record; regular teacher names enrich matches. Verified unmatched regular event IDs/HTTPS registration URLs are grouped at the registry campus coordinates and retain their own registration links. Accommodation links not independently verified point to the official Linktree rather than inventing direct links. Future Linktree matching automatically suppresses the supplemental copy. Snapshot: 19 Linktree + 6 additional May 2027 courses = 25 Kailash programmes; total 5,666; Bawa still 8 nationwide and one campus event. Tests cover replacement by a later Linktree entry, same-event deduplication, correct direct registration, no mutation and nearby local courses. 22 local Node tests passed. No fetch or data pipeline changes, original production untouched.
