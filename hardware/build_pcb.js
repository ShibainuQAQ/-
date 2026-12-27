/*
 * Morse Wave Mini - Phase 4-A PCB builder, JLCEDA Pro 4.1.126.
 * Run later with lceda-pro invoke --code-file; this file itself has no side effect
 * until invoked inside EDA. Coordinates below are mm; EDA PCB coordinates are mil.
 * SAFETY: only the fixed target project/PCB1 is eligible. A foreign open project,
 * a non-empty target PCB, ambiguous pads, unsafe geometry, or failed import aborts.
 * No ordering/payment, filesystem-dialog, external process, or Git API is used.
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
        "1": {
          "name": "VSS",
          "function": "GND"
        },
        "2": {
          "name": "PA13-SWDIO",
          "function": "SWDIO"
        },
        "3": {
          "name": "PA14-SWCLK",
          "function": "SWCLK"
        },
        "4": {
          "name": "PB3",
          "function": "NO_CONNECT"
        },
        "5": {
          "name": "PB6/PF4-BOOT0",
          "function": "NO_CONNECT"
        },
        "6": {
          "name": "PA6",
          "function": "NO_CONNECT"
        },
        "7": {
          "name": "PA5",
          "function": "NO_CONNECT"
        },
        "8": {
          "name": "PF0",
          "function": "NO_CONNECT"
        },
        "9": {
          "name": "PF1",
          "function": "NO_CONNECT"
        },
        "10": {
          "name": "PF2-NRST",
          "function": "NRST"
        },
        "11": {
          "name": "PA0",
          "function": "BZ_A"
        },
        "12": {
          "name": "PA1",
          "function": "BZ_B_MCU"
        },
        "13": {
          "name": "PA2",
          "function": "KEY"
        },
        "14": {
          "name": "PA3",
          "function": "LED_CTRL"
        },
        "15": {
          "name": "PA4",
          "function": "NO_CONNECT"
        },
        "16": {
          "name": "PA7",
          "function": "NO_CONNECT"
        },
        "17": {
          "name": "PB0",
          "function": "NO_CONNECT"
        },
        "18": {
          "name": "PB2",
          "function": "NO_CONNECT"
        },
        "19": {
          "name": "PB1",
          "function": "NO_CONNECT"
        },
        "20": {
          "name": "VCC",
          "function": "VCC"
        }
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
        "1": {
          "name": "BZ_A",
          "function": "BZ_A"
        },
        "2": {
          "name": "BZ_B",
          "function": "BZ_B"
        }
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
        "1": {
          "name": "BAT_POS",
          "function": "VCC",
          "acceptedPinNames": [
            "+",
            "POS",
            "P",
            "BAT+",
            "VCC",
            "TERMINAL+"
          ]
        },
        "2": {
          "name": "BAT_NEG",
          "function": "GND",
          "acceptedPinNames": [
            "-",
            "NEG",
            "N",
            "BAT-",
            "VSS",
            "TERMINAL-"
          ]
        }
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
      "internalGroups": [
        [
          "1",
          "2"
        ],
        [
          "3",
          "4"
        ]
      ],
      "pins": {
        "1": {
          "name": "KEY_A1",
          "function": "KEY"
        },
        "2": {
          "name": "KEY_A2",
          "function": "KEY"
        },
        "3": {
          "name": "KEY_B1",
          "function": "GND"
        },
        "4": {
          "name": "KEY_B2",
          "function": "GND"
        }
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
        "1": {
          "name": "A",
          "function": "LED_A",
          "acceptedPinNames": [
            "A",
            "ANODE",
            "+",
            "LED_A"
          ]
        },
        "2": {
          "name": "K",
          "function": "GND",
          "acceptedPinNames": [
            "K",
            "C",
            "CATHODE",
            "-",
            "LED_K"
          ]
        }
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
        "1": {
          "name": "LED_CTRL",
          "function": "LED_CTRL"
        },
        "2": {
          "name": "LED_A",
          "function": "LED_A"
        }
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
        "1": {
          "name": "BZ_B_MCU",
          "function": "BZ_B_MCU"
        },
        "2": {
          "name": "BZ_B",
          "function": "BZ_B"
        }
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
        "1": {
          "name": "VCC",
          "function": "VCC"
        },
        "2": {
          "name": "GND",
          "function": "GND"
        }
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
        "1": {
          "name": "VCC",
          "function": "VCC"
        },
        "2": {
          "name": "GND",
          "function": "GND"
        }
      }
    },
    "TP1": {
      "Designator": "TP1",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {
        "1": {
          "name": "VCC",
          "function": "VCC"
        }
      }
    },
    "TP2": {
      "Designator": "TP2",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {
        "1": {
          "name": "GND",
          "function": "GND"
        }
      }
    },
    "TP3": {
      "Designator": "TP3",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {
        "1": {
          "name": "SWDIO",
          "function": "SWDIO"
        }
      }
    },
    "TP4": {
      "Designator": "TP4",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {
        "1": {
          "name": "SWCLK",
          "function": "SWCLK"
        }
      }
    },
    "TP5": {
      "Designator": "TP5",
      "LCSC": null,
      "MPN": "1-pin TestPoint selected at runtime",
      "Package": "single-pad test point; 1.2x1.5mm target in Phase 4",
      "AddIntoBom": false,
      "zone": "SWD_DEBUG",
      "pins": {
        "1": {
          "name": "NRST",
          "function": "NRST"
        }
      }
    }
  },
  "networks": {
    "VCC": [
      "BT1.1",
      "C1.1",
      "C2.1",
      "U1.20",
      "TP1.1"
    ],
    "GND": [
      "BT1.2",
      "C1.2",
      "C2.2",
      "U1.1",
      "SW1.3",
      "SW1.4",
      "D1.2",
      "TP2.1"
    ],
    "BZ_A": [
      "U1.11",
      "BZ1.1"
    ],
    "BZ_B_MCU": [
      "U1.12",
      "R2.1"
    ],
    "BZ_B": [
      "R2.2",
      "BZ1.2"
    ],
    "KEY": [
      "U1.13",
      "SW1.1",
      "SW1.2"
    ],
    "LED_CTRL": [
      "U1.14",
      "R1.1"
    ],
    "LED_A": [
      "R1.2",
      "D1.1"
    ],
    "SWDIO": [
      "U1.2",
      "TP3.1"
    ],
    "SWCLK": [
      "U1.3",
      "TP4.1"
    ],
    "NRST": [
      "U1.10",
      "TP5.1"
    ]
  },
  "noConnect": [
    "U1.4",
    "U1.5",
    "U1.6",
    "U1.7",
    "U1.8",
    "U1.9",
    "U1.15",
    "U1.16",
    "U1.17",
    "U1.18",
    "U1.19"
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
  const BOARD = /* EMBEDDED_BOARD_JSON_BEGIN */
{
  "schema": "morse-wave.board-outline.v1",
  "units": "mm",
  "coordinate_system": "origin lower-left; +X right; +Y up",
  "width": 42,
  "height": 24,
  "corner_radius": 3,
  "closed": true,
  "outer_contour": [
    {
      "type": "line",
      "start": [
        3,
        0
      ],
      "end": [
        39,
        0
      ]
    },
    {
      "type": "arc",
      "center": [
        39,
        3
      ],
      "radius": 3,
      "start_angle_deg": 270,
      "end_angle_deg": 360
    },
    {
      "type": "line",
      "start": [
        42,
        3
      ],
      "end": [
        42,
        21
      ]
    },
    {
      "type": "arc",
      "center": [
        39,
        21
      ],
      "radius": 3,
      "start_angle_deg": 0,
      "end_angle_deg": 90
    },
    {
      "type": "line",
      "start": [
        39,
        24
      ],
      "end": [
        3,
        24
      ]
    },
    {
      "type": "arc",
      "center": [
        3,
        21
      ],
      "radius": 3,
      "start_angle_deg": 90,
      "end_angle_deg": 180
    },
    {
      "type": "line",
      "start": [
        0,
        21
      ],
      "end": [
        0,
        3
      ]
    },
    {
      "type": "arc",
      "center": [
        3,
        3
      ],
      "radius": 3,
      "start_angle_deg": 180,
      "end_angle_deg": 270
    }
  ],
  "npth_holes": [
    {
      "type": "circle",
      "center": [
        4.5,
        4.5
      ],
      "diameter": 3.2,
      "radius": 1.6,
      "plated": false
    }
  ],
  "phase4_layer_map": {
    "BOARD_OUTLINE": "board outline native lines/arcs",
    "NPTH_HOLES": "non-plated through-hole circle"
  }
}
  /* EMBEDDED_BOARD_JSON_END */;
  const ARTWORK = /* EMBEDDED_ARTWORK_JSON_BEGIN */
{
  "schema": "morse-wave.front-artwork.v1",
  "units": "mm",
  "coordinate_system": "origin lower-left; +X right; +Y up",
  "board_size": [
    42,
    24
  ],
  "layers": {
    "TOP_COPPER_DARKWAVE": [
      {
        "type": "polyline",
        "points": [
          [
            11.2,
            11.325
          ],
          [
            11.2,
            11.875
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            11.787234,
            11.201513
          ],
          [
            11.787234,
            11.998487
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            12.374468,
            10.059494
          ],
          [
            12.374468,
            13.140506
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            12.961702,
            8.77862
          ],
          [
            12.961702,
            14.42138
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            13.548936,
            8.202375
          ],
          [
            13.548936,
            14.997625
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            14.13617,
            8.532256
          ],
          [
            14.13617,
            14.667744
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            14.723404,
            9.655973
          ],
          [
            14.723404,
            13.544027
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            15.310638,
            10.996126
          ],
          [
            15.310638,
            12.203874
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            15.897872,
            11.297953
          ],
          [
            15.897872,
            11.902047
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            16.485106,
            10.583298
          ],
          [
            16.485106,
            12.616702
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            17.07234,
            9.505733
          ],
          [
            17.07234,
            13.694267
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            17.659574,
            8.901264
          ],
          [
            17.659574,
            14.298736
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            18.246809,
            8.973626
          ],
          [
            18.246809,
            14.226374
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            18.834043,
            9.746106
          ],
          [
            18.834043,
            13.453894
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            19.421277,
            10.858361
          ],
          [
            19.421277,
            12.341639
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            20.008511,
            11.322077
          ],
          [
            20.008511,
            11.877923
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            20.595745,
            11.325
          ],
          [
            20.595745,
            11.875
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            21.182979,
            11.101532
          ],
          [
            21.182979,
            12.098468
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            21.770213,
            9.966914
          ],
          [
            21.770213,
            13.233086
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            22.357447,
            8.801817
          ],
          [
            22.357447,
            14.398183
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            22.944681,
            8.1
          ],
          [
            22.944681,
            15.1
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            23.531915,
            8.1
          ],
          [
            23.531915,
            15.1
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            24.119149,
            8.149447
          ],
          [
            24.119149,
            15.050553
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            24.706383,
            9.045386
          ],
          [
            24.706383,
            14.154614
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            25.293617,
            10.27109
          ],
          [
            25.293617,
            12.92891
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            25.880851,
            11.22915
          ],
          [
            25.880851,
            11.97085
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            26.468085,
            11.260108
          ],
          [
            26.468085,
            11.939892
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            27.055319,
            10.348639
          ],
          [
            27.055319,
            12.851361
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            27.642553,
            9.330971
          ],
          [
            27.642553,
            13.869029
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            28.229787,
            9.243748
          ],
          [
            28.229787,
            13.956252
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            28.817021,
            10.12575
          ],
          [
            28.817021,
            13.07425
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            29.404255,
            11.184776
          ],
          [
            29.404255,
            12.015224
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            29.991489,
            11.325
          ],
          [
            29.991489,
            11.875
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            30.578723,
            11.274774
          ],
          [
            30.578723,
            11.925226
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            31.165957,
            10.450426
          ],
          [
            31.165957,
            12.749574
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            31.753191,
            9.256148
          ],
          [
            31.753191,
            13.943852
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            32.340426,
            8.402312
          ],
          [
            32.340426,
            14.797688
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            32.92766,
            8.1
          ],
          [
            32.92766,
            15.1
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            33.514894,
            8.323909
          ],
          [
            33.514894,
            14.876091
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            34.102128,
            9.128913
          ],
          [
            34.102128,
            14.071087
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            34.689362,
            10.313182
          ],
          [
            34.689362,
            12.886818
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            35.276596,
            11.240011
          ],
          [
            35.276596,
            11.959989
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            35.86383,
            11.226606
          ],
          [
            35.86383,
            11.973394
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            36.451064,
            10.006235
          ],
          [
            36.451064,
            13.193765
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            37.038298,
            9.014592
          ],
          [
            37.038298,
            14.185408
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            37.625532,
            9.723638
          ],
          [
            37.625532,
            13.476362
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            38.212766,
            11.092463
          ],
          [
            38.212766,
            12.107537
          ]
        ],
        "width": 0.25,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            38.8,
            11.325
          ],
          [
            38.8,
            11.875
          ]
        ],
        "width": 0.25,
        "closed": false
      }
    ],
    "TOP_SILK_MAINWAVE": [
      {
        "type": "polyline",
        "points": [
          [
            11.2,
            12.255
          ],
          [
            11.787234,
            12.378487
          ],
          [
            12.374468,
            13.520506
          ],
          [
            12.961702,
            14.80138
          ],
          [
            13.548936,
            15.377625
          ],
          [
            14.13617,
            15.047744
          ],
          [
            14.723404,
            13.924027
          ],
          [
            15.310638,
            12.583874
          ],
          [
            15.897872,
            12.282047
          ],
          [
            16.485106,
            12.996702
          ],
          [
            17.07234,
            14.074267
          ],
          [
            17.659574,
            14.678736
          ],
          [
            18.246809,
            14.606374
          ],
          [
            18.834043,
            13.833894
          ],
          [
            19.421277,
            12.721639
          ],
          [
            20.008511,
            12.257923
          ],
          [
            20.595745,
            12.255
          ],
          [
            21.182979,
            12.478468
          ],
          [
            21.770213,
            13.613086
          ],
          [
            22.357447,
            14.778183
          ],
          [
            22.944681,
            15.48
          ],
          [
            23.531915,
            15.48
          ],
          [
            24.119149,
            15.430553
          ],
          [
            24.706383,
            14.534614
          ],
          [
            25.293617,
            13.30891
          ],
          [
            25.880851,
            12.35085
          ],
          [
            26.468085,
            12.319892
          ],
          [
            27.055319,
            13.231361
          ],
          [
            27.642553,
            14.249029
          ],
          [
            28.229787,
            14.336252
          ],
          [
            28.817021,
            13.45425
          ],
          [
            29.404255,
            12.395224
          ],
          [
            29.991489,
            12.255
          ],
          [
            30.578723,
            12.305226
          ],
          [
            31.165957,
            13.129574
          ],
          [
            31.753191,
            14.323852
          ],
          [
            32.340426,
            15.177688
          ],
          [
            32.92766,
            15.48
          ],
          [
            33.514894,
            15.256091
          ],
          [
            34.102128,
            14.451087
          ],
          [
            34.689362,
            13.266818
          ],
          [
            35.276596,
            12.339989
          ],
          [
            35.86383,
            12.353394
          ],
          [
            36.451064,
            13.573765
          ],
          [
            37.038298,
            14.565408
          ],
          [
            37.625532,
            13.856362
          ],
          [
            38.212766,
            12.487537
          ],
          [
            38.8,
            12.255
          ]
        ],
        "width": 0.18,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            11.2,
            10.945
          ],
          [
            11.787234,
            10.821513
          ],
          [
            12.374468,
            9.679494
          ],
          [
            12.961702,
            8.39862
          ],
          [
            13.548936,
            7.822375
          ],
          [
            14.13617,
            8.152256
          ],
          [
            14.723404,
            9.275973
          ],
          [
            15.310638,
            10.616126
          ],
          [
            15.897872,
            10.917953
          ],
          [
            16.485106,
            10.203298
          ],
          [
            17.07234,
            9.125733
          ],
          [
            17.659574,
            8.521264
          ],
          [
            18.246809,
            8.593626
          ],
          [
            18.834043,
            9.366106
          ],
          [
            19.421277,
            10.478361
          ],
          [
            20.008511,
            10.942077
          ],
          [
            20.595745,
            10.945
          ],
          [
            21.182979,
            10.721532
          ],
          [
            21.770213,
            9.586914
          ],
          [
            22.357447,
            8.421817
          ],
          [
            22.944681,
            7.72
          ],
          [
            23.531915,
            7.72
          ],
          [
            24.119149,
            7.769447
          ],
          [
            24.706383,
            8.665386
          ],
          [
            25.293617,
            9.89109
          ],
          [
            25.880851,
            10.84915
          ],
          [
            26.468085,
            10.880108
          ],
          [
            27.055319,
            9.968639
          ],
          [
            27.642553,
            8.950971
          ],
          [
            28.229787,
            8.863748
          ],
          [
            28.817021,
            9.74575
          ],
          [
            29.404255,
            10.804776
          ],
          [
            29.991489,
            10.945
          ],
          [
            30.578723,
            10.894774
          ],
          [
            31.165957,
            10.070426
          ],
          [
            31.753191,
            8.876148
          ],
          [
            32.340426,
            8.022312
          ],
          [
            32.92766,
            7.72
          ],
          [
            33.514894,
            7.943909
          ],
          [
            34.102128,
            8.748913
          ],
          [
            34.689362,
            9.933182
          ],
          [
            35.276596,
            10.860011
          ],
          [
            35.86383,
            10.846606
          ],
          [
            36.451064,
            9.626235
          ],
          [
            37.038298,
            8.634592
          ],
          [
            37.625532,
            9.343638
          ],
          [
            38.212766,
            10.712463
          ],
          [
            38.8,
            10.945
          ]
        ],
        "width": 0.18,
        "closed": false
      },
      {
        "type": "text",
        "text": "MORSE WAVE",
        "position": [
          11.2,
          19
        ],
        "height": 1.2,
        "stroke_width": 0.18,
        "font": "monospace",
        "anchor": "lower-left"
      },
      {
        "type": "text",
        "text": "72 BPM / MINI",
        "position": [
          11.2,
          1.35
        ],
        "height": 1,
        "stroke_width": 0.18,
        "font": "monospace",
        "anchor": "lower-left"
      },
      {
        "type": "polyline",
        "points": [
          [
            11.2,
            4.45
          ],
          [
            12.02,
            4.45
          ]
        ],
        "width": 0.2,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            12.24,
            4.45
          ],
          [
            13.06,
            4.45
          ]
        ],
        "width": 0.2,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            13.64,
            4.45
          ],
          [
            13.92,
            4.45
          ]
        ],
        "width": 0.2,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            14.14,
            4.45
          ],
          [
            14.96,
            4.45
          ]
        ],
        "width": 0.2,
        "closed": false
      },
      {
        "type": "polyline",
        "points": [
          [
            15.18,
            4.45
          ],
          [
            16,
            4.45
          ]
        ],
        "width": 0.2,
        "closed": false
      }
    ],
    "ENIG_ACCENTS": [
      {
        "type": "polyline",
        "points": [
          [
            10,
            17.84
          ],
          [
            10.24,
            17.6
          ],
          [
            10,
            17.36
          ],
          [
            9.76,
            17.6
          ]
        ],
        "width": 0.2,
        "closed": true
      },
      {
        "type": "polyline",
        "points": [
          [
            39.5,
            17.84
          ],
          [
            39.74,
            17.6
          ],
          [
            39.5,
            17.36
          ],
          [
            39.26,
            17.6
          ]
        ],
        "width": 0.2,
        "closed": true
      },
      {
        "type": "polyline",
        "points": [
          [
            10,
            6.24
          ],
          [
            10.24,
            6
          ],
          [
            10,
            5.76
          ],
          [
            9.76,
            6
          ]
        ],
        "width": 0.2,
        "closed": true
      },
      {
        "type": "polyline",
        "points": [
          [
            39.5,
            6.24
          ],
          [
            39.74,
            6
          ],
          [
            39.5,
            5.76
          ],
          [
            39.26,
            6
          ]
        ],
        "width": 0.2,
        "closed": true
      }
    ]
  },
  "default_visible_layers": [
    "TOP_COPPER_DARKWAVE",
    "TOP_SILK_MAINWAVE"
  ],
  "enig_accents_default_visible": false,
  "audio": {
    "rms_window_ms": 25,
    "rms_hop_ms": 10,
    "rms_frames": 248,
    "resampled_bars": 48,
    "normalization_percentile": 95,
    "envelope_exponent": 0.72,
    "sample_rate_hz": 24000,
    "duration_s": 2.5,
    "normalized_envelope": [
      0,
      0.038291,
      0.392405,
      0.789575,
      0.968256,
      0.865967,
      0.517528,
      0.101976,
      0.008387,
      0.229985,
      0.564114,
      0.751546,
      0.729108,
      0.489579,
      0.144694,
      0.000906,
      0,
      0.069292,
      0.421112,
      0.782382,
      1,
      1,
      0.984668,
      0.706857,
      0.326794,
      0.029721,
      0.020122,
      0.302748,
      0.618303,
      0.64535,
      0.37186,
      0.04348,
      0,
      0.015574,
      0.271186,
      0.641505,
      0.90626,
      1,
      0.930571,
      0.680957,
      0.313742,
      0.026353,
      0.03051,
      0.40892,
      0.716406,
      0.496546,
      0.072105,
      0
    ],
    "source_wav": "demo_voice.wav"
  },
  "text_options": {
    "title": "MORSE WAVE",
    "subtitle": "72 BPM / MINI",
    "morse_text": "MW"
  }
}
  /* EMBEDDED_ARTWORK_JSON_END */;

  const TARGET = 'morse-wave-mini';
  const PROJECT_UUID = '870dbc7b710447098ba4cbff68b8d7ea';
  const SCHEMATIC_UUID = 'fb6c973f7632c091';
  const SCHEMATIC_PAGE_UUID = '74d0e5e4acaaa77b';
  const PCB_NAME = 'PCB1';
  const MIL_PER_MM = 1000 / 25.4;
  const GRID_MM = 0.20;
  const SIGNAL_WIDTH_MM = 0.20;
  const POWER_WIDTH_MM = 0.40;
  const CLEARANCE_MM = 0.20;
  const PREFERRED_CLEARANCE_MM = 0.20;
  const BOARD_COPPER_EDGE_MM = 0.50; // stronger than the 0.30 mm minimum
  const NPTH_RADIUS_MM = 1.60;
  const NPTH_COPPER_CLEAR_MM = 1.00;
  const NPTH_SIGNAL_CLEAR_MM = 1.50;
  const VIA_DIAMETER_MM = 0.60;
  const VIA_HOLE_MM = 0.30;
  const THERMAL_MM = 0.25;
  const TOP = 1, BOTTOM = 2, TOP_SILK = 3, BOTTOM_SILK = 4;
  const TOP_MASK = 5, BOARD_OUTLINE = 11, MULTI = 12;
  const PHYSICAL = ['BT1', 'BZ1', 'U1', 'SW1', 'D1', 'R1', 'R2', 'C1', 'C2'];
  const TESTPOINTS = ['TP1', 'TP2', 'TP3', 'TP4', 'TP5'];

  // Candidate envelopes are conservative Phase-2 mechanical budgets, not released
  // courtyards. Runtime pad geometry is checked separately; final bodies need GUI review.
  const LAYOUT = /* EMBEDDED_LAYOUT_JSON_BEGIN */
{
  "units": "mm",
  "fixed": {
    "BT1": {"x": 13.95, "y": 15.75, "rotation": 0, "rect": [2.2, 8.2, 25.7, 23.3]},
    "BZ1": {"x": 33.8, "y": 16.0, "rotation": 0, "rect": [27.8, 10.0, 39.8, 22.0]},
    "U1": {"x": 31.25, "y": 4.4, "rotation": 0, "rect": [28.0, 1.2, 34.5, 7.6]},
    "SW1": {"x": 38.0, "y": 3.0, "rotation": 0, "rect": [35.9, 1.4, 40.1, 4.6]},
    "D1": {"x": 37.4, "y": 5.825, "rotation": 0, "rect": [36.4, 5.2, 38.4, 6.45]},
    "R1": {"x": 10.0, "y": 1.825, "rotation": 0, "rect": [9.0, 1.2, 11.0, 2.45]}
  },
  "variables": {
    "C1": {"size": [2.0, 1.25], "candidates": [[25.8, 1.825], [25.8, 3.625], [25.8, 5.425]]},
    "C2": {"size": [2.0, 1.25], "candidates": [[25.8, 1.825], [25.8, 3.625], [25.8, 5.425], [10.0, 5.0]]},
    "R2": {"size": [2.0, 1.25], "candidates": [[25.8, 1.825], [25.8, 3.625], [25.8, 5.425], [13.0, 1.825]]}
  },
  "testPads": {
    "size": [1.2, 1.5],
    "items": [
      {"designator": "TP1", "label": "3V3", "net": "VCC", "x": 15.1, "y": 2.0},
      {"designator": "TP2", "label": "GND", "net": "GND", "x": 17.1, "y": 2.0},
      {"designator": "TP3", "label": "DIO", "net": "SWDIO", "x": 19.1, "y": 2.0},
      {"designator": "TP4", "label": "CLK", "net": "SWCLK", "x": 21.1, "y": 2.0},
      {"designator": "TP5", "label": "RST", "net": "NRST", "x": 23.1, "y": 2.0}
    ]
  },
  "backText": {
    "safety": {"text": "NO BAT ON 3V3", "x": 14.4, "y": 5.5, "height": 1.0, "width": 0.15, "align": 3},
    "swdY": 4.2,
    "customer": {"text": "JLCJLCJLCJLC", "x": 29.0, "y": 22.35, "height": 1.0, "width": 0.15, "align": 3}
  },
  "stitchingCandidates": [[1.2, 12.0], [6.0, 1.2], [21.0, 1.2], [26.5, 22.8], [40.8, 12.0], [26.5, 18.0], [1.2, 20.0], [40.8, 20.0]]
}
  /* EMBEDDED_LAYOUT_JSON_END */;

  const state = {
    schema: 'morse-wave.pcb-build-result.v1',
    ok: false,
    pass: false,
    releaseReady: false,
    constructionComplete: false,
    projectName: TARGET,
    projectUuid: PROJECT_UUID,
    pcbName: PCB_NAME,
    units: {input: 'mm', eda: 'mil', milPerMm: MIL_PER_MM},
    enableEnigAccents: false,
    stage: 'initialized',
    modifiedTarget: false,
    guiTakeover: [],
    errors: []
  };

  function safeAbort(message) { throw new Error(`SAFE_ABORT: ${message}`); }
  function fail(message) { throw new Error(message); }
  function mm(value) { return value * MIL_PER_MM; }
  function finite(value, label) {
    if (typeof value !== 'number' || !Number.isFinite(value)) fail(`${label}: non-finite number`);
    return value;
  }
  function near(a, b, tolerance = 0.002) { return Math.abs(a - b) <= tolerance; }
  function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }
  function point(x, y) { return {x: finite(x, 'x'), y: finite(y, 'y')}; }
  function normalizeNet(value) { return value === undefined || value === null ? '' : String(value).trim(); }
  function isTargetProject(info) {
    if (!info) return false;
    const name = String(info.name || '');
    return info.friendlyName === TARGET || name === TARGET || name.endsWith('/' + TARGET);
  }
  function addGui(id, action, coordinates = null) {
    if (!state.guiTakeover.some(item => item.id === id)) {
      state.guiTakeover.push({id, action, coordinatesMm: coordinates, status: 'UNRESOLVED', verified: false});
    }
  }
  function sourceError(label, error) {
    return `${label}: ${error && error.message ? error.message : JSON.stringify(error)}`;
  }

  function boardSdf(p) {
    const qx = Math.abs(p.x - 21) - 18;
    const qy = Math.abs(p.y - 12) - 9;
    return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - 3;
  }
  function pointSegmentDistance(p, a, b) {
    const dx = b.x - a.x, dy = b.y - a.y;
    const length2 = dx * dx + dy * dy;
    if (length2 === 0) return dist(p, a);
    const t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / length2));
    return Math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy);
  }
  function orientation(a, b, c) {
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
  }
  function segmentsIntersect(a, b, c, d) {
    const o1 = orientation(a, b, c), o2 = orientation(a, b, d);
    const o3 = orientation(c, d, a), o4 = orientation(c, d, b);
    if (((o1 > 1e-10 && o2 < -1e-10) || (o1 < -1e-10 && o2 > 1e-10)) &&
        ((o3 > 1e-10 && o4 < -1e-10) || (o3 < -1e-10 && o4 > 1e-10))) return true;
    return (Math.abs(o1) <= 1e-10 && pointSegmentDistance(c, a, b) <= 1e-10) ||
      (Math.abs(o2) <= 1e-10 && pointSegmentDistance(d, a, b) <= 1e-10) ||
      (Math.abs(o3) <= 1e-10 && pointSegmentDistance(a, c, d) <= 1e-10) ||
      (Math.abs(o4) <= 1e-10 && pointSegmentDistance(b, c, d) <= 1e-10);
  }
  function segmentDistance(a, b, c, d) {
    if (segmentsIntersect(a, b, c, d)) return 0;
    return Math.min(pointSegmentDistance(a, c, d), pointSegmentDistance(b, c, d),
      pointSegmentDistance(c, a, b), pointSegmentDistance(d, a, b));
  }
  function rectEdges(rect) {
    const [x0, y0, x1, y1] = rect;
    const p = [point(x0, y0), point(x1, y0), point(x1, y1), point(x0, y1)];
    return p.map((v, i) => [v, p[(i + 1) % 4]]);
  }
  function segmentRectIntersects(a, b, rect) {
    const [x0, y0, x1, y1] = rect;
    if ((a.x >= x0 && a.x <= x1 && a.y >= y0 && a.y <= y1) ||
        (b.x >= x0 && b.x <= x1 && b.y >= y0 && b.y <= y1)) return true;
    return rectEdges(rect).some(([c, d]) => segmentsIntersect(a, b, c, d));
  }
  function expandRect(rect, amount) {
    return [rect[0] - amount, rect[1] - amount, rect[2] + amount, rect[3] + amount];
  }
  function rectOverlap(a, b) {
    return Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > 1e-9 &&
      Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > 1e-9;
  }
  function rectPointDistance(rect, p) {
    const dx = Math.max(rect[0] - p.x, 0, p.x - rect[2]);
    const dy = Math.max(rect[1] - p.y, 0, p.y - rect[3]);
    return Math.hypot(dx, dy);
  }

  function padShape(pad) {
    const shape = pad.shape;
    if (!Array.isArray(shape)) fail(`${pad.endpoint}: unsupported/missing pad shape ${JSON.stringify(shape)}`);
    const kind = String(shape[0]);
    let w, h;
    if (kind === 'ELLIPSE' || kind === 'OVAL' || kind === 'RECT') {
      w = Number(shape[1]) / MIL_PER_MM;
      h = Number(shape[2]) / MIL_PER_MM;
    } else if (kind === 'NGON') {
      w = h = Number(shape[1]) / MIL_PER_MM;
    } else {
      fail(`${pad.endpoint}: ${kind} pad requires GUI courtyard/shape review; refusing an invented outline`);
    }
    if (!(w > 0 && h > 0)) fail(`${pad.endpoint}: invalid pad dimensions ${w}x${h}`);
    return {w, h, angle: -(Number(pad.rotation) || 0) * Math.PI / 180};
  }
  function padCorners(pad, extra = 0) {
    const {w, h, angle} = padShape(pad);
    const c = Math.cos(angle), s = Math.sin(angle);
    const hw = w / 2 + extra, hh = h / 2 + extra;
    return [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]].map(([x, y]) =>
      point(pad.x + x * c - y * s, pad.y + x * s + y * c));
  }
  function padClearanceShape(pad) {
    // Ellipses/oblongs use their enclosing oriented rectangle: conservative DFM.
    return padShape(pad);
  }
  function segmentPadIntersects(a, b, pad, gap) {
    const {w, h, angle} = padClearanceShape(pad);
    const c = Math.cos(angle), s = Math.sin(angle);
    const local = p => {
      const dx = p.x - pad.x, dy = p.y - pad.y;
      return point(dx * c + dy * s, -dx * s + dy * c);
    };
    return segmentRectIntersects(local(a), local(b), [-w / 2 - gap, -h / 2 - gap, w / 2 + gap, h / 2 + gap]);
  }
  function polygonAxes(corners) {
    return corners.map((p, i) => {
      const q = corners[(i + 1) % corners.length];
      const dx = q.x - p.x, dy = q.y - p.y, length = Math.hypot(dx, dy);
      return {x: -dy / length, y: dx / length};
    });
  }
  function projectionsOverlap(a, b, axis) {
    const pa = a.map(p => p.x * axis.x + p.y * axis.y);
    const pb = b.map(p => p.x * axis.x + p.y * axis.y);
    return Math.min(...pa) <= Math.max(...pb) && Math.min(...pb) <= Math.max(...pa);
  }
  function padPairClearance(a, b) {
    const ca = padCorners(a), cb = padCorners(b);
    const axes = [...polygonAxes(ca), ...polygonAxes(cb)];
    if (axes.every(axis => projectionsOverlap(ca, cb, axis))) return 0;
    let minimum = Infinity;
    const edges = corners => corners.map((p, i) => [p, corners[(i + 1) % corners.length]]);
    for (const [a0, a1] of edges(ca)) for (const [b0, b1] of edges(cb)) {
      minimum = Math.min(minimum, segmentDistance(a0, a1, b0, b1));
    }
    return minimum;
  }
  function padIdentityNet(pad) {
    return normalizeNet(pad.net) || `__NO_NET__${pad.endpoint}`;
  }

  function polygonSource(pointsMm, close = false) {
    if (!Array.isArray(pointsMm) || pointsMm.length < 2) fail('polygon needs at least two points');
    const result = [mm(pointsMm[0][0]), mm(pointsMm[0][1])];
    for (const p of pointsMm.slice(1)) result.push('L', mm(p[0]), mm(p[1]));
    if (close) result.push('L', mm(pointsMm[0][0]), mm(pointsMm[0][1]));
    return eda.pcb_MathPolygon.createPolygon(result);
  }
  function roundedRectSource(x0, y0, x1, y1, r) {
    const pts = [
      [x0 + r, y0], [x1 - r, y0], [x1, y0 + r], [x1, y1 - r],
      [x1 - r, y1], [x0 + r, y1], [x0, y1 - r], [x0, y0 + r], [x0 + r, y0]
    ];
    const source = [mm(pts[0][0]), mm(pts[0][1]), 'L', mm(pts[1][0]), mm(pts[1][1])];
    for (let i = 2; i < pts.length; i += 1) {
      if (i % 2 === 0) source.push('ARC', 90, mm(pts[i][0]), mm(pts[i][1]));
      else source.push('L', mm(pts[i][0]), mm(pts[i][1]));
    }
    return eda.pcb_MathPolygon.createPolygon(source);
  }
  function circleSource(x, y, radius) {
    return eda.pcb_MathPolygon.createPolygon(['CIRCLE', mm(x), mm(y), mm(radius)]);
  }
  async function createPolyline(net, layer, pointsMm, width, label) {
    const polygon = polygonSource(pointsMm, false);
    if (!polygon) fail(`${label}: invalid polygon`);
    const object = await eda.pcb_PrimitivePolyline.create(net, layer, polygon, mm(width), false);
    if (!object || !object.getState_PrimitiveId()) fail(`${label}: create returned no primitiveId`);
    return object;
  }

  async function fileToBase64(file, label) {
    if (!file || typeof file.arrayBuffer !== 'function') fail(`${label}: export returned no File/arrayBuffer`);
    const bytes = new Uint8Array(await file.arrayBuffer());
    if (!bytes.length) fail(`${label}: exported file is empty`);
    if (typeof btoa === 'function') {
      let binary = '';
      for (let offset = 0; offset < bytes.length; offset += 0x8000) {
        binary += String.fromCharCode(...bytes.subarray(offset, Math.min(offset + 0x8000, bytes.length)));
      }
      return btoa(binary);
    }
    if (typeof Buffer !== 'undefined') return Buffer.from(bytes).toString('base64');
    fail(`${label}: no base64 encoder`);
  }

  async function readComponents() {
    const components = await eda.pcb_PrimitiveComponent.getAll();
    if (!Array.isArray(components)) fail('PCB_PrimitiveComponent.getAll did not return an array');
    const records = [];
    for (const component of components) {
      const designator = String(component.getState_Designator() || '').toUpperCase();
      const primitiveId = component.getState_PrimitiveId();
      if (!designator || !primitiveId) fail('component lacks designator or primitiveId');
      const pins = await component.getAllPins();
      if (!Array.isArray(pins)) fail(`${designator}: getAllPins did not return an array`);
      const pads = [];
      for (const pin of pins) {
        if (pin.getState_ParentComponentPrimitiveId() !== primitiveId) fail(`${designator}: wrong pad parent`);
        const padId = pin.getState_PrimitiveId();
        // Documented component-pad examples expose coordinates, while the standalone
        // class documentation omits them. Re-read by ID; undefined is a hard failure.
        const full = await eda.pcb_PrimitivePad.get(padId);
        if (!full) fail(`${designator}: embedded pad ${padId} cannot be re-read; no coordinate guessing`);
        const number = String(full.getState_PadNumber());
        const pad = {
          id: padId, designator, number, endpoint: `${designator}.${number}`,
          net: normalizeNet(full.getState_Net()),
          x: finite(full.getState_X(), `${designator}.${number}.x`) / MIL_PER_MM,
          y: finite(full.getState_Y(), `${designator}.${number}.y`) / MIL_PER_MM,
          rotation: Number(full.getState_Rotation()) || 0,
          layer: full.getState_Layer(), shape: full.getState_Pad(),
          hole: full.getState_Hole(), metallization: full.getState_Metallization(),
          padType: full.getState_PadType(), heatWelding: full.getState_HeatWelding()
        };
        pads.push(pad);
      }
      const summaries = component.getState_Pads();
      if (!Array.isArray(summaries)) fail(`${designator}: getState_Pads is not an array`);
      const summaryPairs = summaries.map(p => `${p.padNumber}|${normalizeNet(p.net)}`).sort();
      const fullPairs = pads.map(p => `${p.number}|${p.net}`).sort();
      if (JSON.stringify(summaryPairs) !== JSON.stringify(fullPairs)) {
        fail(`${designator}: component pad summaries and full pads disagree`);
      }
      records.push({
        designator, primitiveId, layer: component.getState_Layer(),
        x: component.getState_X() / MIL_PER_MM, y: component.getState_Y() / MIL_PER_MM,
        rotation: component.getState_Rotation(), addIntoBom: component.getState_AddIntoBom(),
        footprint: component.getState_Footprint(), pads
      });
    }
    return records;
  }

  function validatePadsAgainstTruth(records, includeTestpoints) {
    const expectedDesignators = includeTestpoints ? [...PHYSICAL, ...TESTPOINTS] : PHYSICAL;
    const byDesignator = new Map(records.map(record => [record.designator, record]));
    if (records.length !== expectedDesignators.length || byDesignator.size !== records.length ||
        expectedDesignators.some(d => !byDesignator.has(d))) {
      fail(`component set mismatch: expected ${expectedDesignators}, got ${[...byDesignator.keys()]}`);
    }
    for (const designator of expectedDesignators) {
      const record = byDesignator.get(designator);
      const expectedPins = SPEC.components[designator].pins;
      const byNumber = new Map();
      for (const pad of record.pads) {
        if (!byNumber.has(pad.number)) byNumber.set(pad.number, []);
        byNumber.get(pad.number).push(pad);
      }
      const allowedMultiPad = designator === 'BT1' ? { '1': 2, '2': 1 } : null;
      const expectedTotalPads = allowedMultiPad
        ? Object.values(allowedMultiPad).reduce((a, b) => a + b, 0)
        : Object.keys(expectedPins).length;
      if (record.pads.length !== expectedTotalPads || byNumber.size !== Object.keys(expectedPins).length ||
          Object.keys(expectedPins).some(number => !byNumber.has(number))) {
        fail(`${designator}: pad number set mismatch; got ${record.pads.map(p => p.number)}`);
      }
      for (const [number, pin] of Object.entries(expectedPins)) {
        const padsForNum = byNumber.get(number);
        const expectedCount = allowedMultiPad ? allowedMultiPad[number] : 1;
        if (padsForNum.length !== expectedCount) {
          fail(`${designator}.${number}: expected ${expectedCount} physical pad(s), got ${padsForNum.length}`);
        }
        const expected = pin.function === 'NO_CONNECT' ? '' : pin.function;
        for (const pad of padsForNum) {
          if (pad.net !== expected) fail(`${designator}.${number}: net ${pad.net || '<blank>'} != ${expected || '<blank>'}`);
        }
      }
    }
    return true;
  }

  function allPads(records) { return records.flatMap(record => record.pads); }
  function testPadPrimitives() {
    return LAYOUT.testPads.items.map(item => ({
      id: `planned-${item.designator}`, designator: item.designator, number: '1',
      endpoint: `${item.designator}.1`, net: item.net, x: item.x, y: item.y,
      rotation: 0, layer: BOTTOM, shape: ['RECT', mm(1.2), mm(1.5), 0], hole: null,
      metallization: false, padType: 1, heatWelding: null
    }));
  }

  function envelopeFor(designator, assignment) {
    if (LAYOUT.fixed[designator]) return LAYOUT.fixed[designator].rect;
    if (designator.startsWith('TP')) {
      const item = LAYOUT.testPads.items.find(p => p.designator === designator);
      return [item.x - 0.6, item.y - 0.75, item.x + 0.6, item.y + 0.75];
    }
    const [x, y] = assignment[designator];
    const [w, h] = LAYOUT.variables[designator].size;
    return [x - w / 2, y - h / 2, x + w / 2, y + h / 2];
  }
  function validateEnvelopeLayout(assignment) {
    const designators = [...PHYSICAL, ...TESTPOINTS];
    const boxes = designators.map(designator => ({designator, rect: envelopeFor(designator, assignment)}));
    const errors = [];
    for (let i = 0; i < boxes.length; i += 1) {
      for (let j = i + 1; j < boxes.length; j += 1) {
        if (rectOverlap(boxes[i].rect, boxes[j].rect)) errors.push(`overlap ${boxes[i].designator}/${boxes[j].designator}`);
      }
    }
    for (const box of boxes) {
      for (const [x, y] of [[box.rect[0], box.rect[1]], [box.rect[2], box.rect[1]],
        [box.rect[2], box.rect[3]], [box.rect[0], box.rect[3]]]) {
        if (boardSdf(point(x, y)) > -0.50) errors.push(`${box.designator}: board envelope margin <0.50mm`);
      }
      const holeClearance = rectPointDistance(box.rect, point(4.5, 4.5)) - NPTH_RADIUS_MM;
      if (holeClearance < 2.0 - 1e-9) errors.push(`${box.designator}: NPTH edge clearance ${holeClearance}<2.0mm`);
    }
    return errors;
  }

  function validatePadGeometry(pads) {
    const errors = [];
    for (const pad of pads) {
      try {
        if (pad.layer !== BOTTOM) errors.push(`${pad.endpoint}: layer ${pad.layer} != Bottom`);
        for (const corner of padCorners(pad, 0.30)) {
          if (boardSdf(corner) > 0) errors.push(`${pad.endpoint}: copper board margin <0.30mm`);
        }
        const shape = padShape(pad);
        const conservativeHoleClearance = Math.hypot(pad.x - 4.5, pad.y - 4.5) -
          Math.hypot(shape.w, shape.h) / 2 - NPTH_RADIUS_MM;
        if (conservativeHoleClearance < NPTH_COPPER_CLEAR_MM) {
          errors.push(`${pad.endpoint}: conservative NPTH copper clearance ${conservativeHoleClearance}<1.0mm`);
        }
      } catch (error) { errors.push(error.message); }
    }
    for (let i = 0; i < pads.length; i += 1) {
      for (let j = i + 1; j < pads.length; j += 1) {
        if (padIdentityNet(pads[i]) === padIdentityNet(pads[j])) continue;
        try {
          const clearance = padPairClearance(pads[i], pads[j]);
          if (clearance < CLEARANCE_MM - 1e-6) errors.push(`${pads[i].endpoint}/${pads[j].endpoint}: pad clearance ${clearance}<0.20mm`);
        } catch (error) { errors.push(error.message); }
      }
    }
    return errors;
  }

  async function moveComponent(record, x, y, rotation = 0) {
    const modified = await eda.pcb_PrimitiveComponent.modify(record.primitiveId,
      {layer: BOTTOM, x: mm(x), y: mm(y), rotation});
    if (!modified) fail(`${record.designator}: modify returned undefined`);
    const refreshed = await eda.pcb_PrimitiveComponent.get(record.primitiveId);
    if (!refreshed || refreshed.getState_Layer() !== BOTTOM ||
        !near(refreshed.getState_X() / MIL_PER_MM, x) || !near(refreshed.getState_Y() / MIL_PER_MM, y) ||
        refreshed.getState_Designator() !== record.designator) {
      fail(`${record.designator}: placement readback mismatch`);
    }
  }

  function routeWidth(net) { return net === 'VCC' || net === 'GND' ? POWER_WIDTH_MM : SIGNAL_WIDTH_MM; }
  function bodyRectangles() { return ['BT1', 'BZ1'].map(d => ({designator: d, rect: LAYOUT.fixed[d].rect})); }
  function routeSegmentClear(a, b, net, width, routes, pads, layer = BOTTOM, vias = []) {
    if (boardSdf(a) > -(BOARD_COPPER_EDGE_MM + width / 2) ||
        boardSdf(b) > -(BOARD_COPPER_EDGE_MM + width / 2)) return false;
    if (pointSegmentDistance(point(4.5, 4.5), a, b) < NPTH_RADIUS_MM + NPTH_SIGNAL_CLEAR_MM + width / 2) return false;
    if (layer === BOTTOM) {
      for (const pad of pads) {
        if (padIdentityNet(pad) === net) continue;
        if (segmentPadIntersects(a, b, pad, width / 2 + CLEARANCE_MM)) return false;
      }
      for (const body of bodyRectangles()) {
        const allowed = body.designator === 'BT1' ? ['VCC', 'GND'] : ['BZ_A', 'BZ_B'];
        if (!allowed.includes(net) && segmentRectIntersects(a, b, expandRect(body.rect, width / 2 + CLEARANCE_MM))) return false;
      }
    } else {
      for (const prim of ARTWORK.layers.TOP_COPPER_DARKWAVE) {
        for (let i = 0; i + 1 < prim.points.length; i += 1) {
          const pa = point(...prim.points[i]), pb = point(...prim.points[i + 1]);
          if (segmentDistance(a, b, pa, pb) < (width + prim.width) / 2 + PREFERRED_CLEARANCE_MM + 0.15) return false;
        }
      }
    }
    for (const via of vias) {
      if (via.net === net) continue;
      if (pointSegmentDistance(via, a, b) < width / 2 + VIA_DIAMETER_MM / 2 + PREFERRED_CLEARANCE_MM) return false;
    }
    for (const route of routes) {
      if (route.net === net || route.layer !== layer) continue;
      if (segmentDistance(a, b, route.from, route.to) < (width + route.width) / 2 + PREFERRED_CLEARANCE_MM) return false;
    }
    return true;
  }

  function simplifyPath(path) {
    const unique = [];
    for (const p of path) {
      if (!unique.length || !near(unique[unique.length - 1].x, p.x, 1e-8) || !near(unique[unique.length - 1].y, p.y, 1e-8)) unique.push(p);
    }
    const output = [];
    for (const p of unique) {
      while (output.length >= 2) {
        const a = output[output.length - 2], b = output[output.length - 1];
        if (Math.abs(orientation(a, b, p)) > 1e-9) break;
        output.pop();
      }
      output.push(p);
    }
    return output;
  }
  function accessOptions(pad, net, width, routes, pads, vias = []) {
    const options = [];
    const seen = new Set();
    const tryCandidate = (grid, orders) => {
      const key = `${Math.round(grid.x / GRID_MM)},${Math.round(grid.y / GRID_MM)}`;
      if (seen.has(key)) return;
      for (const order of orders) {
        const elbow = order === 'xy' ? point(grid.x, pad.y) : point(pad.x, grid.y);
        const path = simplifyPath([point(pad.x, pad.y), elbow, grid]);
        let clear = true;
        for (let i = 0; i + 1 < path.length; i += 1) {
          if (!routeSegmentClear(path[i], path[i + 1], net, width, routes, pads, BOTTOM, vias)) { clear = false; break; }
        }
        if (clear) {
          seen.add(key);
          options.push({grid, path, cost: path.slice(1).reduce((sum, p, i) => sum + dist(path[i], p), 0)});
          break;
        }
      }
    };
    const gx0 = Math.round(pad.x / GRID_MM), gy0 = Math.round(pad.y / GRID_MM);
    for (let dx = -1; dx <= 1; dx += 1) for (let dy = -1; dy <= 1; dy += 1) {
      tryCandidate(point((gx0 + dx) * GRID_MM, (gy0 + dy) * GRID_MM), ['xy', 'yx']);
    }
    // Straight-out escape rays along +/-X and +/-Y (including +/-1 grid column for off-grid TSSOP-20 pins)
    for (const step of [2, 3, 4, 5, 6, 7, 8, 10, 12]) {
      for (const off of [0, -1, 1]) {
        tryCandidate(point((gx0 + off) * GRID_MM, (gy0 + step) * GRID_MM), ['xy', 'yx']);
        tryCandidate(point((gx0 + off) * GRID_MM, (gy0 - step) * GRID_MM), ['xy', 'yx']);
      }
      tryCandidate(point((gx0 + step) * GRID_MM, gy0 * GRID_MM), ['xy', 'yx']);
      tryCandidate(point((gx0 - step) * GRID_MM, gy0 * GRID_MM), ['xy', 'yx']);
    }
    return options;
  }

  class MinHeap {
    constructor() { this.data = []; }
    push(item) {
      const a = this.data; a.push(item); let i = a.length - 1;
      while (i > 0) { const p = (i - 1) >> 1; if (a[p].f <= a[i].f) break; [a[p], a[i]] = [a[i], a[p]]; i = p; }
    }
    pop() {
      const a = this.data; if (!a.length) return null;
      const root = a[0], tail = a.pop();
      if (a.length) {
        a[0] = tail; let i = 0;
        while (true) {
          let child = i * 2 + 1; if (child >= a.length) break;
          if (child + 1 < a.length && a[child + 1].f < a[child].f) child += 1;
          if (a[i].f <= a[child].f) break;
          [a[i], a[child]] = [a[child], a[i]]; i = child;
        }
      }
      return root;
    }
    get length() { return this.data.length; }
  }
  function buildObstacleBitmap(net, width, routes, pads, layer = BOTTOM, vias = []) {
    const nx = Math.round(BOARD.width / GRID_MM) + 1;
    const ny = Math.round(BOARD.height / GRID_MM) + 1;
    const blocked = new Uint8Array(nx * ny);
    const halfW = width / 2;
    const edgeMargin = BOARD_COPPER_EDGE_MM + halfW;
    const npthR = NPTH_RADIUS_MM + NPTH_SIGNAL_CLEAR_MM + halfW;
    // Mark board edge and NPTH keepout
    for (let iy = 0; iy < ny; iy += 1) {
      const y = iy * GRID_MM;
      for (let ix = 0; ix < nx; ix += 1) {
        const x = ix * GRID_MM;
        const p = {x, y};
        if (boardSdf(p) > -edgeMargin || Math.hypot(x - 4.5, y - 4.5) < npthR) {
          blocked[iy * nx + ix] = 1;
        }
      }
    }
    const markBBox = (x0, y0, x1, y1, testFn) => {
      const ix0 = Math.max(0, Math.floor(x0 / GRID_MM));
      const ix1 = Math.min(nx - 1, Math.ceil(x1 / GRID_MM));
      const iy0 = Math.max(0, Math.floor(y0 / GRID_MM));
      const iy1 = Math.min(ny - 1, Math.ceil(y1 / GRID_MM));
      for (let iy = iy0; iy <= iy1; iy += 1) {
        const y = iy * GRID_MM;
        for (let ix = ix0; ix <= ix1; ix += 1) {
          if (blocked[iy * nx + ix]) continue;
          if (!testFn || testFn(ix * GRID_MM, y)) blocked[iy * nx + ix] = 1;
        }
      }
    };
    if (layer === BOTTOM) {
      for (const pad of pads) {
        if (padIdentityNet(pad) === net) continue;
        const sh = padClearanceShape(pad);
        const r = Math.hypot(sh.w, sh.h) / 2 + halfW + CLEARANCE_MM + GRID_MM * 0.5;
        markBBox(pad.x - r, pad.y - r, pad.x + r, pad.y + r,
          (x, y) => segmentPadIntersects({x, y}, {x, y}, pad, halfW + CLEARANCE_MM));
      }
      for (const body of bodyRectangles()) {
        const allowed = body.designator === 'BT1' ? ['VCC', 'GND'] : ['BZ_A', 'BZ_B'];
        if (!allowed.includes(net)) {
          const er = expandRect(body.rect, halfW + CLEARANCE_MM);
          markBBox(er[0], er[1], er[2], er[3], null);
        }
      }
    } else {
      // Top layer routing: strictly avoid Top copper darkwave zone + NPTH + any Top routes
      for (const prim of ARTWORK.layers.TOP_COPPER_DARKWAVE) {
        for (let i = 0; i + 1 < prim.points.length; i += 1) {
          const a = {x: prim.points[i][0], y: prim.points[i][1]};
          const b = {x: prim.points[i + 1][0], y: prim.points[i + 1][1]};
          const padR = prim.width / 2 + halfW + PREFERRED_CLEARANCE_MM + 0.15;
          markBBox(Math.min(a.x, b.x) - padR, Math.min(a.y, b.y) - padR,
                   Math.max(a.x, b.x) + padR, Math.max(a.y, b.y) + padR,
                   (x, y) => pointSegmentDistance({x, y}, a, b) < padR);
        }
      }
    }
    for (const via of vias) {
      if (via.net === net) continue;
      const padR = VIA_DIAMETER_MM / 2 + halfW + PREFERRED_CLEARANCE_MM;
      markBBox(via.x - padR, via.y - padR, via.x + padR, via.y + padR,
               (x, y) => Math.hypot(x - via.x, y - via.y) < padR);
    }
    for (const r of routes) {
      if (r.net === net || r.layer !== layer) continue;
      const padR = (width + r.width) / 2 + PREFERRED_CLEARANCE_MM;
      markBBox(Math.min(r.from.x, r.to.x) - padR, Math.min(r.from.y, r.to.y) - padR,
               Math.max(r.from.x, r.to.x) + padR, Math.max(r.from.y, r.to.y) + padR,
               (x, y) => pointSegmentDistance({x, y}, r.from, r.to) < padR);
    }
    return {blocked, nx, ny};
  }
  function buildViaAllowedBitmap(net, routes, pads, vias, bmBot, bmTop) {
    const {nx, ny} = bmBot;
    const ok = new Uint8Array(nx * ny);
    const vr = VIA_DIAMETER_MM / 2;
    const edgeM = BOARD_COPPER_EDGE_MM + vr;
    const npthM = NPTH_RADIUS_MM + NPTH_SIGNAL_CLEAR_MM + vr;
    for (let iy = 0; iy < ny; iy += 1) {
      const y = iy * GRID_MM;
      for (let ix = 0; ix < nx; ix += 1) {
        const idx = iy * nx + ix;
        if (bmBot.blocked[idx] || bmTop.blocked[idx]) continue;
        const x = ix * GRID_MM;
        const p = {x, y};
        if (boardSdf(p) > -edgeM || Math.hypot(x - 4.5, y - 4.5) < npthM) continue;
        if (x >= 10.6 && x <= 21.8 && y >= 0.9 && y <= 2.7) continue; // 72 BPM / MINI top silk
        // Keep vias outside component pad clearances and BT1/BZ1/U1 bodies
        let clear = true;
        for (const pad of pads) {
          if (segmentPadIntersects(p, p, pad, vr + PREFERRED_CLEARANCE_MM)) { clear = false; break; }
        }
        if (!clear) continue;
        for (const d of ['BT1', 'BZ1']) {
          if (segmentRectIntersects(p, p, expandRect(LAYOUT.fixed[d].rect, vr + 0.15))) { clear = false; break; }
        }
        if (!clear) continue;
        for (const via of vias) {
          if (Math.hypot(x - via.x, y - via.y) < VIA_DIAMETER_MM + PREFERRED_CLEARANCE_MM) { clear = false; break; }
        }
        if (!clear) continue;
        for (const r of routes) {
          if (r.net === net) continue;
          if (pointSegmentDistance(p, r.from, r.to) < vr + r.width / 2 + PREFERRED_CLEARANCE_MM) { clear = false; break; }
        }
        if (!clear) continue;
        // Keep vias strictly outside the front darkwave visual band (y in [7.4, 15.8] when x in [10.4, 39.6])
        if (x >= 10.4 && x <= 39.6 && y >= 7.4 && y <= 15.8) continue;
        ok[idx] = 1;
      }
    }
    return ok;
  }
  function buildPadCostMap(net, pads, nx, ny) {
    const cost = new Uint8Array(nx * ny);
    const halo = 1.6; // discourage hugging foreign pads/escape corridors so neighbor pins stay open
    for (const pad of pads) {
      if (padIdentityNet(pad) === net) continue;
      const sh = padClearanceShape(pad);
      const r = Math.hypot(sh.w, sh.h) / 2 + halo;
      const ix0 = Math.max(0, Math.floor((pad.x - r) / GRID_MM));
      const ix1 = Math.min(nx - 1, Math.ceil((pad.x + r) / GRID_MM));
      const iy0 = Math.max(0, Math.floor((pad.y - r) / GRID_MM));
      const iy1 = Math.min(ny - 1, Math.ceil((pad.y + r) / GRID_MM));
      for (let iy = iy0; iy <= iy1; iy += 1) {
        const y = iy * GRID_MM;
        for (let ix = ix0; ix <= ix1; ix += 1) {
          const x = ix * GRID_MM;
          if (segmentPadIntersects({x, y}, {x, y}, pad, halo)) {
            const idx = iy * nx + ix;
            if (cost[idx] < 8) cost[idx] = 8;
          }
        }
      }
    }
    return cost;
  }
  function multiGridRoute(starts, goals, bm, padCost = null) {
    const {blocked, nx, ny} = bm;
    const total = nx * ny;
    const gScore = new Float64Array(total).fill(1e9);
    const prev = new Int32Array(total).fill(-1);
    const startOf = new Int32Array(total).fill(-1);
    const goalMap = new Map();
    const goalPts = [];
    for (let gi = 0; gi < goals.length; gi += 1) {
      const gx = Math.round(goals[gi].grid.x / GRID_MM), gy = Math.round(goals[gi].grid.y / GRID_MM);
      if (gx < 0 || gx >= nx || gy < 0 || gy >= ny) continue;
      const idx = gy * nx + gx;
      if (blocked[idx]) continue;
      if (!goalMap.has(idx) || goals[gi].cost < goalMap.get(idx).cost) {
        goalMap.set(idx, goals[gi]);
        goalPts.push({x: gx, y: gy});
      }
    }
    if (!goalMap.size) return null;
    const h = (x, y) => {
      let best = 1e9;
      for (const gp of goalPts) {
        const d = Math.abs(x - gp.x) + Math.abs(y - gp.y);
        if (d < best) best = d;
      }
      return best;
    };
    const heap = new MinHeap();
    for (let si = 0; si < starts.length; si += 1) {
      const sx = Math.round(starts[si].grid.x / GRID_MM), sy = Math.round(starts[si].grid.y / GRID_MM);
      if (sx < 0 || sx >= nx || sy < 0 || sy >= ny) continue;
      const idx = sy * nx + sx;
      if (blocked[idx]) continue;
      const initG = starts[si].cost / GRID_MM;
      if (initG < gScore[idx]) {
        gScore[idx] = initG;
        startOf[idx] = si;
        heap.push({idx, x: sx, y: sy, dir: -1, f: initG + h(sx, sy)});
      }
    }
    const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    let iterations = 0;
    while (heap.length && iterations < 60000) {
      iterations += 1;
      const cur = heap.pop();
      const curG = gScore[cur.idx];
      if (cur.f > curG + h(cur.x, cur.y) + 1e-6) continue;
      if (goalMap.has(cur.idx)) {
        const middle = [];
        let c = cur.idx;
        while (c >= 0) {
          middle.push(point((c % nx) * GRID_MM, Math.floor(c / nx) * GRID_MM));
          if (startOf[c] >= 0) return {start: starts[startOf[c]], goal: goalMap.get(cur.idx), middle: middle.reverse()};
          c = prev[c];
        }
        return null;
      }
      for (let d = 0; d < 4; d += 1) {
        const x2 = cur.x + dirs[d][0], y2 = cur.y + dirs[d][1];
        if (x2 < 0 || x2 >= nx || y2 < 0 || y2 >= ny) continue;
        const nIdx = y2 * nx + x2;
        if (blocked[nIdx]) continue;
        const turnPenalty = (cur.dir >= 0 && cur.dir !== d) ? 0.6 : 0;
        const extra = (padCost && !goalMap.has(nIdx)) ? padCost[nIdx] : 0;
        const ng = curG + 1 + turnPenalty + extra;
        if (ng < gScore[nIdx]) {
          gScore[nIdx] = ng;
          prev[nIdx] = cur.idx;
          startOf[nIdx] = -1;
          heap.push({idx: nIdx, x: x2, y: y2, dir: d, f: ng + h(x2, y2)});
        }
      }
    }
    return null;
  }
  function multiGridRoute2Layer(starts, goals, bmBot, bmTop, viaOk, padCost = null) {
    const {nx, ny} = bmBot;
    const layerSize = nx * ny;
    const total = layerSize * 2;
    const gScore = new Float64Array(total).fill(1e9);
    const prev = new Int32Array(total).fill(-1);
    const startOf = new Int32Array(total).fill(-1);
    const goalMap = new Map();
    const goalPts = [];
    for (let gi = 0; gi < goals.length; gi += 1) {
      const gx = Math.round(goals[gi].grid.x / GRID_MM), gy = Math.round(goals[gi].grid.y / GRID_MM);
      if (gx < 0 || gx >= nx || gy < 0 || gy >= ny) continue;
      const idx = gy * nx + gx;
      if (bmBot.blocked[idx]) continue;
      if (!goalMap.has(idx) || goals[gi].cost < goalMap.get(idx).cost) {
        goalMap.set(idx, goals[gi]);
        goalPts.push({x: gx, y: gy});
      }
    }
    if (!goalMap.size) return null;
    const h = (x, y) => {
      let best = 1e9;
      for (const gp of goalPts) {
        const d = Math.abs(x - gp.x) + Math.abs(y - gp.y);
        if (d < best) best = d;
      }
      return best;
    };
    const heap = new MinHeap();
    for (let si = 0; si < starts.length; si += 1) {
      const sx = Math.round(starts[si].grid.x / GRID_MM), sy = Math.round(starts[si].grid.y / GRID_MM);
      if (sx < 0 || sx >= nx || sy < 0 || sy >= ny) continue;
      const idx = sy * nx + sx;
      if (bmBot.blocked[idx]) continue;
      const initG = starts[si].cost / GRID_MM;
      if (initG < gScore[idx]) {
        gScore[idx] = initG;
        startOf[idx] = si;
        heap.push({idx, x: sx, y: sy, l: 0, dir: -1, f: initG + h(sx, sy)});
      }
    }
    const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    let iterations = 0;
    while (heap.length && iterations < 120000) {
      iterations += 1;
      const cur = heap.pop();
      const curG = gScore[cur.idx];
      if (cur.f > curG + h(cur.x, cur.y) + 1e-6) continue;
      if (cur.l === 0 && goalMap.has(cur.idx)) {
        const nodes = [];
        let c = cur.idx;
        while (c >= 0) {
          const l = c >= layerSize ? 1 : 0;
          const rem = c - l * layerSize;
          nodes.push({x: (rem % nx) * GRID_MM, y: Math.floor(rem / nx) * GRID_MM, layer: l === 0 ? BOTTOM : TOP});
          if (startOf[c] >= 0) return {start: starts[startOf[c]], goal: goalMap.get(cur.idx), nodes: nodes.reverse()};
          c = prev[c];
        }
        return null;
      }
      const curBm = cur.l === 0 ? bmBot.blocked : bmTop.blocked;
      const stepCost = cur.l === 0 ? 1 : 1.15;
      for (let d = 0; d < 4; d += 1) {
        const x2 = cur.x + dirs[d][0], y2 = cur.y + dirs[d][1];
        if (x2 < 0 || x2 >= nx || y2 < 0 || y2 >= ny) continue;
        const cell = y2 * nx + x2;
        const nIdx = cur.l * layerSize + cell;
        if (curBm[cell]) continue;
        const turnPenalty = (cur.dir >= 0 && cur.dir !== d) ? 0.6 : 0;
        const extra = (cur.l === 0 && padCost && !goalMap.has(cell)) ? padCost[cell] : 0;
        const ng = curG + stepCost + turnPenalty + extra;
        if (ng < gScore[nIdx]) {
          gScore[nIdx] = ng;
          prev[nIdx] = cur.idx;
          startOf[nIdx] = -1;
          heap.push({idx: nIdx, x: x2, y: y2, l: cur.l, dir: d, f: ng + h(x2, y2)});
        }
      }
      const cell = cur.y * nx + cur.x;
      if (viaOk[cell]) {
        const nl = cur.l ^ 1;
        const nIdx = nl * layerSize + cell;
        const viaExtra = padCost ? padCost[cell] * 3 : 0;
        const ng = curG + 20 + viaExtra;
        if (ng < gScore[nIdx]) {
          gScore[nIdx] = ng;
          prev[nIdx] = cur.idx;
          startOf[nIdx] = -1;
          heap.push({idx: nIdx, x: cur.x, y: cur.y, l: nl, dir: -1, f: ng + h(cur.x, cur.y)});
        }
      }
    }
    return null;
  }
  function routeOne(net, source, target, routes, pads, vias = []) {
    const width = routeWidth(net);
    const starts = accessOptions(source, net, width, routes, pads, vias);
    const goals = accessOptions(target, net, width, routes, pads, vias);
    if (!starts.length || !goals.length) return null;
    const bm = buildObstacleBitmap(net, width, routes, pads, BOTTOM, vias);
    const padCost = buildPadCostMap(net, pads, bm.nx, bm.ny);
    // Pass 1: Bottom-only multi-source/multi-target A* (0 vias preferred)
    const botHit = multiGridRoute(starts, goals, bm, padCost);
    if (botHit) {
      const reversedGoal = [...botHit.goal.path].reverse();
      const path = simplifyPath([...botHit.start.path, ...botHit.middle, ...reversedGoal]);
      let clear = path.length >= 2;
      for (let i = 0; clear && i + 1 < path.length; i += 1) {
        clear = routeSegmentClear(path[i], path[i + 1], net, width, routes, pads, BOTTOM, vias);
      }
      if (clear && near(path[0].x, source.x) && near(path[0].y, source.y) &&
          near(path[path.length - 1].x, target.x) && near(path[path.length - 1].y, target.y)) {
        const segments = [];
        for (let i = 0; i + 1 < path.length; i += 1) segments.push({from: path[i], to: path[i + 1], layer: BOTTOM});
        return {segments, vias: [], path};
      }
    }
    // Pass 2: 2-layer Top-hop fallback (strictly avoiding Top darkwave copper & NPTH)
    const bmTop = buildObstacleBitmap(net, width, routes, pads, TOP, vias);
    const viaOk = buildViaAllowedBitmap(net, routes, pads, vias, bm, bmTop);
    const hit2 = multiGridRoute2Layer(starts, goals, bm, bmTop, viaOk, padCost);
    if (hit2 && hit2.nodes.length >= 2) {
      const fullNodes = [
        ...hit2.start.path.slice(0, -1).map(p => ({x: p.x, y: p.y, layer: BOTTOM})),
        ...hit2.nodes,
        ...[...hit2.goal.path].reverse().slice(1).map(p => ({x: p.x, y: p.y, layer: BOTTOM}))
      ];
      const runs = [];
      const newVias = [];
      let curLayer = fullNodes[0].layer;
      let curPts = [point(fullNodes[0].x, fullNodes[0].y)];
      for (let i = 1; i < fullNodes.length; i += 1) {
        const n = fullNodes[i];
        const pt = point(n.x, n.y);
        if (n.layer !== curLayer) {
          if (curPts.length >= 2) runs.push({layer: curLayer, pts: simplifyPath(curPts)});
          newVias.push(pt);
          curLayer = n.layer;
          curPts = [pt];
        } else {
          curPts.push(pt);
        }
      }
      if (curPts.length >= 2) runs.push({layer: curLayer, pts: simplifyPath(curPts)});
      const segments = [];
      let clear = true;
      for (const run of runs) {
        for (let i = 0; i + 1 < run.pts.length; i += 1) {
          if (!routeSegmentClear(run.pts[i], run.pts[i + 1], net, width, routes, pads, run.layer, vias)) { clear = false; break; }
          segments.push({from: run.pts[i], to: run.pts[i + 1], layer: run.layer});
        }
        if (!clear) break;
      }
      if (clear && segments.length > 0) {
        const flatPath = [segments[0].from, ...segments.map(s => s.to)];
        return {segments, vias: newVias, path: flatPath};
      }
    }
    return null;
  }
  function minimumConnections(net, pads) {
    const nodes = pads.filter(pad => pad.net === net);
    if (nodes.length < 2) return [];
    const connected = [nodes[0]], remaining = nodes.slice(1), pairs = [];
    while (remaining.length) {
      let best = null;
      for (const a of connected) for (const b of remaining) {
        const score = dist(a, b);
        if (!best || score < best.score) best = {a, b, score};
      }
      pairs.push([best.a, best.b]); connected.push(best.b); remaining.splice(remaining.indexOf(best.b), 1);
    }
    return pairs;
  }

  function viaSafe(candidate, pads, routes, vias) {
    const p = point(candidate[0], candidate[1]), radius = VIA_DIAMETER_MM / 2;
    if (boardSdf(p) > -(BOARD_COPPER_EDGE_MM + radius)) return false;
    if (dist(p, point(4.5, 4.5)) < NPTH_RADIUS_MM + NPTH_SIGNAL_CLEAR_MM + radius) return false;
    for (const pad of pads) if (pad.net !== 'GND' && segmentPadIntersects(p, p, pad, radius + PREFERRED_CLEARANCE_MM)) return false;
    for (const route of routes) if (route.net !== 'GND' && pointSegmentDistance(p, route.from, route.to) < radius + route.width / 2 + PREFERRED_CLEARANCE_MM) return false;
    for (const body of Object.values(LAYOUT.fixed)) if (segmentRectIntersects(p, p, expandRect(body.rect, radius + 0.2))) return false;
    for (const via of vias) if (dist(p, via) < VIA_DIAMETER_MM + PREFERRED_CLEARANCE_MM) return false;
    for (const primitive of ARTWORK.layers.TOP_COPPER_DARKWAVE) {
      for (let i = 0; i + 1 < primitive.points.length; i += 1) {
        const a = point(...primitive.points[i]), b = point(...primitive.points[i + 1]);
        if (pointSegmentDistance(p, a, b) < radius + primitive.width / 2 + PREFERRED_CLEARANCE_MM) return false;
      }
    }
    return true;
  }

  async function addBottomText(text, x, y, height, width, align = 5, rotation = 0) {
    // On BOTTOM_SILK (layer 4), mirror=false renders mirrored in Top-down view (matching native Bottom component silk like U1/C1/R1) so text reads left-to-right when physically viewing the Bottom face.
    const object = await eda.pcb_PrimitiveString.create(BOTTOM_SILK, mm(x), mm(y), text,
      'default', mm(height), mm(width), align, rotation, false, 0, false, false);
    if (!object) fail(`bottom text failed: ${text}`);
    return object.getState_PrimitiveId();
  }
  function textBounds(text, x, y, height, align) {
    const width = text.length * height * 0.65;
    const x0 = align >= 7 ? x - width : (align >= 4 ? x - width / 2 : x);
    const y0 = align === 1 || align === 4 || align === 7 ? y - height : (align === 2 || align === 5 || align === 8 ? y - height / 2 : y);
    return [x0, y0, x0 + width, y0 + height];
  }
  function validateSilkText(text, x, y, height, align, pads) {
    const rect = textBounds(text, x, y, height, align);
    const errors = [];
    for (const [px, py] of [[rect[0], rect[1]], [rect[2], rect[1]], [rect[2], rect[3]], [rect[0], rect[3]]]) {
      if (boardSdf(point(px, py)) > -0.5) errors.push(`${text}: silk board margin <0.5mm`);
    }
    for (const pad of pads) {
      for (const [a, b] of rectEdges(rect)) if (segmentPadIntersects(a, b, pad, 0.15)) errors.push(`${text}: overlaps ${pad.endpoint}`);
    }
    return errors;
  }

  try {
    const cliArgs = (typeof __CLI__ !== 'undefined' && __CLI__ && __CLI__.args) ? __CLI__.args : {};
    const requestedUuid = cliArgs.projectUuid ? String(cliArgs.projectUuid) : PROJECT_UUID;
    if (requestedUuid !== PROJECT_UUID) safeAbort(`requested projectUuid ${requestedUuid} is not the fixed target`);
    state.enableEnigAccents = cliArgs.enableEnigAccents === true;

    // This read-only identity barrier precedes every open/import/create/modify call.
    const currentBefore = await eda.dmt_Project.getCurrentProjectInfo();
    state.precheck = {currentProjectBefore: currentBefore || null, fixedProjectUuid: PROJECT_UUID};
    if (currentBefore && (currentBefore.uuid !== PROJECT_UUID || !isTargetProject(currentBefore))) {
      safeAbort(`foreign project is open: ${JSON.stringify(currentBefore)}`);
    }
    if (!currentBefore && !(await eda.dmt_Project.openProject(PROJECT_UUID))) fail('fixed target openProject returned false');
    if (!(await eda.dmt_Project.waitForReady(PROJECT_UUID, 60000))) fail('target project waitForReady failed');
    const current = await eda.dmt_Project.getCurrentProjectInfo();
    if (!current || current.uuid !== PROJECT_UUID || !isTargetProject(current)) safeAbort('target identity reconfirmation failed');
    state.precheck.currentProjectAfter = current;

    const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
    const matches = Array.isArray(pcbs) ? pcbs.filter(pcb => pcb.name === PCB_NAME) : [];
    if (matches.length !== 1) safeAbort(`expected exactly one ${PCB_NAME}; got ${JSON.stringify(pcbs)}`);
    const schematics = await eda.dmt_Schematic.getAllSchematicsInfo();
    const schematic = Array.isArray(schematics) ? schematics.find(item => item.uuid === SCHEMATIC_UUID) : null;
    if (!schematic || schematic.name !== 'Schematic1' || !Array.isArray(schematic.page) ||
        !schematic.page.some(page => page.uuid === SCHEMATIC_PAGE_UUID)) {
      safeAbort(`frozen Schematic1/page identity not found: ${JSON.stringify(schematics)}`);
    }
    state.pcbUuid = matches[0].uuid;
    state.schematicUuid = SCHEMATIC_UUID;
    async function waitForPcbModel(tab) {
      const editor = eda.dmt_EditorControl;
      if (!tab || tab !== `${state.pcbUuid}@${PROJECT_UUID}`) fail('Unexpected PCB1 tab');
      for (let attempt = 0; attempt < 3; attempt++) {
        await editor.activateDocument(tab);
        if (await editor.waitForDocumentReady(tab, 20000)) break;
        const status = await editor.getDocumentReadyState(tab);
        if (attempt === 2) fail(`PCB1 did not become ready: ${status}`);
        if (status === 'notLoaded' && await editor.openDocument(state.pcbUuid) !== tab) {
          fail('PCB1 tab changed during load');
        }
      }
      // A fresh tab can report ready before its component collection exists.
      for (let attempt = 0; attempt < 50; attempt++) {
        try {
          if (Array.isArray(await eda.pcb_PrimitiveComponent.getAllPrimitiveId())) return;
        } catch (error) {
          if (!/null.*map/i.test(String(error))) throw error;
        }
        await new Promise(resolve => setTimeout(resolve, 200));
      }
      fail('PCB1 component collection unavailable');
    }
    const tabId = await eda.dmt_EditorControl.openDocument(state.pcbUuid);
    await waitForPcbModel(tabId);
    if (!(await eda.pcb_Document.setCanvasOrigin(0, 0))) fail('setCanvasOrigin(0,0) failed');

    state.stage = 'empty_pcb_precheck';
    const primitiveQueries = [
      ['components', () => eda.pcb_PrimitiveComponent.getAllPrimitiveId(), ids => eda.pcb_PrimitiveComponent.delete(ids)],
      ['lines', () => eda.pcb_PrimitiveLine.getAllPrimitiveId(), ids => eda.pcb_PrimitiveLine.delete(ids)],
      ['arcs', () => eda.pcb_PrimitiveArc.getAllPrimitiveId(), ids => eda.pcb_PrimitiveArc.delete(ids)],
      ['polylines', () => eda.pcb_PrimitivePolyline.getAllPrimitiveId(), ids => eda.pcb_PrimitivePolyline.delete(ids)],
      ['vias', () => eda.pcb_PrimitiveVia.getAllPrimitiveId(), ids => eda.pcb_PrimitiveVia.delete(ids)],
      ['pads', () => eda.pcb_PrimitivePad.getAllPrimitiveId(), ids => eda.pcb_PrimitivePad.delete(ids)],
      ['pours', () => eda.pcb_PrimitivePour.getAllPrimitiveId(), ids => eda.pcb_PrimitivePour.delete(ids)],
      ['strings', () => eda.pcb_PrimitiveString.getAllPrimitiveId(), ids => eda.pcb_PrimitiveString.delete(ids)],
      ['fills', () => eda.pcb_PrimitiveFill.getAllPrimitiveId(), ids => eda.pcb_PrimitiveFill.delete(ids)],
      ['regions', () => eda.pcb_PrimitiveRegion.getAllPrimitiveId(), ids => eda.pcb_PrimitiveRegion.delete(ids)]
    ];
    if (cliArgs.resetPcb1 === true) {
      // Target project/PCB1 identity has already been strictly verified above.
      for (const [name, query, del] of primitiveQueries) {
        if (name === 'components' || name === 'pads') continue;
        const ids = await query();
        if (Array.isArray(ids) && ids.length) {
          await del(ids);
          state.modifiedTarget = true;
        }
      }
      // Reimport the new schematic IDs instead of retaining orphaned test points.
      const oldTpIds = (await eda.pcb_PrimitiveComponent.getAll())
        .filter(c => TESTPOINTS.includes(c.getState_Designator()))
        .map(c => c.getState_PrimitiveId());
      if (oldTpIds.length && !(await eda.pcb_PrimitiveComponent.delete(oldTpIds))) fail('TP reset failed');
      const ownedPadIds = new Set();
      for (const comp of await eda.pcb_PrimitiveComponent.getAll()) {
        for (const pin of await comp.getAllPins()) ownedPadIds.add(pin.getState_PrimitiveId());
      }
      const allPadIds = await eda.pcb_PrimitivePad.getAllPrimitiveId();
      const standalonePadIds = (Array.isArray(allPadIds) ? allPadIds : []).filter(id => !ownedPadIds.has(id));
      if (standalonePadIds.length) {
        await eda.pcb_PrimitivePad.delete(standalonePadIds);
        state.modifiedTarget = true;
      }
    }
    const beforeCounts = {};
    for (const [name, query] of primitiveQueries) {
      const ids = await query();
      if (!Array.isArray(ids)) safeAbort(`${name}: emptiness cannot be proven`);
      beforeCounts[name] = ids.length;
    }
    state.precheck.emptyPcbCounts = beforeCounts;
    const nonCompCount = Object.entries(beforeCounts)
      .filter(([k]) => k !== 'components' && k !== 'pads')
      .reduce((acc, [, v]) => acc + v, 0);
    const hasOnlyImported14 = beforeCounts.components === 14 && beforeCounts.pads === 44 && nonCompCount === 0;
    const needsReimportAfterReset = cliArgs.resetPcb1 === true && nonCompCount === 0 && beforeCounts.components < 14;
    if (hasOnlyImported14) {
      const remaining = new Set(await eda.pcb_PrimitivePad.getAllPrimitiveId());
      for (const component of await eda.pcb_PrimitiveComponent.getAll()) {
        for (const pin of await component.getAllPins()) {
          if (pin.getState_ParentComponentPrimitiveId() !== component.getState_PrimitiveId() ||
              !remaining.delete(pin.getState_PrimitiveId())) safeAbort('unexpected pad ownership');
        }
      }
      if (remaining.size) safeAbort('standalone pads present');
    }
    if (!hasOnlyImported14 && !needsReimportAfterReset && Object.values(beforeCounts).some(count => count !== 0)) {
      safeAbort(`PCB1 is not empty (and not exact 14-component import state): ${JSON.stringify(beforeCounts)}`);
    }

    state.stage = 'import_changes';
    if (!hasOnlyImported14) {
      if (!(await eda.pcb_Document.importChanges(SCHEMATIC_UUID, true))) fail('importChanges(frozen schematic, force=true) returned false');
      state.modifiedTarget = true;
      if (!(await eda.dmt_Project.waitForReady(PROJECT_UUID, 60000))) fail('project not ready after import');
      await waitForPcbModel(tabId);
    }

    // Sync real Schematic1 JLCEDA netlist if importChanges left PCB nets empty.
    let existingNets = await eda.pcb_Net.getAllNetsName();
    if (!Array.isArray(existingNets) || existingNets.length === 0) {
      const schTabId = await eda.dmt_EditorControl.openDocument(SCHEMATIC_PAGE_UUID);
      if (schTabId) await eda.dmt_EditorControl.waitForDocumentReady(schTabId, 60000);
      await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
      const schNetlist = await eda.sch_Netlist.getNetlist('JLCEDA');
      state.precheck.hasSchNetlist = typeof schNetlist === 'string' && !!schNetlist.trim();
      const pcbTabAgain = await eda.dmt_EditorControl.openDocument(state.pcbUuid);
      await waitForPcbModel(pcbTabAgain);
      if (state.precheck.hasSchNetlist) {
        await eda.pcb_Net.setNetlist('JLCEDA', schNetlist);
        state.modifiedTarget = true;
        await eda.dmt_Project.waitForReady(PROJECT_UUID, 60000);
      }
      existingNets = await eda.pcb_Net.getAllNetsName();
    }

    let components = await readComponents();
    // If JLCEDA setNetlist still left component pad nets blank, assign each verified pad net directly from SPEC.
    const anyBlankConnected = components.some(rec => rec.pads.some(pad => {
      const pinSpec = SPEC.components[rec.designator]?.pins?.[pad.number];
      return pinSpec && pinSpec.function !== 'NO_CONNECT' && !pad.net;
    }));
    if (anyBlankConnected) {
      for (const rec of components) {
        const compSpec = SPEC.components[rec.designator];
        if (!compSpec) continue;
        for (const pad of rec.pads) {
          const pinSpec = compSpec.pins[pad.number];
          if (!pinSpec) continue;
          const expectedNet = pinSpec.function === 'NO_CONNECT' ? '' : pinSpec.function;
          if (expectedNet && pad.net !== expectedNet) {
            await eda.pcb_PrimitivePad.modify(pad.id, { net: expectedNet });
            state.modifiedTarget = true;
          }
        }
      }
      components = await readComponents();
    }
    validatePadsAgainstTruth(components, true);

    // Move every imported component to Bottom first; unsuitable imported TP footprints
    // are replaced only after their one-pad/net identities have been proven.
    state.stage = 'bottom_placement';
    for (const record of components) {
      const fixed = LAYOUT.fixed[record.designator];
      const variable = LAYOUT.variables[record.designator];
      const tp = LAYOUT.testPads.items.find(item => item.designator === record.designator);
      const target = fixed ? [fixed.x, fixed.y, fixed.rotation] : variable ? [...variable.candidates[0], 0] : [tp.x, tp.y, 0];
      await moveComponent(record, ...target);
    }
    components = await readComponents();
    validatePadsAgainstTruth(components, true);

    // Score unique candidate assignments using real, already-Bottom pad offsets.
    const variableInitial = new Map(components.filter(c => LAYOUT.variables[c.designator]).map(c => [c.designator, c]));
    const fixedPads = components.filter(c => !LAYOUT.variables[c.designator] && !TESTPOINTS.includes(c.designator)).flatMap(c => c.pads);
    const byEndpoint = new Map(allPads(components).map(pad => [pad.endpoint, pad]));
    const assignments = [];
    for (const c1 of LAYOUT.variables.C1.candidates) for (const c2 of LAYOUT.variables.C2.candidates) {
      for (const r2 of LAYOUT.variables.R2.candidates) {
        const assignment = {C1: c1, C2: c2, R2: r2};
        if (new Set(Object.values(assignment).map(p => p.join(','))).size !== 3) continue;
        if (validateEnvelopeLayout(assignment).length) continue;
        const projected = [...fixedPads, ...testPadPrimitives()];
        for (const [designator, record] of variableInitial) {
          const [x, y] = assignment[designator];
          for (const pad of record.pads) projected.push({...pad,
            x: pad.x + x - record.x, y: pad.y + y - record.y});
        }
        if (validatePadGeometry(projected).length) continue;
        const absolute = new Map(projected.map(pad => [pad.endpoint, pad]));
        const score = dist(absolute.get('C1.1'), byEndpoint.get('U1.20')) + dist(absolute.get('C1.2'), byEndpoint.get('U1.1')) +
          0.8 * (dist(absolute.get('C2.1'), byEndpoint.get('BT1.1')) + dist(absolute.get('C2.2'), byEndpoint.get('BT1.2'))) +
          0.5 * (dist(absolute.get('R2.1'), byEndpoint.get('U1.12')) + dist(absolute.get('R2.2'), byEndpoint.get('BZ1.2')));
        assignments.push({assignment, score});
      }
    }
    if (!assignments.length) fail('no candidate assignment passes envelope and real-pad geometry');
    assignments.sort((a, b) => a.score - b.score);
    const chosen = assignments[0];
    for (const [designator, xy] of Object.entries(chosen.assignment)) {
      await moveComponent(components.find(c => c.designator === designator), xy[0], xy[1], 0);
    }
    components = await readComponents();
    state.layout = {
      assignmentMm: chosen.assignment, candidateScore: chosen.score,
      candidateCountPassing: assignments.length,
      envelopePass: validateEnvelopeLayout(chosen.assignment).length === 0,
      bodyBoundaryEvidence: 'CONSERVATIVE_ENVELOPES_ONLY_GUI_COURTYARD_REVIEW_REQUIRED'
    };

    state.stage = 'replace_testpoint_footprints';
    const importedTp = components.filter(record => TESTPOINTS.includes(record.designator));
    if (importedTp.length !== 5 || importedTp.some(record => record.pads.length !== 1 || record.pads[0].number !== '1')) {
      safeAbort('imported TP identities are not exactly five one-pad components');
    }
    // If Schematic1 already synced TP1..TP5 to Test-Point-0.5mm SMD pads, keep them in-place
    // (0 Netlist Error!) and simply resize each SMD pad to 1.2x1.5mm Bottom RECT; otherwise replace.
    const SMD_TP_COMPONENT = { libraryUuid: '0819f05c4eef4c71ace90d822a990e87', uuid: 'd45be48edf5f4f4eb9e20c75671b7f3b' };
    const allAlreadySmdTp = importedTp.every(rec => rec.pads.length === 1 && rec.pads[0].hole === null && rec.pads[0].layer === BOTTOM);
    state.replacedTestpointFootprints = [];
    if (allAlreadySmdTp) {
      for (const item of LAYOUT.testPads.items) {
        const rec = importedTp.find(r => r.designator === item.designator);
        await moveComponent(rec, item.x, item.y, 0);
        const padId = rec.pads[0].id;
        await eda.pcb_PrimitivePad.modify(padId, {
          layer: BOTTOM, x: mm(item.x), y: mm(item.y), rotation: 0,
          pad: ['RECT', mm(1.2), mm(1.5), 0], net: item.net, padNumber: '1'
        });
        state.replacedTestpointFootprints.push({
          designator: item.designator, primitiveId: rec.primitiveId, padId,
          footprint: rec.footprint,
          replacement: 'In-place Schematic1-synced Test-Point-0.5mm resized to 1.2x1.5mm Bottom SMD TEST pad (0 Netlist Error)'
        });
      }
    } else {
      const oldTpMeta = new Map();
      for (const rec of importedTp) {
        const compObj = await eda.pcb_PrimitiveComponent.get(rec.primitiveId);
        oldTpMeta.set(rec.designator, {
          primitiveId: rec.primitiveId,
          uniqueId: compObj && compObj.getState_UniqueId ? compObj.getState_UniqueId() : undefined,
          footprint: rec.footprint,
          originalLayer: rec.layer
        });
      }
      if (!(await eda.pcb_PrimitiveComponent.delete(importedTp.map(r => r.primitiveId)))) {
        fail('failed to delete imported TH TP1..TP5 components');
      }
      for (const item of LAYOUT.testPads.items) {
        const meta = oldTpMeta.get(item.designator);
        const created = await eda.pcb_PrimitiveComponent.create(SMD_TP_COMPONENT, BOTTOM, mm(item.x), mm(item.y), 0, false);
        if (!created) fail(`${item.designator}: SMD Test-Point creation failed`);
        const cid = created.getState_PrimitiveId();
        const modOpts = { designator: item.designator, addIntoBom: false, layer: BOTTOM, x: mm(item.x), y: mm(item.y), rotation: 0 };
        if (meta && meta.uniqueId) modOpts.uniqueId = meta.uniqueId;
        await eda.pcb_PrimitiveComponent.modify(cid, modOpts);
        const refreshedComp = await eda.pcb_PrimitiveComponent.get(cid);
        const tpPins = await refreshedComp.getAllPins();
        if (!Array.isArray(tpPins) || tpPins.length !== 1) fail(`${item.designator}: SMD Test-Point does not have 1 pin`);
        const padId = tpPins[0].getState_PrimitiveId();
        await eda.pcb_PrimitivePad.modify(padId, {
          layer: BOTTOM, x: mm(item.x), y: mm(item.y), rotation: 0,
          pad: ['RECT', mm(1.2), mm(1.5), 0], net: item.net, padNumber: '1'
        });
        state.replacedTestpointFootprints.push({
          designator: item.designator, primitiveId: cid, padId,
          previousFootprint: meta ? meta.footprint : null,
          replacement: 'Real SMD Test-Point-0.5mm resized to 1.2x1.5mm Bottom SMD TEST pad (padType=1, hole=null)'
        });
      }
    }
    components = await readComponents();
    validatePadsAgainstTruth(components, true);
    const finalPads = allPads(components);
    const actualTpPads = finalPads.filter(pad => TESTPOINTS.includes(pad.designator));
    const finalPadErrors = validatePadGeometry(finalPads);
    if (finalPadErrors.length) fail(`final pad geometry failed: ${JSON.stringify(finalPadErrors)}`);
    const tpReadbackErrors = [];
    for (const pad of actualTpPads) {
      const shape = pad.shape;
      if (pad.layer !== BOTTOM || pad.padType !== 1 || pad.hole !== null || !Array.isArray(shape) || shape[0] !== 'RECT' ||
          !near(shape[1] / MIL_PER_MM, 1.2) || !near(shape[2] / MIL_PER_MM, 1.5)) tpReadbackErrors.push(`${pad.endpoint}: readback mismatch ${JSON.stringify(shape)} padType=${pad.padType}`);
    }
    if (tpReadbackErrors.length) fail(JSON.stringify(tpReadbackErrors));
    state.finalComponents = components;
    state.finalPads = finalPads;
    state.layoutVerification = {pass: true, padErrors: [], testpointErrors: []};

    state.stage = 'board_and_npth';
    const boardPolygon = roundedRectSource(0, 0, BOARD.width, BOARD.height, BOARD.corner_radius);
    if (!boardPolygon) fail('rounded board polygon is invalid');
    const outline = await eda.pcb_PrimitivePolyline.create('', BOARD_OUTLINE, boardPolygon, mm(0.10), true);
    if (!outline) fail('board outline creation failed');
    state.boardOutlinePrimitiveId = outline.getState_PrimitiveId();
    // Equal circular pad/hole diameters leave no annular copper outside the NPTH.
    // Readback plus the NPTH drill file are both mandatory; zero-sized pads are forbidden.
    const holeSpec = BOARD.npth_holes[0];
    const npth = await eda.pcb_PrimitivePad.create(MULTI, '', mm(holeSpec.center[0]), mm(holeSpec.center[1]), 0,
      ['ELLIPSE', mm(holeSpec.diameter), mm(holeSpec.diameter)], '', ['ROUND', mm(holeSpec.diameter)],
      0, 0, 0, false, 0, null, null, null, true);
    if (!npth) fail('NPTH creation failed; use GUI at (4.5,4.5), diameter 3.2mm');
    const npthRead = await eda.pcb_PrimitivePad.get(npth.getState_PrimitiveId());
    const npthEvidence = npthRead ? {
      primitiveId: npth.getState_PrimitiveId(), xMm: npthRead.getState_X() / MIL_PER_MM,
      yMm: npthRead.getState_Y() / MIL_PER_MM, shape: npthRead.getState_Pad(), hole: npthRead.getState_Hole(),
      net: normalizeNet(npthRead.getState_Net()), metallization: npthRead.getState_Metallization()
    } : null;
    state.npth = {requested: holeSpec, readback: npthEvidence, gerberNpthVerified: false};
    const npthValid = npthEvidence && npthEvidence.metallization === false && npthEvidence.net === '' &&
      Array.isArray(npthEvidence.hole) && npthEvidence.hole[0] === 'ROUND' && near(npthEvidence.hole[1] / MIL_PER_MM, 3.2) &&
      Array.isArray(npthEvidence.shape) && near(npthEvidence.shape[1] / MIL_PER_MM, 3.2) && near(npthEvidence.shape[2] / MIL_PER_MM, 3.2);
    if (!npthValid) addGui('NPTH_GEOMETRY', 'Verify independent non-plated D3.2mm hole, no annular copper, and NPTH drill output.', {center: [4.5, 4.5], diameter: 3.2});
    await eda.pcb_PrimitiveRegion.create(MULTI, circleSource(4.5, 4.5, 2.6), [6, 7], 'NPTH_COPPER_1P0MM', mm(0.1), true);
    await eda.pcb_PrimitiveRegion.create(MULTI, circleSource(4.5, 4.5, 3.1), [5], 'NPTH_SIGNAL_1P5MM', mm(0.1), true);

    state.stage = 'artwork_and_silkscreen';
    const artworkIds = {TOP_COPPER_DARKWAVE: [], TOP_SILK_MAINWAVE: [], ENIG_ACCENTS: []};
    for (const [layerName, primitives] of Object.entries(ARTWORK.layers)) {
      if (layerName === 'ENIG_ACCENTS' && !state.enableEnigAccents) continue;
      for (const [index, primitive] of primitives.entries()) {
        if (layerName === 'ENIG_ACCENTS') {
          const points = primitive.closed ? [...primitive.points, primitive.points[0]] : primitive.points;
          for (const layer of [TOP, TOP_MASK]) {
            const fill = await eda.pcb_PrimitiveFill.create(layer, polygonSource(points, true), '', 0, mm(primitive.width), false);
            if (!fill) fail(`ENIG accent ${index} layer ${layer} failed`);
            artworkIds[layerName].push(fill.getState_PrimitiveId());
          }
        } else if (primitive.type === 'polyline') {
          const layer = layerName === 'TOP_COPPER_DARKWAVE' ? TOP : TOP_SILK;
          const object = await createPolyline('', layer, primitive.points, primitive.width, `${layerName}[${index}]`);
          artworkIds[layerName].push(object.getState_PrimitiveId());
        } else if (primitive.type === 'text' && layerName === 'TOP_SILK_MAINWAVE') {
          // MathPolygon uses SVG Y-down; primitive text uses Cartesian Y-up.
          const object = await eda.pcb_PrimitiveString.create(TOP_SILK, mm(primitive.position[0]), mm(primitive.position[1]),
            primitive.text, 'default', mm(primitive.height), mm(primitive.stroke_width), 3, 0, false, 0, false, false);
          if (!object) fail(`top text ${primitive.text} failed`);
          artworkIds[layerName].push(object.getState_PrimitiveId());
        } else fail(`unsupported artwork primitive ${layerName}[${index}]`);
      }
    }
    state.artwork = {primitiveIds: artworkIds, darkWaveSolderMaskOpenings: 0,
      enigEnabled: state.enableEnigAccents, enigAccentCount: state.enableEnigAccents ? 4 : 0};

    const silkErrors = [];
    const safety = LAYOUT.backText.safety;
    // Place NO BAT ON 3V3 prominently at y=5.85 (0.63mm clear below BT1 y=6.987 clip, well above SWD labels)
    silkErrors.push(...validateSilkText(safety.text, 18.6, 5.85, safety.height, 5, finalPads));
    await addBottomText(safety.text, 18.6, 5.85, safety.height, safety.width, 5, 0);
    for (const item of LAYOUT.testPads.items) {
      // Place 90-degree vertical 1.0mm SWD labels cleanly at y=4.15 above TP1..TP5 pads (y=1.25..2.75)
      await addBottomText(item.label, item.x, 4.15, 1.0, 0.15, 5, 90);
    }
    const customer = LAYOUT.backText.customer;
    silkErrors.push(...validateSilkText(customer.text, customer.x, customer.y, customer.height, customer.align, finalPads));
    await addBottomText(customer.text, 33.8, 22.85, customer.height, customer.width, 5, 0);
    const padByEndpoint = new Map(finalPads.map(pad => [pad.endpoint, pad]));
    for (const [endpoint, mark] of [['BT1.1', '+'], ['BT1.2', '-'], ['U1.1', '1']]) {
      const pad = padByEndpoint.get(endpoint);
      const anchor = LAYOUT.fixed[pad.designator];
      const dx = pad.x - anchor.x, dy = pad.y - anchor.y, length = Math.hypot(dx, dy) || 1;
      const mx = pad.x + dx / length * 1.1, my = pad.y + dy / length * 1.1;
      const errors = validateSilkText(mark, mx, my, 1.0, 5, finalPads);
      if (errors.length) {
        addGui(`POLARITY_${endpoint}`, `Place readable ${mark} polarity/Pin-1 silk clear of pads; proposed coordinate is not proven.`, {endpoint, proposed: [mx, my]});
      } else await addBottomText(mark, mx, my, 1.0, 0.18, 5);
    }
    if (silkErrors.length) fail(`mandatory back silkscreen collision: ${JSON.stringify(silkErrors)}`);

    state.stage = 'explicit_routing';
    // Conflict-driven rip-up-and-reorder routing: solves all 11 nets in memory first
    // (<0.5s), then commits only a 100% collision-free solution to PCB1.
    const baseOrder = ['BZ_B', 'BZ_B_MCU', 'KEY', 'LED_CTRL', 'SWDIO', 'SWCLK', 'NRST', 'BZ_A', 'GND', 'VCC', 'LED_A'];
    let curOrder = [...baseOrder, ...Object.keys(SPEC.networks).filter(n => !baseOrder.includes(n))];
    let solvedPlan = null;
    const routingAttempts = [];
    for (let attempt = 0; attempt < 10; attempt += 1) {
      const planRoutes = [], planConns = [], planVias = [];
      let failedNet = null, failedPair = null;
      for (const net of curOrder) {
        const width = routeWidth(net);
        const nodes = finalPads.filter(p => p.net === net);
        if (nodes.length < 2) continue;
        const connected = [nodes[0]];
        const remaining = nodes.slice(1);
        while (remaining.length) {
          const candidates = [];
          for (const a of connected) for (const b of remaining) {
            candidates.push({a, b, d: dist(a, b)});
          }
          candidates.sort((u, v) => u.d - v.d);
          let routedPair = null;
          for (const cand of candidates) {
            const res = routeOne(net, cand.a, cand.b, planRoutes, finalPads, planVias);
            if (res) { routedPair = {source: cand.a, target: cand.b, res}; break; }
          }
          if (!routedPair) {
            failedNet = net;
            failedPair = `${candidates[0].a.endpoint}->${candidates[0].b.endpoint}`;
            break;
          }
          const {source, target, res} = routedPair;
          for (const seg of res.segments) {
            planRoutes.push({net, layer: seg.layer, from: seg.from, to: seg.to, width, units: 'mm'});
          }
          for (const v of res.vias) {
            planVias.push({x: v.x, y: v.y, net, diameterMm: VIA_DIAMETER_MM, holeMm: VIA_HOLE_MM});
          }
          planConns.push({net, fromEndpoint: source.endpoint, toEndpoint: target.endpoint,
            pathMm: res.path.map(p => [p.x, p.y]), segments: res.segments, vias: res.vias});
          connected.push(target);
          remaining.splice(remaining.indexOf(target), 1);
        }
        if (failedNet) break;
      }
      routingAttempts.push({attempt, order: [...curOrder], failedNet, failedPair, routedConns: planConns.length});
      if (!failedNet) { solvedPlan = {planRoutes, planConns, planVias}; break; }
      curOrder = [failedNet, ...curOrder.filter(n => n !== failedNet)];
    }
    if (!solvedPlan) fail(`ROUTE_ABORT: could not route all nets after ${routingAttempts.length} orders: ${JSON.stringify(routingAttempts.slice(-3))}`);
    const routes = [], connections = [], signalVias = [];
    for (const conn of solvedPlan.planConns) {
      const width = routeWidth(conn.net);
      const pathIds = [];
      for (const seg of conn.segments) {
        const line = await eda.pcb_PrimitiveLine.create(conn.net, seg.layer, mm(seg.from.x), mm(seg.from.y), mm(seg.to.x), mm(seg.to.y), mm(width), false);
        if (!line) fail(`${conn.net}: track creation failed`);
        const segment = {primitiveId: line.getState_PrimitiveId(), net: conn.net, layer: seg.layer,
          from: seg.from, to: seg.to, width, units: 'mm'};
        routes.push(segment); pathIds.push(segment.primitiveId);
      }
      for (const v of conn.vias) {
        const via = await eda.pcb_PrimitiveVia.create(conn.net, mm(v.x), mm(v.y),
          mm(VIA_HOLE_MM), mm(VIA_DIAMETER_MM), 2, null, null, false);
        if (!via) fail(`${conn.net}: signal via creation failed at (${v.x},${v.y})`);
        signalVias.push({x: v.x, y: v.y, net: conn.net, primitiveId: via.getState_PrimitiveId(), diameterMm: VIA_DIAMETER_MM, holeMm: VIA_HOLE_MM});
      }
      connections.push({net: conn.net, fromEndpoint: conn.fromEndpoint, toEndpoint: conn.toEndpoint,
        pathMm: conn.pathMm, primitiveIds: pathIds, viaCount: conn.vias.length});
    }
    state.routing = {complete: true, algorithm: 'Bottom-first 0.20mm-grid A* with 2-layer Top-hop fallback & conflict-driven rip-up-and-reorder avoiding Top darkwave copper & NPTH',
      gridMm: GRID_MM, attempts: routingAttempts.length, segmentCount: routes.length, signalViaCount: signalVias.length, signalVias, routes, connections};

    state.stage = 'thermal_and_stitching';
    const thermalResults = [];
    for (const pad of finalPads.filter(item => item.net === 'GND')) {
      const requested = {connectionMethod: 'Divergent', divergenceSpacing: mm(THERMAL_MM),
        divergenceLineWidth: mm(THERMAL_MM), divergenceAngle: 90};
      const result = {endpoint: pad.endpoint, primitiveId: pad.id, centerMm: [pad.x, pad.y],
        requested, requestedMm: {spacing: THERMAL_MM, lineWidth: THERMAL_MM, angle: 90, spokes: 4},
        status: 'UNVERIFIED', visualFourSpokesVerified: false};
      try {
        await eda.pcb_PrimitivePad.modify(pad.id, {heatWelding: requested});
        const readback = await eda.pcb_PrimitivePad.get(pad.id);
        const actual = readback && readback.getState_HeatWelding();
        result.readback = actual;
        const match = actual && actual.connectionMethod === 'Divergent' && near(actual.divergenceSpacing, requested.divergenceSpacing, 0.01) &&
          near(actual.divergenceLineWidth, requested.divergenceLineWidth, 0.01) && actual.divergenceAngle === 90;
        result.status = match ? 'READBACK_MATCH_VISUAL_PENDING' : 'READBACK_MISMATCH';
      } catch (error) { result.error = sourceError(`${pad.endpoint} thermal`, error); result.status = 'API_FAILED'; }
      if (result.status !== 'READBACK_MATCH_VISUAL_PENDING') {
        addGui(`THERMAL_${pad.endpoint}`, 'Set GND thermal relief: 4 spokes, 0.25mm connection width, 0.25mm gap, 90 degrees; inspect filled result.', {center: [pad.x, pad.y]});
      } else addGui(`THERMAL_VISUAL_${pad.endpoint}`, 'Visually verify four actual copper spokes after pour rebuild; API angle alone is not visual proof.', {center: [pad.x, pad.y]});
      thermalResults.push(result);
    }
    state.thermalRelief = {allReadbackMatched: thermalResults.every(r => r.status === 'READBACK_MATCH_VISUAL_PENDING'),
      allVisualFourSpokesVerified: false, pads: thermalResults};

    const stitching = [];
    for (const candidate of LAYOUT.stitchingCandidates) {
      if (!viaSafe(candidate, finalPads, routes, [...signalVias, ...stitching])) continue;
      const via = await eda.pcb_PrimitiveVia.create('GND', mm(candidate[0]), mm(candidate[1]),
        mm(VIA_HOLE_MM), mm(VIA_DIAMETER_MM), 2, null, null, false);
      if (!via) fail(`GND stitching via failed at ${candidate}`);
      const readback = await eda.pcb_PrimitiveVia.get(via.getState_PrimitiveId());
      if (!readback || !near(readback.getState_Diameter() / MIL_PER_MM, VIA_DIAMETER_MM) ||
          !near(readback.getState_HoleDiameter() / MIL_PER_MM, VIA_HOLE_MM)) fail(`via readback mismatch at ${candidate}`);
      stitching.push({x: candidate[0], y: candidate[1], primitiveId: via.getState_PrimitiveId(),
        net: 'GND', diameterMm: VIA_DIAMETER_MM, holeMm: VIA_HOLE_MM});
      if (stitching.length >= 6) break;
    }
    if (stitching.length < 2) fail('fewer than two collision-free GND stitching vias found');
    state.stitchingVias = stitching;

    state.stage = 'ground_pours';
    for (const [designator, rect] of Object.entries({BT1: LAYOUT.fixed.BT1.rect, BZ1: LAYOUT.fixed.BZ1.rect})) {
      const points = [[rect[0], rect[1]], [rect[2], rect[1]], [rect[2], rect[3]], [rect[0], rect[3]]];
      await eda.pcb_PrimitiveRegion.create(BOTTOM, polygonSource(points, true), [6, 7], `${designator}_BODY_NO_FILL_OR_POUR`, mm(0.1), true);
    }
    const visualKeepout = [[10.7, 7.5], [39.3, 7.5], [39.3, 15.7], [10.7, 15.7]];
    await eda.pcb_PrimitiveRegion.create(TOP, polygonSource(visualKeepout, true), [7], 'TOP_MAINWAVE_VISUAL_NO_POUR', mm(0.1), true);
    const pours = [];
    for (const layer of [BOTTOM, TOP]) {
      const polygon = roundedRectSource(0.5, 0.5, 41.5, 23.5, 2.5);
      const pour = await eda.pcb_PrimitivePour.create('GND', layer, polygon, 'solid', false,
        layer === BOTTOM ? 'GND_BOTTOM_NO_SILOS' : 'GND_TOP_ART_RELIEF_NO_SILOS', 5, mm(0.25), false);
      if (!pour) fail(`GND pour creation failed on layer ${layer}`);
      pours.push(pour);
    }
    const rebuilt = await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    const pourResults = [];
    for (const pour of pours) {
      const region = await pour.getCopperRegion();
      pourResults.push({primitiveId: pour.getState_PrimitiveId(), layer: pour.getState_Layer(), net: pour.getState_Net(),
        preserveSilos: pour.getState_PreserveSilos(), fillPresent: !!region,
        pouredPrimitiveId: region ? region.getState_PrimitiveId() : null});
    }
    state.pours = {rebuildReturnedCount: Array.isArray(rebuilt) ? rebuilt.length : null,
      allFillPresent: pourResults.every(p => p.fillPresent), noSilos: pourResults.every(p => p.preserveSilos === false), items: pourResults};

    state.stage = 'ratlines_rules_drc';
    if (!(await eda.pcb_Document.startCalculatingRatline())) fail('startCalculatingRatline failed');
    const ratlines = [];
    let cursor;
    do {
      const page = await eda.pcb_Document.getRatlines({cursor, limit: 200});
      if (!page || !Array.isArray(page.items)) fail('getRatlines returned an unknown shape');
      ratlines.push(...page.items); cursor = page.nextCursor;
      if (!page.hasMore) break;
    } while (cursor);
    state.ratlines = {count: ratlines.length, items: ratlines};

    const ruleConfiguration = await eda.pcb_Drc.getCurrentRuleConfiguration();
    state.rules = {
      applied: false, readbackVerified: false, overwriteAttempted: false,
      originalConfiguration: ruleConfiguration || null,
      requiredMm: {signalWidthMinimum: 0.20, signalClearanceMinimum: 0.20, preferredClearance: 0.25,
        powerWidth: 0.40, viaDiameter: 0.60, viaHole: 0.30, boardCopperMinimum: 0.30,
        boardCopperImplemented: BOARD_COPPER_EDGE_MM, silkWidthMinimum: 0.15},
      reason: 'Public API exposes an opaque config object but no stable field schema. No keys were invented and no unchanged config was misreported as conservative rules.'
    };
    addGui('DRC_RULES', 'In PCB1 Design Rules, set and read back: signal width/clearance >=0.20mm (0.25mm preferred), VCC/GND 0.40mm, via 0.60/0.30mm, copper-board >=0.30mm, silk >=0.15mm; rerun full DRC.', {board: [0, 0, 42, 24]});
    for (const record of components) addGui(`COURTYARD_${record.designator}`,
      `Review actual ${record.designator} footprint courtyard, body, polarity/pin mapping and hand-solder access; Phase-2 envelope is not released CAD.`,
      {anchor: [record.x, record.y], conservativeEnvelope: envelopeFor(record.designator, chosen.assignment)});
    addGui('BATTERY_AND_BUZZER_MECHANICAL', 'Verify battery insertion path, holder tolerance, buzzer sound port/metal-body keepouts and 1:1 Bottom assembly print.',
      {BT1: LAYOUT.fixed.BT1.rect, BZ1: LAYOUT.fixed.BZ1.rect});

    let drc;
    try {
      drc = await eda.pcb_Drc.checkDetailed({includeGroups: true});
    } catch (error) {
      drc = {state: 'incomplete', totalCount: null, failedItems: null, violations: [], error: sourceError('checkDetailed', error)};
    }
    let simpleCheck = null;
    try { simpleCheck = await eda.pcb_Drc.check(true, false, false); }
    catch (error) { simpleCheck = {error: sourceError('check', error)}; }
    state.drc = {detailed: drc, simpleCheck, pass: !!drc && drc.state === 'passed' && drc.totalCount === 0 &&
      drc.failedItems === 0 && Array.isArray(drc.violations) && drc.violations.length === 0};

    state.stage = 'save_and_exports';
    const saveResult = await eda.pcb_Document.save();
    state.save = {returned: saveResult, note: 'true only means the save call reported no error; it is not independent disk-proof'};
    // Use JLCEDA Pro default one-click JLCPCB Gerber+PTH+NPTH export (verified 43.8KB ZIP)
    const gerberFile = await eda.pcb_ManufactureData.getGerberFile('morse-wave-mini-gerber');
    const pdfFile = await eda.pcb_ManufactureData.getPdfFile('morse-wave-mini-pcb', 'paged',
      {displayAttributesAsMenu: true, showOutlineOnly: false});
    state.exports = {
      gerberFileName: gerberFile ? gerberFile.name : null,
      gerberZipBase64: gerberFile ? await fileToBase64(gerberFile, 'Gerber ZIP') : null,
      pdfFileName: pdfFile ? pdfFile.name : null,
      pdfBase64: pdfFile ? await fileToBase64(pdfFile, 'PCB PDF') : null,
      topPreviewBase64: null, bottomPreviewBase64: null, unassignedCurrentViewPngBase64: null,
      previewStatus: 'PENDING_2D_CAPTURE'
    };
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    try {
      await eda.dmt_EditorControl.zoomToAllPrimitives(tabId);
      await sleep(300);
      await eda.pcb_Layer.setLayerVisible([TOP, TOP_SILK, TOP_MASK, BOARD_OUTLINE, MULTI], true);
      await eda.pcb_Layer.selectLayer(TOP);
      await sleep(500);
      const topCanvas = await eda.dmt_EditorControl.getCurrentRenderedAreaImage(tabId);
      if (topCanvas && topCanvas.type === 'image/png' && topCanvas.size > 0) {
        state.exports.topPreviewBase64 = await fileToBase64(topCanvas, 'PCB1 Top 2D view');
      }
      await eda.pcb_Layer.setLayerVisible([BOTTOM, BOTTOM_SILK, 6, BOARD_OUTLINE, MULTI], true);
      await eda.pcb_Layer.selectLayer(BOTTOM);
      await sleep(500);
      const botCanvas = await eda.dmt_EditorControl.getCurrentRenderedAreaImage(tabId);
      if (botCanvas && botCanvas.type === 'image/png' && botCanvas.size > 0) {
        state.exports.bottomPreviewBase64 = await fileToBase64(botCanvas, 'PCB1 Bottom 2D view');
      }
      await eda.pcb_Layer.setLayerVisible();
      await eda.pcb_Layer.selectLayer(BOTTOM);
      state.exports.previewStatus = (state.exports.topPreviewBase64 && state.exports.bottomPreviewBase64)
        ? 'CAPTURED_2D_LAYER_ISOLATED' : 'PARTIAL_2D_CAPTURE';
    } catch (error) {
      state.exports.canvasPreviewError = sourceError('2D layer capture', error);
      try { await eda.pcb_Layer.setLayerVisible(); } catch (_) {}
    }
    if (!state.exports.topPreviewBase64) addGui('PCB_TOP_PREVIEW', 'Render/save the actual PCB1 TOP view as pcb_top_preview.png (>=1200px wide); do not substitute Phase-2 artwork.', {board: [0, 0, 42, 24]});
    if (!state.exports.bottomPreviewBase64) addGui('PCB_BOTTOM_PREVIEW', 'Render/save the actual PCB1 BOTTOM view as pcb_bottom_preview.png (>=1200px wide); check mirrored safety text, polarity, pads and tracks.', {board: [0, 0, 42, 24]});

    state.stage = 'complete_with_release_gates';
    state.constructionComplete = true;
    state.ok = true;
    const automaticEvidencePass = state.drc.pass && state.ratlines.count === 0 && state.pours.allFillPresent && state.pours.noSilos &&
      state.thermalRelief.allReadbackMatched && !!state.exports.gerberZipBase64 && !!state.exports.pdfBase64 &&
      !!state.exports.topPreviewBase64 && !!state.exports.bottomPreviewBase64 && npthValid;
    state.automaticEvidencePass = automaticEvidencePass;
    state.pass = automaticEvidencePass && state.rules.applied && state.rules.readbackVerified &&
      state.thermalRelief.allVisualFourSpokesVerified && state.guiTakeover.length === 0;
    state.releaseReady = state.pass;
    state.note = 'Real construction evidence only. Run run_pcb_verify.py --result; unresolved GUI/rules/preview/thermal-visual gates forbid fabrication release.';
    return state;
  } catch (error) {
    const message = error && error.message ? error.message : String(error);
    if (message.startsWith('SAFE_ABORT:')) throw error;
    state.ok = false;
    state.pass = false;
    state.releaseReady = false;
    state.errors.push(message);
    state.failureStage = state.stage;
    state.note = 'Build failed closed. Do not fabricate. Inspect target PCB partial edits if modifiedTarget=true; no rollback is claimed.';
    return state;
  }
})();
