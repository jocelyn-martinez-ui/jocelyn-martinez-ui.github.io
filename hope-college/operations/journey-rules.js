/* Portfolio simulation. Each run starts from a fictional profile and an empty event ledger. */
(function (root) {
  "use strict";
  const profiles = {
    june: {name: "June", descriptor: "Alum who reads campus news", relationship: "alumni", interest: "academic", home: "giving", gifts: 0},
    morgan: {name: "Morgan", descriptor: "New community subscriber", relationship: "community", interest: "scholarships", home: "welcome", gifts: 0, confirmedToday: true},
    avery: {name: "Avery", descriptor: "First-time scholarship donor", relationship: "community", interest: "scholarships", home: "first", gifts: 1, lastGift: 0, priorYearGifts: 1, giftEvent: true},
    noor: {name: "Noor", descriptor: "Returning annual donor", relationship: "alumni", interest: "academic", home: "thanks", gifts: 3, lastGift: 0, priorYearGifts: 2, giftEvent: true},
    robin: {name: "Robin", descriptor: "Parent who follows campus life", relationship: "family", interest: "community", home: "giving", gifts: 0},
    wren: {name: "Wren", descriptor: "Monthly scholarship supporter", relationship: "family", interest: "scholarships", home: "thanks", gifts: 8, lastGift: 0, priorYearGifts: 8, giftEvent: true, recurring: true},
    sam: {name: "Sam", descriptor: "Supporter with a gap in giving", relationship: "alumni", interest: "scholarships", home: "lapsed", gifts: 2, lastGift: 420},
    marin: {name: "Marin", descriptor: "Attended the alumni gathering", relationship: "alumni", interest: "community", home: "event", gifts: 0, attended: true},
    ellis: {name: "Ellis", descriptor: "Regular one-time giver", relationship: "community", interest: "academic", home: "monthly", gifts: 4, lastGift: 64, priorYearGifts: 3}
  };
  const funds = {
    academic: {title: "Academic opportunities", story: "a field note about time for research", thanks: "the room a gift can make for a question worth pursuing"},
    scholarships: {title: "Scholarships", story: "a short explanation of scholarship support", thanks: "the time and choices a scholarship can open up"},
    community: {title: "Campus life", story: "a dispatch from a shared campus space", thanks: "the moments of belonging that happen between classes"}
  };
  function checkpoint(day, clock, title, kind, template, message, condition) {
    return {day, clock, title, kind, template, message, condition};
  }
  const workflows = {
    welcome: {
      title: "New subscriber welcome", entry: "A new subscription is confirmed and lifetime giving is zero.",
      trigger: "Confirmed subscription", note: "The first letter sets expectations. The second follows the topic the reader chose.",
      qualify: p => p.confirmedToday && !p.gifts,
      steps: [
        checkpoint(0, "On confirmation", "Welcome and reading preferences", "editorial", "launch",
          p => "Send a welcome to the campus giving series. Offer " + funds[p.interest].story + " and a way to choose future topics."),
        checkpoint(3, "10 a.m.", "An introduction to the reader’s interest", "editorial", "scholarships",
          p => "Use the " + funds[p.interest].title.toLowerCase() + " module. Invite the reader to explore how the fund works.",
          s => s.newGift ? "A first gift moves this reader into donor stewardship." : "")
      ]
    },
    first: {
      title: "First-time donor stewardship", entry: "A settled first lifetime gift enters the workflow once.",
      trigger: "First gift recorded", note: "The gift also triggers one appreciation message in the post-donation flow. Stewardship starts a week later.",
      qualify: p => p.giftEvent && p.gifts === 1,
      steps: [
        checkpoint(7, "10 a.m.", "Explain what the fund supports", "editorial", "scholarships",
          p => "Thank the donor for choosing " + funds[p.interest].title.toLowerCase() + ". Share " + funds[p.interest].story + " with a reading link."),
        checkpoint(21, "10 a.m.", "Ask what they would like to hear", "editorial", "alumni",
          p => "Offer " + p.name + " a choice of scholarship, academic and campus-life updates. Leave the donation button out of this touch.",
          s => s.newGift || s.monthlyStart ? "The next gift starts a new appreciation event. This first-gift series exits." : "")
      ]
    },
    giving: {
      title: "Giving Day reminders", entry: "The campaign window opens for a known prospect or past supporter. Each message then checks current consent.",
      trigger: "Giving Day calendar", note: "Giving Day falls on Thursday of the fourth sample week. The final reminder stays inside that day.",
      qualify: () => true,
      steps: [
        checkpoint(0, "W3 Thu · 10 a.m.", "Introduce the giving window", "appeal", "giving-day",
          p => p.relationship === "alumni" ? "Lead with a place the reader remembers. Invite alumni to revisit the opportunities available to students today."
            : p.relationship === "family" ? "Lead with a family’s interest in the student experience and show the scholarship designation."
            : "Introduce the Hope Fund and give the reader a clear choice of interests."),
        checkpoint(7, "W4 Thu · 4 p.m.", "The Giving Day reminder", "appeal", "reminder",
          p => "Keep one link to the giving form and carry forward the " + funds[p.interest].title.toLowerCase() + " interest.")
      ]
    },
    thanks: {
      title: "Post-donation appreciation", entry: "A settled gift arrives with a unique event ID.",
      trigger: "Gift settled", note: "This courtesy email sits outside formal receipts. A monthly installment and a one-time gift receive different copy.",
      qualify: p => p.giftEvent,
      steps: [
        checkpoint(0, "On gift settlement", "One acknowledgment per gift", "appreciation", "thank-you",
          p => p.recurring ? "Acknowledge another month of support. The closing link opens a reading note rather than a repeat invitation."
            : p.gifts === 1 ? "Welcome a first-time donor. Name the fund and thank them for making room for a student."
            : "Recognize the donor’s return, mention the chosen fund and link to a reading note."),
        checkpoint(14, "10 a.m.", "A note tied to the designation", "editorial", "scholarships",
          p => "Send a short note about " + funds[p.interest].thanks + ". The only next step is to read.",
          s => s.profile.gifts === 1 ? "The first-time stewardship branch already owns this follow-up." :
            s.newGift || s.monthlyStart ? "A newer gift owns the next acknowledgment. Release this older follow-up." : "")
      ]
    },
    lapsed: {
      title: "Lapsed donor re-engagement", entry: "At least 365 days have passed since a gift and no recurring plan is active.",
      trigger: "Daily inactivity check", note: "Reopen with news about the subject the donor cared about. A later invitation depends on continued eligibility.",
      qualify: p => p.gifts > 0 && p.lastGift >= 365 && !p.recurring,
      steps: [
        checkpoint(0, "10 a.m.", "Reconnect through a reading note", "editorial", "alumni",
          p => "Lead with " + funds[p.interest].story + ". Give the reader a simple way to change or leave the series."),
        checkpoint(10, "10 a.m.", "Invite a return to giving", "appeal", "returning",
          p => "Offer a single one-time giving link in the " + funds[p.interest].title.toLowerCase() + " edition.")
      ]
    },
    event: {
      title: "Alumni event follow-up", entry: "Attendance is recorded for a completed event. Each follow-up checks email consent.",
      trigger: "Attendance reconciled", note: "Attendance supplies context for the message. Email consent is checked independently.",
      qualify: p => p.attended,
      steps: [
        checkpoint(1, "10 a.m.", "Send the event reading list", "editorial", "alumni",
          () => "Thank attendees for coming and send the reading list from the alumni event. The link opens the alumni edition."),
        checkpoint(9, "10 a.m.", "Follow the reader’s interest", "editorial", "scholarships",
          p => "Offer " + funds[p.interest].story + " to readers who clicked the reading list.",
          s => !s.clicked ? "The reading-list link has no click. End after the event recap." : "")
      ]
    },
    monthly: {
      title: "Recurring giving invitation", entry: "Two or more one-time gifts in the past year, and the last gift is at least 30 days old.",
      trigger: "Monthly eligibility check", note: "A second explanation goes only to people who explored the first invitation. Enrollment ends all monthly asks.",
      qualify: p => !p.recurring && p.priorYearGifts >= 2 && p.lastGift >= 30 && p.lastGift < 365,
      steps: [
        checkpoint(0, "10 a.m.", "Explain a monthly commitment", "appeal", "monthly",
          p => "Show how a monthly gift works for " + funds[p.interest].title.toLowerCase() + " and keep the frequency choice explicit."),
        checkpoint(14, "10 a.m.", "Answer a question about frequency", "appeal", "monthly",
          () => "Explain that the donor chooses the monthly amount. Offer one link back to the frequency selector.",
          s => !s.clicked ? "The first invitation has no click. End the series after one ask." : "")
      ]
    }
  };
  const changes = {
    none: "Keep the original profile",
    gift: "Complete a new one-time gift",
    monthly: "Start monthly giving",
    click: "Click the first reading or campaign link",
    optout: "Withdraw email consent",
    bounce: "Record a hard bounce"
  };
  function segments(p) {
    const labels = [];
    if (!p.gifts) labels.push("Prospective donor");
    if (p.gifts === 1 && p.lastGift <= 30) labels.push("First-time donor");
    if (p.gifts >= 2) labels.push("Returning donor");
    if (p.relationship === "alumni") labels.push("Alumni");
    if (p.relationship === "family") labels.push("Parents and families");
    if (p.recurring) labels.push("Recurring supporter");
    if (p.lastGift >= 365) labels.push("Lapsed donor");
    if (p.attended) labels.push("Event participant");
    return labels;
  }
  function evaluate(profileId, workflowId, options) {
    const p = profiles[profileId], flow = workflows[workflowId];
    const entry = Boolean(flow.qualify(p));
    const state = {
      profile: p, consent: options.consent !== false, deliverable: true,
      pauseAsks: Boolean(options.pauseAsks), recurring: Boolean(p.recurring),
      newGift: false, monthlyStart: false, clicked: false,
      lastGiftDay: Number.isFinite(p.lastGift) ? -p.lastGift : -Infinity,
      recentMessages: options.atCap ? [-3, -1] : []
    };
    const ledger = new Set();
    const deliveryLedger = new Set();
    const eventKey = profileId + "/" + workflowId + "/sample-event-01";
    function admit(key) {
      if (ledger.has(key)) return false;
      ledger.add(key);
      return true;
    }
    if (entry) admit(eventKey);
    const repeated = Boolean(entry && options.replay && !admit(eventKey));
    const rows = [];
    if (!entry) return {entry, rows, repeated, key: eventKey};

    function decision(step) {
      if (!state.consent) return ["held", "Email consent is unavailable. Suppress all portfolio marketing."];
      if (!state.deliverable) return ["held", "The address has a hard bounce. Suppress delivery."];
      if (step.kind === "appeal") {
        if (state.pauseAsks) return ["held", "The profile requests updates without fundraising asks."];
        if (state.recurring) return ["held", "An active monthly commitment suppresses campaign appeals."];
        if (step.day - state.lastGiftDay < 14) return ["held", "A gift falls inside the 14-day ask pause. Route the gift to appreciation."];
        if (state.newGift && (workflowId === "giving" || workflowId === "lapsed" || workflowId === "monthly"))
          return ["exit", "This person has given during the sequence. Close the original appeal."];
      }
      const exitReason = step.condition ? step.condition(state) : "";
      if (exitReason) return ["exit", exitReason];
      const recent = state.recentMessages.filter(day => day > step.day - 7 && day <= step.day);
      if (step.kind !== "appreciation" && recent.length >= 2)
        return ["held", "Two marketing contacts already fall inside the previous seven days. Drop this checkpoint."];
      return ["ready", step.message(p)];
    }
    function apply(change, when) {
      if (change === "gift" || change === "monthly") {
        state.lastGiftDay = when;
        state.newGift = true;
      }
      if (change === "monthly") { state.recurring = true; state.monthlyStart = true; }
      if (change === "optout") state.consent = false;
      if (change === "bounce") state.deliverable = false;
      if (change === "click") state.clicked = true;
    }
    flow.steps.forEach((step, ix) => {
      if (ix === 1) {
        const change = options.change || "none";
        // A simulated click can only follow a first message that was admitted.
        if (change !== "click" || rows[0].status === "ready") apply(change, flow.steps[0].day + 0.25);
      }
      const deliveryKey = eventKey + "/" + ix;
      let [status, reason] = decision(step);
      if (status === "ready" && deliveryLedger.has(deliveryKey)) {
        status = "held"; reason = "This event and message have already been processed.";
      }
      if (status === "ready") {
        state.recentMessages.push(step.day);
        deliveryLedger.add(deliveryKey);
      }
      rows.push({step, status, reason});
    });
    return {entry, rows, repeated, key: eventKey};
  }
  root.HopeJourneys = {profiles, funds, workflows, changes, segments, evaluate};
})(globalThis);
