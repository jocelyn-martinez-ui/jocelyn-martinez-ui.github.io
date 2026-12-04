"use strict";

(() => {
  const find = id => document.getElementById(id);
  const form = find("gift-form");

  const presets = ["25", "50", "100"];
  const fundDescriptions = {
    scholarships: "Annual gifts to the Hope Fund support student scholarships.",
    academic: "An illustrative designation for learning opportunities such as student research.",
    community: "An illustrative designation for programs that bring the campus community together."
  };
  const usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
  const wholeUsd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
  const formatMoney = cents => (cents % 100 ? usd : wholeUsd).format(cents / 100);

  function amountInCents(input) {
    if (!/^\d{1,5}(?:\.\d{1,2})?$/.test(input)) return null;
    const [dollars, cents = ""] = input.split(".");
    const total = Number(dollars) * 100 + Number(cents.padEnd(2, "0"));
    return total >= 100 && total <= 1000000 ? total : null;
  }

  function record(name, fields) {
    document.dispatchEvent(new CustomEvent(name, { bubbles: true, detail: { demo: true, ...fields } }));
  }

  const giftKey = "room-to-learn.demo-gift";
  const fundNames = {
    scholarships: "the Hope Fund for student scholarships",
    academic: "academic opportunities",
    community: "the campus community"
  };
  function readGift() {
    try {
      const gift = JSON.parse(sessionStorage.getItem(giftKey));
      if (gift && Number.isInteger(gift.cents) && gift.cents >= 100 && gift.cents <= 1000000 &&
          Object.hasOwn(fundNames, gift.fund) && ["monthly", "once"].includes(gift.frequency)) return gift;
    } catch { /* Storage can be unavailable in a private or embedded preview. */ }
    return null;
  }
  function rememberGift(gift) {
    try {
      if (gift) sessionStorage.setItem(giftKey, JSON.stringify(gift));
      else sessionStorage.removeItem(giftKey);
    } catch { /* The receipt on the form still works without storage. */ }
  }

  const note = find("gift-note");
  if (note) {
    const gift = readGift();
    if (gift) {
      const cadence = gift.frequency === "monthly" ? "Monthly" : "One-time";
      note.textContent = cadence + " gift preview · " + formatMoney(gift.cents) + " for " + fundNames[gift.fund] + ".";
      note.hidden = false;
      if (gift.fund !== "scholarships") {
        find("thanks-body").textContent = gift.fund === "academic"
          ? "Thank you for choosing academic opportunities in this preview. A student’s curiosity needs a place to begin and someone willing to take their question seriously."
          : "Thank you for choosing campus community in this preview. A reading, a conversation and an open seat at a table give students a place to belong.";
      }
    }
  }
  const rsvp = find("rsvp-form");
  if (rsvp) {
    const result = find("rsvp-result");
    find("rsvp-controls").disabled = false;
    rsvp.addEventListener("submit", event => {
      event.preventDefault();
      const online = rsvp.elements.attendance.value === "online";
      find("rsvp-copy").textContent = online
        ? "Your fictional guest would join Field Notes online. In a live event, a confirmation would include the viewing link."
        : "Your fictional guest would attend Field Notes on campus. In a live event, a confirmation would include the room and arrival details.";
      rsvp.hidden = true;
      result.hidden = false;
      find("rsvp-heading").focus();
      record("demo_event_rsvp", { attendance: online ? "online" : "in-person" });
    });
    find("edit-rsvp").addEventListener("click", () => {
      result.hidden = true;
      rsvp.hidden = false;
      rsvp.querySelector("input:checked").focus();
    });
  }
  if (!form) return;

  const controls = find("gift-controls");
  const fund = find("gift-fund");
  const custom = find("custom-amount");
  const error = find("amount-error");
  const review = find("gift-review");
  const receipt = find("gift-receipt");
  const step = find("gift-step");
  let started = false;
  let pendingGift = null;

  function giftStarted() {
    if (started) return;
    started = true;
    record("demo_gift_start", { fund: fund.value, frequency: form.elements.frequency.value });
  }

  function clearAmountError() {
    custom.removeAttribute("aria-invalid");
    error.textContent = "";
    error.hidden = true;
  }

  function showOptions() {
    const isCustom = form.elements.amount.value === "other";
    custom.disabled = !isCustom;
    find("custom-wrap").hidden = !isCustom;
    find("fund-help").textContent = fundDescriptions[fund.value];
    clearAmountError();
  }

  function applyPreset() {
    const query = new URLSearchParams(location.search);
    const requestedFund = query.get("fund");
    if (Object.hasOwn(fundDescriptions, requestedFund)) fund.value = requestedFund;
    const frequency = query.get("frequency");
    if (frequency === "monthly" || frequency === "once") form.elements.frequency.value = frequency;
    const raw = query.get("amount") || "";
    const cents = amountInCents(raw);
    if (cents !== null) {
      const amount = String(cents / 100);
      if (presets.includes(amount)) form.elements.amount.value = amount;
      else {
        form.elements.amount.value = "other";
        custom.value = amount;
      }
    }
  }

  function setView(view) {
    form.hidden = view !== "form";
    review.hidden = view !== "review";
    receipt.hidden = view !== "receipt";
    const labels = { form: "1 of 3 · Details", review: "2 of 3 · Review", receipt: "3 of 3 · Complete" };
    step.textContent = labels[view];
    if (view === "form") form.querySelector("input[name=frequency]:checked").focus();
    if (view === "review") find("review-heading").focus();
    if (view === "receipt") find("receipt-heading").focus();
  }

  applyPreset();
  controls.disabled = false;
  showOptions();
  form.addEventListener("input", giftStarted);
  form.addEventListener("change", event => {
    if (event.target.name === "fund") {
      record("demo_designation_select", { fund: fund.value });
      find("fund-help").textContent = fundDescriptions[fund.value];
    }
    if (event.target.name === "amount") showOptions();
  });
  custom.addEventListener("input", clearAmountError);

  form.addEventListener("submit", event => {
    event.preventDefault();
    if (form.hidden) return;
    giftStarted();
    const amount = form.elements.amount.value;
    const cents = amountInCents(amount === "other" ? custom.value : amount);
    if (cents === null) {
      error.textContent = "Enter an amount from $1 to $10,000 with up to two decimal places.";
      error.hidden = false;
      custom.setAttribute("aria-invalid", "true");
      custom.focus();
      return;
    }
    pendingGift = {
      cents,
      fund: fund.value,
      label: fund.selectedOptions[0].textContent.split(" · Demo option")[0],
      frequency: form.elements.frequency.value
    };
    const monthly = pendingGift.frequency === "monthly";
    document.querySelector('[data-copy="review-amount"]').textContent = formatMoney(cents);
    document.querySelector('[data-copy="review-frequency"]').textContent = monthly ? "Monthly" : "One time";
    document.querySelector('[data-copy="review-fund"]').textContent = pendingGift.label;
    find("review-help").textContent = monthly
      ? "Twelve monthly gifts at this amount would total " + formatMoney(cents * 12) + ". This preview sets up no recurring charges."
      : "This preview confirms one simulated gift. No payment is taken.";
    setView("review");
  });

  find("edit-gift").addEventListener("click", () => {
    pendingGift = null;
    setView("form");
  });
  find("confirm-gift").addEventListener("click", () => {
    if (!pendingGift || review.hidden) return;
    const { cents, fund: designation, label, frequency } = pendingGift;
    pendingGift = null;
    record("demo_gift_complete", { amount: cents / 100, currency: "USD", fund: designation, frequency });
    rememberGift({ cents, fund: designation, frequency });
    const cadence = frequency === "monthly" ? "monthly" : "one-time";
    find("receipt-copy").textContent = "Your " + cadence + " gift preview was " + formatMoney(cents) + " for " + label + ".";
    setView("receipt");
  });
  find("new-gift").addEventListener("click", () => {
    form.reset();
    rememberGift(null);
    pendingGift = null;
    started = false;
    showOptions();
    setView("form");
  });

  document.querySelectorAll("details[data-story]").forEach(story => {
    story.addEventListener("toggle", () => {
      if (story.open) record("demo_story_open", { story: story.dataset.story });
    });
  });

  const signup = find("newsletter-form");
  const topic = find("newsletter-topic");
  const consent = find("newsletter-consent");
  const consentError = find("consent-error");
  const signupResult = find("signup-result");
  find("newsletter-controls").disabled = false;
  function clearConsentError() {
    consent.removeAttribute("aria-invalid");
    consentError.textContent = "";
    consentError.hidden = true;
  }
  consent.addEventListener("change", clearConsentError);
  signup.addEventListener("submit", event => {
    event.preventDefault();
    if (signup.hidden) return;
    if (!consent.checked) {
      consentError.textContent = "Choose the simulated opt-in before you preview this signup.";
      consentError.hidden = false;
      consent.setAttribute("aria-invalid", "true");
      consent.focus();
      return;
    }
    record("demo_newsletter_signup", { preference: topic.value, consent: true });
    find("signup-copy").textContent = "The fictional reader selected “" + topic.selectedOptions[0].textContent + ".” No email was sent.";
    signup.hidden = true;
    signupResult.hidden = false;
    find("signup-heading").focus();
  });
  find("edit-signup").addEventListener("click", () => {
    signupResult.hidden = true;
    signup.hidden = false;
    clearConsentError();
    topic.focus();
  });
})();
