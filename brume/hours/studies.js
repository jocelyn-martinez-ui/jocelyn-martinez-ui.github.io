const brumeStudies = {
  "ivory": {
    "name": "Ivory",
    "code": "BR-02",
    "signature": "morning",
    "views": {
      "morning": {
        "alt": "Window reflections on a milky ivory dome above a pale fluted glass foot and gray stone ledge.",
        "copy": "A window reflection marks the left curve of the opal dome. The stone underneath stays cool gray."
      },
      "afternoon": {
        "alt": "Ivory table light with a cream-colored dome and bright bands of afternoon light on the stone.",
        "copy": "A stripe of sun crosses the stone. The ivory foot turns cream along its raised ribs."
      },
      "evening": {
        "alt": "Illuminated ivory dome and ribbed foot above a small pool of light on stone.",
        "copy": "The dome glows evenly. Light gathers beneath the foot, separating it from the dark wall."
      }
    }
  },
  "amber": {
    "name": "Amber",
    "code": "BR-03",
    "signature": "afternoon",
    "views": {
      "morning": {
        "alt": "Tea-colored clear glass dome with a white window reflection and gray wall visible through it.",
        "copy": "The gray wall is visible through the dome. A white window reflection catches its left edge."
      },
      "afternoon": {
        "alt": "Honey-colored light around the amber glass foot with a long diagonal shadow to the right.",
        "copy": "The foot sends a honey-colored streak across the stone beside its long afternoon shadow."
      },
      "evening": {
        "alt": "Lit amber lamp with a dark translucent dome, bright ribs and a warm patch on the stone.",
        "copy": "A fine line of light sits under the dark amber dome. The glass ribs catch the brightest reflections."
      }
    }
  },
  "plum": {
    "name": "Plum",
    "code": "BR-01",
    "signature": "evening",
    "views": {
      "morning": {
        "alt": "Dark wine-colored table lamp, with a window reflected in the smooth dome.",
        "copy": "A bright window reflection traces the plum dome. The foot reads as a darker band of wine."
      },
      "afternoon": {
        "alt": "Wine-colored glass catching afternoon light above a long shadow across the stone.",
        "copy": "Sunlight brings a red edge into the foot and throws a long shadow across the ledge."
      },
      "evening": {
        "alt": "Deep plum dome with a narrow light under its rim and copper-red highlights on the ribbed foot.",
        "copy": "The broad dome stays a deep oxblood. A narrow band beneath it picks out the collar and the fluting."
      }
    }
  }
};

// Observations describe frames in the matched register. Each pair follows rim, foot.
const brumeDetails = {
  ivory: {
    morning: ["A pale window reflection follows the outside curve. The lower edge stays milky white.", "The ribs show as soft gray seams against the pale glass."],
    afternoon: ["The sun warms the left edge of the dome. The bottom lip holds a nearly continuous line.", "Cream highlights pick out the raised ribs while their grooves remain in shade."],
    evening: ["The softly lit rim is wider and lighter than the collar below it.", "Light gathers inside the opal foot. Its fluting reads as pale vertical shadows."]
  },
  amber: {
    morning: ["The gray room shows through the honey tint above the slim horizontal rim.", "The grooves break the view of the wall into narrow vertical strips."],
    afternoon: ["A dark line closes the dome against the wall. The bright window sits above it.", "Sun catches the lower ribs and continues past the glass as bands on the stone."],
    evening: ["The underside of the dome lights up in a narrow amber arc.", "Light catches the shoulders of the foot and draws gold lines down the ribs."]
  },
  plum: {
    morning: ["A bright window sits on the dark curved glass. The lower lip nearly merges with the wall.", "The dark ribs hold their outline. Only a few ridges reflect the window."],
    afternoon: ["The passing sun reveals a red edge along the wine-colored glass.", "A line of warm highlights separates the flutes on the shaded body."],
    evening: ["The luminous underside meets the dark dome at a sharp horizontal edge.", "Copper-colored stripes run between the dark channels. The brightest marks sit at the shoulders."]
  }
};
