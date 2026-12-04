/* Calculations shared by the report and the verification script. */
(function (root) {
  "use strict";
  function sum(rows, field) {
    return rows.reduce((total, row) => total + row[field], 0);
  }
  function unique(rows, field) {
    return new Set(rows.map(row => row[field])).size;
  }
  function rate(numerator, denominator) {
    return denominator ? numerator / denominator : null;
  }
  function slice(data, week, channel) {
    const period = row => week === "all" || row.week === Number(week);
    const included = row => period(row) && (channel === "all" || row.channel === channel);
    const traffic = data.traffic.filter(included);
    const gifts = data.gifts.filter(included);
    const mail = channel === "all" || channel === "Email" ? data.mail.filter(period) : [];
    const firstIds = new Set(data.donors.map(row => row.first_lifetime_gift_id).filter(Boolean));
    const tracked = gifts.filter(row => row.channel !== "Direct or untagged");
    const donors = unique(gifts, "sample_donor_id");
    const recurring = unique(gifts.filter(gift => gift.frequency === "monthly"), "sample_donor_id");
    return {
      sessions: sum(traffic, "sessions"),
      engaged: sum(traffic, "engaged_sessions"),
      starts: sum(traffic, "gift_starts"),
      completed: unique(gifts, "sample_session_id"),
      gifts: gifts.length, donors, recurring,
      newDonors: gifts.filter(row => firstIds.has(row.sample_gift_id)).length,
      giving: sum(gifts, "amount_usd"), attributed: sum(tracked, "amount_usd"),
      trackedGifts: tracked.length,
      attempted: sum(mail, "attempted"), delivered: sum(mail, "delivered"),
      clickers: sum(mail, "unique_clickers"), unsubscribes: sum(mail, "unsubscribes")
    };
  }
  function retention(data) {
    const previous = data.donors.filter(row => row.prior_comparable_appeal === 1);
    const currentIds = new Set(data.gifts.map(row => row.sample_donor_id));
    const retained = previous.filter(row => currentIds.has(row.sample_donor_id)).length;
    return {retained, eligible: previous.length, rate: rate(retained, previous.length)};
  }
  function experiment(data) {
    const arms = data.mail.filter(row => row.mailing === "Annual giving launch" && row.arm)
      .sort((a, b) => a.arm.localeCompare(b.arm));
    const rates = arms.map(row => row.unique_clickers / row.delivered);
    const lift = rates[1] - rates[0];
    const variance = rates.reduce((value, p, index) => value + p * (1 - p) / arms[index].delivered, 0);
    const halfWidth = 1.96 * Math.sqrt(variance);
    const unsubDelta = arms[1].unsubscribes / arms[1].delivered - arms[0].unsubscribes / arms[0].delivered;
    return {arms, rates, lift, interval: [lift - halfWidth, lift + halfWidth], unsubDelta};
  }
  root.HopeReport = {slice, retention, experiment, rate};
})(globalThis);
