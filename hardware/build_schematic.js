/*
 * Morse Wave Mini - Phase 3-A schematic builder
 * Target: JLCEDA Pro 4.1.126, lceda-pro invoke --code-file
 *
 * Safety contract:
 * - A non-target open project causes SAFE_ABORT before any write.
 * - openProject is used only for a newly created target project.
 * - An existing target must contain no PCB/Board and at most one empty,
 *   single-page schematic; non-empty electrical/text content causes SAFE_ABORT.
 * - No ordering, payment, Git, or deletion API is used.
 */

(async () => {
  'use strict';

  const SPEC = /* EMBEDDED_TRUTH_JSON_BEGIN */
{
  "schema": "morse-wave.schematic-truth.v1",
  "projectName": "morse-wave-mini",
  "units": "10 mil for JLCEDA schematic geometry",
  "sourceDocuments": [
    "docs/design_spec.md",
    "docs/bom_draft.csv",
    "docs/handoff/jlc_sch_api_ref.txt"
  ],
  "procurement": {
    "physicalComponentCount": 9,
    "uniqueLcscCount": 8,
    "testPointCount": 5,
    "testPointsExcludedFromBom": true
  },
  "safetyText": "NO BAT ON 3V3 (Remove CR1632 before connecting ST-Link 3.3V!)",
  "components": {
    "U1": {
      "Designator": "U1",
      "LCSC": "C5292059",
      "MPN": "PY32F002AF15P6TU",
      "Package": "TSSOP-20",
      "AddIntoBom": true,
      "zone": "MCU_CORE",
      "pinoutEvidence": "Phase 1 datasheet pin table verified",
      "pins": {
        "1": {"name": "VSS", "function": "GND"},
        "2": {"name": "PA13-SWDIO", "function": "SWDIO"},
        "3": {"name": "PA14-SWCLK", "function": "SWCLK"},
        "4": {"name": "PB3", "function": "NO_CONNECT"},
        "5": {"name": "PB6/PF4-BOOT0", "function": "NO_CONNECT"},
        "6": {"name": "PA6", "function": "NO_CONNECT"},
        "7": {"name": "PA5", "function": "NO_CONNECT"},
        "8": {"name": "PF0", "function": "NO_CONNECT"},
        "9": {"name": "PF1", "function": "NO_CONNECT"},
        "10": {"name": "PF2-NRST", "function": "NRST"},
        "11": {"name": "PA0", "function": "BZ_A"},
        "12": {"name": "PA1", "function": "BZ_B_MCU"},
        "13": {"name": "PA2", "function": "KEY"},
        "14": {"name": "PA3", "function": "LED_CTRL"},
        "15": {"name": "PA4", "function": "NO_CONNECT"},
        "16": {"name": "PA7", "function": "NO_CONNECT"},
        "17": {"name": "PB0", "function": "NO_CONNECT"},
        "18": {"name": "PB2", "function": "NO_CONNECT"},
        "19": {"name": "PB1", "function": "NO_CONNECT"},
        "20": {"name": "VCC", "function": "VCC"}
      }
    },
    "BZ1": {
      "Designator": "BZ1",
      "LCSC": "C391037",
      "MPN": "FUET-1230",
      "Package": "SMD,12x12mm",
      "AddIntoBom": true,
      "zone": "BTL_PIEZO",
      "pinoutEvidence": "Two-terminal passive piezo; no polarity claimed",
      "pins": {
        "1": {"name": "BZ_A", "function": "BZ_A"},
        "2": {"name": "BZ_B", "function": "BZ_B"}
      }
    },
    "BT1": {
      "Designator": "BT1",
      "LCSC": "C2902337",
      "MPN": "MY-1632-03",
      "Package": "CR1632 Holder",
      "AddIntoBom": true,
      "zone": "POWER_BATTERY",
      "pinoutEvidence": "Expected library numbering 1=positive, 2=negative; runtime pinName polarity check is mandatory",
      "pins": {
        "1": {"name": "BAT_POS", "function": "VCC", "acceptedPinNames": ["+", "POS", "P", "BAT+", "VCC", "TERMINAL+"]},
        "2": {"name": "BAT_NEG", "function": "GND", "acceptedPinNames": ["-", "NEG", "N", "BAT-", "VSS", "TERMINAL-"]}
      }
    },
    "SW1": {
      "Designator": "SW1",
      "LCSC": "C2681476",
      "MPN": "TS3425BA",
      "Package": "SMD-4P,4.2x3.2mm",
      "AddIntoBom": true,
      "zone": "KEY_LED",
      "pinoutEvidence": "Manufacturer drawing: pins 1-2 common, pins 3-4 common; press joins the two sides",
      "internalGroups": [["1", "2"], ["3", "4"]],
      "pins": {
        "1": {"name": "KEY_A1", "function": "KEY"},
        "2": {"name": "KEY_A2", "function": "KEY"},
        "3": {"name": "KEY_B1", "function": "GND"},
        "4": {"name": "KEY_B2", "function": "GND"}
      }
    },
    "D1": {
      "Designator": "D1",
      "LCSC": "C2296",
      "MPN": "KT-0805Y",
      "Package": "0805",
      "AddIntoBom": true,
      "zone": "KEY_LED",
      "pinoutEvidence": "Expected library numbering 1=anode, 2=cathode; runtime pinName polarity check is mandatory",
      "pins": {
        "1": {"name": "A", "function": "LED_A", "acceptedPinNames": ["A", "ANODE", "+", "LED_A"]},
        "2": {"name": "K", "function": "GND", "acceptedPinNames": ["K", "C", "CATHODE", "-", "LED_K"]}
      }
    },
    "R1": {
      "Designator": "R1",
      "LCSC": "C17710",
      "MPN": "0805W8F4700T5E",
      "Package": "0805",
      "AddIntoBom": true,
      "zone": "KEY_LED",
      "pins": {
        "1": {"name": "LED_CTRL", "function": "LED_CTRL"},
        "2": {"name": "LED_A", "function": "LED_A"}
      }
    },
    "R2": {
      "Designator": "R2",
      "LCSC": "C17710",
      "MPN": "0805W8F4700T5E",
      "Package": "0805",
      "AddIntoBom": true,
      "zone": "BTL_PIEZO",
      "pins": {
        "1": {"name": "BZ_B_MCU", "function": "BZ_B_MCU"},
        "2": {"name": "BZ_B", "function": "BZ_B"}
      }
    },
    "C1": {
      "Designator": "C1",
      "LCSC": "C49678",
      "MPN": "CC0805KRX7R9BB104",
      "Package": "0805",
      "AddIntoBom": true,
      "zone": "POWER_BATTERY",
      "pins": {
        "1": {"name": "VCC", "function": "VCC"},
        "2": {"name": "GND", "function": "GND"}
      }
    },
    "C2": {
      "Designator": "C2",
      "LCSC": "C15850",
      "MPN": "CL21A106KAYNNNE",
      "Package": "0805",
      "AddIntoBom": true,
      "zone": "POWER_BATTERY",
      "pins": {
        "1": {"name": "VCC", "function": "VCC"},
        "2": {"name": "GND", "function": "GND"}
      }
    },
    "TP1": {
      "Designator": "TP1",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {"1": {"name": "VCC", "function": "VCC"}}
    },
    "TP2": {
      "Designator": "TP2",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {"1": {"name": "GND", "function": "GND"}}
    },
    "TP3": {
      "Designator": "TP3",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {"1": {"name": "SWDIO", "function": "SWDIO"}}
    },
    "TP4": {
      "Designator": "TP4",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {"1": {"name": "SWCLK", "function": "SWCLK"}}
    },
    "TP5": {
      "Designator": "TP5",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {"1": {"name": "NRST", "function": "NRST"}}
    }
  },
  "networks": {
    "VCC": ["BT1.1", "C1.1", "C2.1", "U1.20", "TP1.1"],
    "GND": ["BT1.2", "C1.2", "C2.2", "U1.1", "SW1.3", "SW1.4", "D1.2", "TP2.1"],
    "BZ_A": ["U1.11", "BZ1.1"],
    "BZ_B_MCU": ["U1.12", "R2.1"],
    "BZ_B": ["R2.2", "BZ1.2"],
    "KEY": ["U1.13", "SW1.1", "SW1.2"],
    "LED_CTRL": ["U1.14", "R1.1"],
    "LED_A": ["R1.2", "D1.1"],
    "SWDIO": ["U1.2", "TP3.1"],
    "SWCLK": ["U1.3", "TP4.1"],
    "NRST": ["U1.10", "TP5.1"]
  },
  "noConnect": [
    "U1.4", "U1.5", "U1.6", "U1.7", "U1.8", "U1.9",
    "U1.15", "U1.16", "U1.17", "U1.18", "U1.19"
  ],
  "runtimeRules": {
    "readPinGeometryAfterPlacement": true,
    "rejectMissingOrExtraLibraryPins": true,
    "rejectAmbiguousBatteryOrLedPolarity": true,
    "rejectNonTargetOpenProject": true,
    "rejectNonEmptyTargetSchematic": true,
    "requireSourceResultOk": true,
    "waitForPersistReady": true,
    "waitForAllDocsConsistent": true
  }
}
  /* EMBEDDED_TRUTH_JSON_END */;

  const TARGET = SPEC.projectName;
  const ZONE_ORDER = ['POWER_BATTERY', 'MCU_CORE', 'BTL_PIEZO', 'KEY_LED', 'SWD_DEBUG'];
  const ZONE_TITLES = {
    POWER_BATTERY: '1  POWER / CR1632 / DECOUPLING',
    MCU_CORE: '2  MCU CORE / PY32F002A',
    BTL_PIEZO: '3  BTL PIEZO SOUND',
    KEY_LED: '4  LONG-PRESS KEY / MICRO LED',
    SWD_DEBUG: '5  SWD TEST PADS / SAFETY'
  };
  const LEAD_LENGTH = 50;

  function safeAbort(message) {
    throw new Error(`SAFE_ABORT: ${message}`);
  }

  function sourceOk(callName, result) {
    if (!result || result.ok !== true) {
      const detail = result && result.error !== undefined
        ? JSON.stringify(result.error)
        : JSON.stringify(result);
      throw new Error(`${callName} failed: ${detail}`);
    }
    return result.value;
  }

  function normalizePinName(value) {
    return String(value ?? '').toUpperCase().replace(/[\s_]/g, '');
  }

  function validateBBox(bbox, label) {
    const keys = ['minX', 'minY', 'maxX', 'maxY'];
    if (!bbox || keys.some((key) => typeof bbox[key] !== 'number' || !Number.isFinite(bbox[key]))) {
      throw new Error(`${label}: invalid or missing fullBBox/bodyBBox`);
    }
    if (bbox.maxX < bbox.minX || bbox.maxY < bbox.minY) {
      throw new Error(`${label}: inverted bounding box ${JSON.stringify(bbox)}`);
    }
  }

  function deviceIdentity(device) {
    if (!device || typeof device.name !== 'string' || typeof device.libraryUuid !== 'string'
        || !device.symbol || typeof device.symbol.uuid !== 'string') {
      return null;
    }
    return `${device.libraryUuid}|${device.name}|${device.symbol.libraryUuid}|${device.symbol.uuid}`;
  }

  function collectDevices(root) {
    const found = new Map();
    const visited = new WeakSet();
    function walk(value, path) {
      if (!value || typeof value !== 'object' || visited.has(value)) return;
      visited.add(value);
      const identity = deviceIdentity(value);
      if (identity && !found.has(identity)) found.set(identity, { device: value, path });
      if (Array.isArray(value)) {
        value.forEach((item, index) => walk(item, `${path}[${index}]`));
      } else {
        for (const [key, item] of Object.entries(value)) walk(item, `${path}.${key}`);
      }
    }
    walk(root, '$');
    return [...found.values()];
  }

  async function resolveMainDevice(lcsc) {
    // One documented string C-number per call avoids assuming an undocumented delimiter.
    const raw = await eda.lib_Device.getByLcscIds(lcsc, undefined, false);
    const candidates = collectDevices(raw);
    if (candidates.length !== 1) {
      throw new Error(`LIB_Device.getByLcscIds(${lcsc}) produced ${candidates.length} unique device summaries; `
        + `expected exactly 1. Candidates=${JSON.stringify(candidates.map((c) => ({ path: c.path, name: c.device.name, libraryUuid: c.device.libraryUuid })))}`);
    }
    return candidates[0].device;
  }

  async function resolveTestPointDevice() {
    let candidates;
    try {
      candidates = await eda.lib_Device.search('TestPoint', undefined, undefined, 2, 50, 1);
    } catch (error) {
      throw new Error(`LIB_Device.search(TestPoint) failed; wait for library initialization and rerun in the isolated target session: ${error.message || error}`);
    }
    if (!Array.isArray(candidates)) {
      throw new Error(`LIB_Device.search(TestPoint) returned ${typeof candidates}, expected ILIB_DeviceSearchItem[]`);
    }
    const rejected = [];
    for (let index = 0; index < candidates.length; index += 1) {
      const device = candidates[index];
      const path = `LIB_Device.search(TestPoint)[${index}]`;
      if (!deviceIdentity(device)) {
        rejected.push({ path, reason: 'missing name/libraryUuid/symbol.uuid' });
        continue;
      }
      if (!device.footprint || !device.footprint.uuid || !device.footprint.name) {
        rejected.push({ path, name: device.name, reason: 'no bound footprint' });
        continue;
      }
      let geometry;
      try {
        geometry = await eda.lib_Symbol.getGeometry(device.symbol.uuid, device.symbol.libraryUuid, undefined);
      } catch (error) {
        rejected.push({ path, name: device.name, reason: `symbol geometry error: ${error.message || error}` });
        continue;
      }
      if (!geometry || !Array.isArray(geometry.pins) || geometry.pins.length !== 1
          || String(geometry.pins[0].pinNumber) !== '1') {
        rejected.push({ path, name: device.name, reason: 'symbol is not exactly one pin numbered 1' });
        continue;
      }
      validateBBox(geometry.fullBBox, `${path}.fullBBox`);
      return {
        device,
        geometry,
        selectionEvidence: {
          searchPath: path,
          returnedName: device.name,
          libraryUuid: device.libraryUuid,
          symbolUuid: device.symbol.uuid,
          symbolLibraryUuid: device.symbol.libraryUuid,
          footprintName: device.footprint.name,
          footprintUuid: device.footprint.uuid,
          rejectedCandidateCount: rejected.length,
          rejectedCandidates: rejected.slice(0, 20)
        }
      };
    }
    throw new Error(`No usable 1-pin TestPoint with pinNumber=1 and a bound footprint was found. `
      + `Do not substitute an unverified symbol. Rejections=${JSON.stringify(rejected.slice(0, 30))}`);
  }

  function pinMapAndCheck(designator, pins, sourceLabel) {
    if (!Array.isArray(pins)) throw new Error(`${sourceLabel}: expected a pin geometry array`);
    const expectedNumbers = Object.keys(SPEC.components[designator].pins).map(String).sort();
    const actualNumbers = pins.map((pin) => String(pin.pinNumber)).sort();
    const map = new Map();
    for (let index = 0; index < pins.length; index += 1) {
      const pin = pins[index];
      const number = String(pin.pinNumber);
      if (map.has(number)) throw new Error(`${sourceLabel}: duplicate pinNumber ${number}`);
      map.set(number, pin);
    }
    if (JSON.stringify(actualNumbers) !== JSON.stringify(expectedNumbers)) {
      throw new Error(`${sourceLabel}: pinNumber set mismatch; expected=${JSON.stringify(expectedNumbers)} actual=${JSON.stringify(actualNumbers)}`);
    }
    return map;
  }

  let batteryPlatesVerified = false;
  function verifyCriticalPinNames(designator, map, sourceLabel) {
    for (const [number, pinSpec] of Object.entries(SPEC.components[designator].pins)) {
      const actualName = map.get(number).pinName;
      if (Array.isArray(pinSpec.acceptedPinNames)) {
        const accepted = pinSpec.acceptedPinNames.map(normalizePinName);
        if (designator === 'BT1' && batteryPlatesVerified) accepted.push(number);
        if (!actualName || !accepted.includes(normalizePinName(actualName))) {
          throw new Error(`${sourceLabel}: ambiguous/contradictory polarity or missing pinName at ${designator}.${number}; `
            + `actual=${JSON.stringify(actualName)} accepted=${JSON.stringify(pinSpec.acceptedPinNames)}. Fail-closed; no pin swap was made.`);
        }
      }
      if (designator === 'U1' && pinSpec.function !== 'NO_CONNECT'
          && normalizePinName(actualName) !== normalizePinName(pinSpec.name)
          && !((number === '2' && actualName === 'PA13-SWD') ||
               (number === '3' && actualName === 'PA14-SWC'))) {
        throw new Error(`${sourceLabel}: critical MCU pinName mismatch at U1.${number}; `
          + `expected=${JSON.stringify(pinSpec.name)} actual=${JSON.stringify(actualName)}`);
      }
    }
  }

  async function getLibraryGeometry(designator, device) {
    const geometry = await eda.lib_Symbol.getGeometry(device.symbol.uuid, device.symbol.libraryUuid, undefined);
    if (!geometry) throw new Error(`${designator}: LIB_Symbol.getGeometry returned undefined`);
    validateBBox(geometry.fullBBox, `${designator}.fullBBox`);
    validateBBox(geometry.bodyBBox, `${designator}.bodyBBox`);
    const map = pinMapAndCheck(designator, geometry.pins, `${designator} library symbol`);
    if (designator === 'BT1' && device.symbol.uuid === 'c897a5a513b6486ba0f234bc6addbafb') {
      const raw = await eda.lib_Symbol.getDocumentSource(device.symbol.uuid, device.symbol.libraryUuid);
      const plates = raw.split('\n').filter(line => line.includes('"points"'))
        .map(line => JSON.parse(line.split('||')[1].trim().slice(0,-1)).points.map(p => [p.x,p.y]));
      // Pin 1 touches the long positive plate, pin 2 the short negative plate.
      const a = map.get('1'), b = map.get('2');
      batteryPlatesVerified = a.x === -20 && b.x === 19 && a.y === 0 && b.y === 0 &&
        a.length === 15 && b.length === 15 && a.side === 'left' && b.side === 'right' &&
        JSON.stringify(plates) === '[[[-5,-9],[-5,7]],[[-2,-5],[-2,4]],[[1,-9],[1,7]],[[4,-5],[4,4]]]';
    }
    verifyCriticalPinNames(designator, map, `${designator} library symbol`);
    return geometry;
  }

  function makeLayout(records) {
    const positions = new Map();
    const zoneBoxes = [];
    let zoneX = 200;
    const startY = 1400;
    for (const zone of ZONE_ORDER) {
      const members = records.filter((record) => record.spec.zone === zone);
      if (!members.length) throw new Error(`Layout zone ${zone} has no components`);
      const width = Math.max(...members.map((record) => record.geometry.fullBBox.maxX - record.geometry.fullBBox.minX));
      const zoneWidth = width + 420;
      let cursorY = startY;
      for (const record of members) {
        const bbox = record.geometry.fullBBox;
        const x = zoneX + 210 - bbox.minX;
        const y = cursorY - bbox.maxY;
        positions.set(record.designator, { x, y });
        cursorY -= (bbox.maxY - bbox.minY) + 150;
      }
      zoneBoxes.push({ zone, title: ZONE_TITLES[zone], x: zoneX, y: startY + 100, width: zoneWidth, bottomY: cursorY });
      zoneX += zoneWidth + 180;
    }
    return { positions, zoneBoxes, rightX: zoneX };
  }

  function outwardEndpoint(pin, designator, number) {
    const side = String(pin.side);
    const bbox = pin.bodyBBox;
    validateBBox(bbox, `${designator}.${number}.bodyBBox`);
    if (typeof pin.x !== 'number' || typeof pin.y !== 'number') {
      throw new Error(`${designator}.${number}: invalid pin connection coordinate`);
    }
    const centerX = (bbox.minX + bbox.maxX) / 2;
    if (side === 'left' || side === 'right') {
      if (pin.x > bbox.minX && pin.x < bbox.maxX) {
        throw new Error(`${designator}.${number}: connected pin starts inside bodyBBox; refuse to route through the body`);
      }
      const expectedSign = side === 'left' ? -1 : 1;
      const actualSign = pin.x < centerX ? -1 : (pin.x > centerX ? 1 : 0);
      if (actualSign !== expectedSign) {
        throw new Error(`${designator}.${number}: pin side=${side} contradicts bodyBBox/pin coordinate`);
      }
      const edgeX = expectedSign < 0 ? Math.min(pin.x, bbox.minX) : Math.max(pin.x, bbox.maxX);
      return { x: edgeX + expectedSign * LEAD_LENGTH, y: pin.y, rotation: 0 };
    }
    if (side === 'top' || side === 'bottom') {
      if (pin.y > bbox.minY && pin.y < bbox.maxY) {
        throw new Error(`${designator}.${number}: connected pin starts inside bodyBBox; refuse to route through the body`);
      }
      // The API converts Y between canvas and Source. Derive the outward sign from
      // the actual pin/body coordinates rather than assuming which Source Y way is up.
      const nearestEdgeSign = Math.abs(pin.y - bbox.minY) <= Math.abs(pin.y - bbox.maxY) ? -1 : 1;
      const edgeY = nearestEdgeSign < 0 ? Math.min(pin.y, bbox.minY) : Math.max(pin.y, bbox.maxY);
      return { x: pin.x, y: edgeY + nearestEdgeSign * LEAD_LENGTH, rotation: 90 };
    }
    throw new Error(`${designator}.${number}: unsupported pin side=${side}; refuse to guess a connected lead direction`);
  }

  async function fileToBase64(file, label) {
    if (!file || typeof file.arrayBuffer !== 'function') {
      throw new Error(`${label}: expected a File with arrayBuffer(), got ${JSON.stringify(file)}`);
    }
    const bytes = new Uint8Array(await file.arrayBuffer());
    if (!bytes.length) throw new Error(`${label}: exported file is empty`);
    if (typeof btoa === 'function') {
      let binary = '';
      const chunkSize = 0x8000;
      for (let offset = 0; offset < bytes.length; offset += chunkSize) {
        binary += String.fromCharCode(...bytes.subarray(offset, Math.min(offset + chunkSize, bytes.length)));
      }
      return btoa(binary);
    }
    if (typeof Buffer !== 'undefined') return Buffer.from(bytes).toString('base64');
    throw new Error(`${label}: neither btoa nor Buffer is available for base64 encoding`);
  }

  // ---- Read-only safety precheck: this must remain before every project write. ----
  function isTargetProject(info) {
    if (!info) return false;
    const name = String(info.name || '');
    const friendly = String(info.friendlyName || '');
    return name === TARGET || friendly === TARGET || name.endsWith('/' + TARGET);
  }

  const currentBefore = await eda.dmt_Project.getCurrentProjectInfo();
  if (currentBefore && !isTargetProject(currentBefore)) {
    safeAbort(`another project is open (${currentBefore.friendlyName}/${currentBefore.name}, uuid=${currentBefore.uuid}); `
      + 'no project was created, opened, or modified');
  }

  const requestedUuid = (typeof __CLI__ !== 'undefined' && __CLI__ && __CLI__.args && __CLI__.args.projectUuid)
    ? String(__CLI__.args.projectUuid)
    : null;

  let projectUuid;
  let createdProject = false;
  if (!currentBefore) {
    if (!requestedUuid) {
      projectUuid = await eda.dmt_Project.createProject(
        TARGET,
        TARGET,
        undefined,
        undefined,
        'Morse Wave Mini Phase 3-A isolated schematic build; no ordering APIs'
      );
      if (!projectUuid) throw new Error('DMT_Project.createProject returned undefined');
      createdProject = true;
    } else {
      projectUuid = requestedUuid;
    }
    // Safe only because the read-only precheck above proved there was no open project.
    if (!(await eda.dmt_Project.openProject(projectUuid))) {
      throw new Error(`DMT_Project.openProject(${projectUuid}) returned false`);
    }
  } else {
    projectUuid = currentBefore.uuid;
  }

  if (!(await eda.dmt_Project.waitForReady(projectUuid, 60000))) {
    throw new Error(`DMT_Project.waitForReady(${projectUuid}) timed out or target is not current`);
  }
  const currentTarget = await eda.dmt_Project.getCurrentProjectInfo();
  if (!currentTarget || currentTarget.uuid !== projectUuid || !isTargetProject(currentTarget)) {
    safeAbort(`target project identity could not be reconfirmed: ${JSON.stringify(currentTarget)}`);
  }

  // JLCEDA Pro 4.1.126 automatically scaffolds default Board1 + PCB1 + Schematic1 on createProject.
  // Allow <= 1 default Board/PCB scaffold in the isolated target project while strictly requiring Schematic1 to be empty.
  const existingPcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  const existingBoards = await eda.dmt_Board.getAllBoardsInfo();
  if ((existingPcbs && existingPcbs.length > 1) || (existingBoards && existingBoards.length > 1)) {
    safeAbort(`target has unexpected multiple PCBs/Boards: pcbs=${existingPcbs ? existingPcbs.length : 0}, boards=${existingBoards ? existingBoards.length : 0}`);
  }

  let schematics = await eda.dmt_Schematic.getAllSchematicsInfo();
  if (!Array.isArray(schematics)) throw new Error('DMT_Schematic.getAllSchematicsInfo did not return an array');
  if (schematics.length > 1) safeAbort(`target has ${schematics.length} schematics; expected at most one`);

  let schematicInfo;
  if (schematics.length === 0) {
    const schematicUuid = await eda.dmt_Schematic.createSchematic();
    if (!schematicUuid) throw new Error('DMT_Schematic.createSchematic returned undefined');
    if (!(await eda.dmt_Project.waitForReady(projectUuid, 60000))) {
      throw new Error('project tree did not become ready after createSchematic');
    }
    schematicInfo = await eda.dmt_Schematic.getSchematicInfo(schematicUuid);
  } else {
    schematicInfo = await eda.dmt_Schematic.getSchematicInfo(schematics[0].uuid);
  }
  if (!schematicInfo || !Array.isArray(schematicInfo.page) || schematicInfo.page.length !== 1) {
    safeAbort(`target schematic must have exactly one page; got ${JSON.stringify(schematicInfo)}`);
  }
  const page = schematicInfo.page[0];
  const identity = {
    projectId: projectUuid,
    schematicName: schematicInfo.name,
    pageName: page.name
  };

  const tabId = await eda.dmt_EditorControl.openDocument(page.uuid);
  if (!tabId) throw new Error(`DMT_EditorControl.openDocument(${page.uuid}) failed`);
  if (!(await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000))) {
    throw new Error(`DMT_EditorControl.waitForDocumentReady(${tabId}) timed out`);
  }

  const existingContent = {
    components: await eda.sch_PrimitiveComponent.getAllPrimitiveId(undefined, false),
    wires: await eda.sch_PrimitiveWire.getAllPrimitiveId(),
    texts: await eda.sch_PrimitiveText.getAllPrimitiveId(),
    attributes: await eda.sch_PrimitiveAttribute.getAllPrimitiveId()
  };
  // The editor counts its built-in A4 sheet and title block as primitives.
  if (existingContent.components?.length === 1 && existingContent.attributes?.length === 32) {
    const [frame] = JSON.parse(JSON.stringify(await eda.sch_PrimitiveComponent.getAll(undefined, false)));
    const attrs = await eda.sch_PrimitiveAttribute.getAll();
    if (frame?.componentType === 'sheet' && frame.symbol?.name === 'Drawing-Symbol_A4' &&
        frame.symbol.uuid === '422a42b000ec6238' && frame.primitiveId === existingContent.components[0] &&
        attrs.length === 32 && attrs.every(a => a.getState_ParentPrimitiveId() === frame.primitiveId &&
          existingContent.attributes.includes(a.getState_PrimitiveId()))) {
      existingContent.components = [];
      existingContent.attributes = [];
    }
  }
  const nonEmpty = Object.fromEntries(Object.entries(existingContent)
    .map(([key, ids]) => [key, Array.isArray(ids) ? ids.length : 'unknown']));
  if (Object.values(nonEmpty).some((count) => count !== 0)) {
    safeAbort(`target page is not empty or could not be proven empty: ${JSON.stringify(nonEmpty)}`);
  }

  // ---- Resolve all real library devices and geometry before placing anything. ----
  const records = [];
  const deviceCache = new Map();
  let testPointSelection = null;
  for (const [designator, componentSpec] of Object.entries(SPEC.components)) {
    let device;
    let geometry;
    if (componentSpec.LCSC) {
      if (!deviceCache.has(componentSpec.LCSC)) {
        deviceCache.set(componentSpec.LCSC, await resolveMainDevice(componentSpec.LCSC));
      }
      device = deviceCache.get(componentSpec.LCSC);
      geometry = await getLibraryGeometry(designator, device);
    } else {
      if (!testPointSelection) testPointSelection = await resolveTestPointDevice();
      device = testPointSelection.device;
      geometry = testPointSelection.geometry;
      const map = pinMapAndCheck(designator, geometry.pins, `${designator} selected TestPoint`);
      verifyCriticalPinNames(designator, map, `${designator} selected TestPoint`);
    }
    records.push({ designator, spec: componentSpec, device, geometry });
  }

  const layout = makeLayout(records);
  const placed = [];
  const actualPinMaps = new Map();

  // ---- Place, then read actual Source pin geometry; never use guessed pin locations. ----
  for (const record of records) {
    const { designator, spec, device } = record;
    const position = layout.positions.get(designator);
    const properties = {
      'Add into BOM': spec.AddIntoBom ? 'yes' : 'no',
      'MPN': spec.LCSC ? spec.MPN : device.name,
      'Package': spec.LCSC ? spec.Package : device.footprint.name
    };
    if (spec.LCSC) properties.LCSC = spec.LCSC;
    const addResult = sourceOk(
      `SCH_SourcePrimitiveComponent.add(${designator})`,
      await eda.sch_SourcePrimitiveComponent.add({
        ...identity,
        libraryUuid: device.libraryUuid,
        name: device.name,
        x: position.x,
        y: position.y,
        designator,
        rotation: 0,
        mirror: false,
        properties
      })
    );
    if (!addResult || !addResult.primitiveId || addResult.designator !== designator) {
      throw new Error(`${designator}: unexpected add result ${JSON.stringify(addResult)}`);
    }
    const pins = sourceOk(
      `SCH_SourcePin.getGeometry(${designator})`,
      await eda.sch_SourcePin.getGeometry({ ...identity, primitiveId: addResult.primitiveId })
    );
    const map = pinMapAndCheck(designator, pins, `${designator} placed Source geometry`);
    verifyCriticalPinNames(designator, map, `${designator} placed Source geometry`);
    actualPinMaps.set(designator, map);
    placed.push({
      designator,
      primitiveId: addResult.primitiveId,
      LCSC: spec.LCSC,
      MPN: spec.LCSC ? spec.MPN : device.name,
      AddIntoBom: spec.AddIntoBom,
      libraryDeviceName: device.name,
      libraryUuid: device.libraryUuid,
      symbolUuid: device.symbol.uuid,
      anchor: position,
      pins: pins.map((pin) => ({
        pinId: pin.pinId,
        pinNumber: String(pin.pinNumber),
        pinName: pin.pinName,
        x: pin.x,
        y: pin.y,
        side: pin.side,
        direction: pin.direction
      }))
    });
  }

  // ---- One short outward orthogonal lead and one same-net label per connected pin. ----
  const connectionResults = [];
  for (const [net, endpoints] of Object.entries(SPEC.networks)) {
    for (const endpoint of endpoints) {
      const match = /^([A-Z]+\d+)\.(\d+)$/.exec(endpoint);
      if (!match) throw new Error(`Invalid endpoint in truth specification: ${endpoint}`);
      const [, designator, number] = match;
      const placedRecord = placed.find((item) => item.designator === designator);
      const pin = actualPinMaps.get(designator).get(number);
      if (!placedRecord || !pin) throw new Error(`Missing placed pin for ${endpoint}`);
      const end = outwardEndpoint(pin, designator, number);
      const wireValue = sourceOk(
        `SCH_SourcePrimitiveWire.add(${endpoint},${net})`,
        await eda.sch_SourcePrimitiveWire.add({
          ...identity,
          line: [[pin.x, pin.y], [end.x, end.y]],
          net
        })
      );
      const labelValue = sourceOk(
        `SCH_SourcePrimitiveAttribute.addNetLabel(${endpoint},${net})`,
        await eda.sch_SourcePrimitiveAttribute.addNetLabel({
          ...identity,
          net,
          x: end.x,
          y: end.y,
          rotation: end.rotation,
          mirror: false
        })
      );
      connectionResults.push({ endpoint, net, from: [pin.x, pin.y], to: [end.x, end.y], wireValue, labelValue });
    }
  }

  const noConnectResults = [];
  for (const endpoint of SPEC.noConnect) {
    const [designator, number] = endpoint.split('.');
    const placedRecord = placed.find((item) => item.designator === designator);
    const pin = actualPinMaps.get(designator)?.get(number);
    if (!placedRecord || !pin || !pin.pinId) throw new Error(`Cannot mark NoConnect; missing ${endpoint}/pinId`);
    const value = sourceOk(
      `SCH_SourcePin.setNoConnect(${endpoint})`,
      await eda.sch_SourcePin.setNoConnect({
        ...identity,
        primitiveId: placedRecord.primitiveId,
        pinId: pin.pinId,
        noConnect: true
      })
    );
    noConnectResults.push({ endpoint, value });
  }

  const textResults = [];
  async function addText(text, x, y) {
    const value = sourceOk(
      `SCH_SourcePrimitiveText.add(${text})`,
      await eda.sch_SourcePrimitiveText.add({ ...identity, text, x, y, rotation: 0 })
    );
    textResults.push({ text, x, y, value });
  }
  await addText('MORSE WAVE MINI | PHASE 3-A | ALL NETS FROM FROZEN TRUTH SPEC', 200, 1580);
  for (const zone of layout.zoneBoxes) await addText(zone.title, zone.x, zone.y);
  const swdZone = layout.zoneBoxes.find((zone) => zone.zone === 'SWD_DEBUG');
  await addText(SPEC.safetyText, swdZone.x, swdZone.y - 50);
  await addText('TP1..TP5: Add into BOM = no; footprint target 1.2 x 1.5 mm is Phase 4 verification only.', swdZone.x, swdZone.y - 90);

  // ---- Independent persistence and canvas-consistency barriers. ----
  const persistResult = await eda.sch_SourceDocument.waitForPersistReady({
    projectId: projectUuid,
    docIds: [page.uuid],
    timeoutMs: 120000
  });
  sourceOk('SCH_SourceDocument.waitForPersistReady', persistResult);
  const consistentResult = await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
  if (!consistentResult || consistentResult.ok !== true) {
    throw new Error(`SCH_Document.waitForAllDocsConsistent failed: ${JSON.stringify(consistentResult)}`);
  }

  // ---- Real exports. This script returns evidence; it does not claim ERC/QA success. ----
  const erc = await eda.sch_Drc.check(true, false, true);
  if (!Array.isArray(erc)) throw new Error(`SCH_Drc.check(verbose) did not return an array: ${JSON.stringify(erc)}`);
  const netlist = await eda.sch_Netlist.getNetlist('JLCEDA');
  if (typeof netlist !== 'string' || !netlist.trim()) {
    throw new Error(`SCH_Netlist.getNetlist('JLCEDA') returned empty/non-string data`);
  }
  JSON.parse(netlist); // Fail here rather than returning an opaque invalid netlist.

  const bomFile = await eda.sch_ManufactureData.getBomFile(
    TARGET,
    'csv'
  );
  const pngFile = await eda.sch_ManufactureData.getPngFile(TARGET, { width: 2400, height: 1600 });
  if (!bomFile || !pngFile) throw new Error('BOM or PNG export returned undefined');

  return {
    schema: 'morse-wave.schematic-build-result.v1',
    projectName: TARGET,
    projectUuid,
    createdProject,
    schematicUuid: schematicInfo.uuid,
    schematicName: schematicInfo.name,
    pageUuid: page.uuid,
    pageName: page.name,
    sourceIdentity: identity,
    precheck: {
      currentProjectBefore: currentBefore
        ? { uuid: currentBefore.uuid, name: currentBefore.name, friendlyName: currentBefore.friendlyName }
        : null,
      existingContentCounts: nonEmpty,
      nonTargetProjectRejected: true,
      nonEmptyTargetRejected: true
    },
    testPointSelection,
    layout: { zoneBoxes: layout.zoneBoxes, units: SPEC.units, leadLength: LEAD_LENGTH },
    components: placed,
    connections: connectionResults,
    noConnect: noConnectResults,
    texts: textResults,
    persistResult,
    consistentResult,
    erc,
    netlist,
    bomFileName: bomFile.name,
    bomCsvBase64: await fileToBase64(bomFile, 'BOM CSV'),
    pngFileName: pngFile.name,
    pngBase64: await fileToBase64(pngFile, 'Schematic PNG'),
    note: 'Real build evidence only. Run hardware/run_schematic_verify.py --result <this JSON> for independent gating.'
  };
})();
