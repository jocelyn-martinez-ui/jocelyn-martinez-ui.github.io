(function () {
  "use strict";
  const data = globalThis.HopeReportData;
  const model = globalThis.HopeReport;
  const el = id => document.getElementById(id);
  const money = value => new Intl.NumberFormat("en-US", {style:"currency", currency:"USD", maximumFractionDigits:0}).format(value);
  const integer = value => value.toLocaleString("en-US");
  const percent = (a,b,digits=1) => b ? (100 * a / b).toFixed(digits) + "%" : "N/A";
  const pp = value => (value < 0 ? "−" : "+") + (Math.abs(value) * 100).toFixed(2);
  function tag(name, value, className) {
    const element = document.createElement(name);
    if (value !== undefined) element.textContent = value;
    if (className) element.className = className;
    return element;
  }
  function metrics(place, rows) {
    place.replaceChildren(...rows.map(([label,value,note]) => {
      const wrap = tag("div"), dd = tag("dd");
      dd.append(tag("span", value, "metric-value"), tag("span", note, "metric-note"));
      wrap.append(tag("dt", label), dd);
      return wrap;
    }));
  }
  function ratio(n,d) { return integer(n) + " of " + integer(d); }
  function pairs(place, rows) {
    place.replaceChildren(...rows.map(([name,value]) => {
      const div = tag("div"); div.append(tag("dt",name),tag("dd",value)); return div;
    }));
  }
  function render() {
    const period = el("period").value, channel = el("channel").value, compare = el("compare").value;
    const r = model.slice(data, period, channel);
    const channelName = channel === "all" ? "all channels" : channel;
    const weekName = period === "all" ? "All four weeks" : "Week " + period;
    el("filter-status").textContent = weekName + ", " + channelName + ". " + r.gifts + " gifts and " + money(r.attributed) + " attributed.";
    el("revenue").textContent = money(r.attributed);
    el("revenue-note").textContent = integer(r.trackedGifts) + (r.trackedGifts === 1 ? " gift" : " gifts") + " from tagged campaign sessions. USD.";
    const series = [1,2,3,4].map(week => model.slice(data,week,channel).attributed);
    const max = Math.max(1,...series);
    el("series-caption").textContent = "Attributed revenue by sample week · " + channelName + (period === "all" ? "" : " · week " + period + " selected");
    el("series").replaceChildren(...series.map((v,i) => {
      const active = period === "all" || Number(period) === i + 1;
      const li = tag("li", undefined, active ? "active" : ""), stick = tag("span",undefined,"stick");
      stick.style.setProperty("--height", (100 * v / max).toFixed(2) + "%");
      if (v === 0) stick.style.minHeight = "0";
      stick.setAttribute("aria-hidden","true");
      li.append(tag("strong",money(v)), stick, tag("span","Wk " + (i+1),"week-label"));
      return li;
    }));
    metrics(el("giving-metrics"), [
      ["Donation conversion",percent(r.completed,r.sessions),ratio(r.completed,r.sessions) + " sessions"],
      ["Donor acquisition",integer(r.newDonors),"First lifetime gifts in this selection"],
      ["Recurring participation",percent(r.recurring,r.donors),ratio(r.recurring,r.donors) + " donors"],
      ["Average gift",r.gifts ? (r.giving / r.gifts).toLocaleString("en-US",{style:"currency",currency:"USD"}) : "N/A",money(r.giving) + " over " + integer(r.gifts) + " gifts"]
    ]);
    const channels = channel === "all" ? data.channels : [channel];
    const rows = channels.map(name => [name,model.slice(data,period,name)]);
    const comparison = x => {
      if (compare === "giving") return x.giving;
      return model.rate(compare === "conversion" ? x.completed : x.engaged, x.sessions) || 0;
    };
    const largest = Math.max(...rows.map(([,s])=>comparison(s)),0.001);
    el("compare-label").textContent = {giving:"Gift value", conversion:"Conversion", engagement:"Engagement"}[compare];
    el("channel-rows").replaceChildren(...rows.map(([name,s]) => {
      const tr = tag("tr"), th=tag("th",name); th.scope="row";
      const cell=tag("td",undefined,"chart-cell"), track=tag("span",undefined,"bar-track"), fill=tag("i");
      if (name==="Direct or untagged") fill.className="unassigned";
      fill.style.setProperty("--width", (comparison(s) / largest * 100) + "%");
      track.setAttribute("aria-hidden","true"); track.append(fill); cell.append(track);
      const value=compare === "giving" ? money(s.giving) : percent(compare === "conversion" ? s.completed : s.engaged,s.sessions);
      tr.append(th,cell,tag("td",value),tag("td",integer(s.gifts)),tag("td",integer(s.sessions))); return tr;
    }));
    el("reconcile").textContent = money(r.attributed) + " tagged + " + money(r.giving - r.attributed) +
      " direct or untagged = " + money(r.giving) + " total modeled giving in this selection. Attribution describes the visit; it cannot establish causation.";
    const noMail = "Email channel only";
    metrics(el("mail-metrics"),[
      ["Delivery rate",percent(r.delivered,r.attempted),r.attempted ? ratio(r.delivered,r.attempted) + " attempts" : noMail],
      ["Unique click-through",percent(r.clickers,r.delivered,2),r.delivered ? ratio(r.clickers,r.delivered) + " delivered" : noMail],
      ["Unsubscribe rate",percent(r.unsubscribes,r.delivered,2),r.delivered ? ratio(r.unsubscribes,r.delivered) + " delivered" : noMail],
      ["Website engagement",percent(r.engaged,r.sessions),ratio(r.engaged,r.sessions) + " sessions"]
    ]);
    pairs(el("funnel"), [["Landing sessions",integer(r.sessions)],["Sessions with a gift start",integer(r.starts)],
      ["Sessions with a completed gift",integer(r.completed)],["Completion among starts",percent(r.completed,r.starts)]]);
    el("engagement-note").textContent = percent(r.engaged,r.sessions) + " engaged for " + channelName + " in the selected period. A campaign email click and a website session use different counting rules.";
  }
  function fixedComparisons() {
    const cohort=model.retention(data), test=model.experiment(data);
    el("retention").textContent=percent(cohort.retained,cohort.eligible);
    el("retention-note").textContent = ratio(cohort.retained,cohort.eligible) + " donors from the prior comparable appeal gave again in this four-week sample.";
    test.arms.forEach((arm,i) => {
      el(i ? "arm-b" : "arm-a").textContent=percent(arm.unique_clickers,arm.delivered,2) + " unique CTR · " + ratio(arm.unique_clickers,arm.delivered) +
        " delivered · " + arm.unsubscribes + " unsubscribed.";
    });
    el("ab-conclusion").textContent = "B leads by " + pp(test.lift) + " percentage points. The approximate 95% interval spans " +
      pp(test.interval[0]) + " to " + pp(test.interval[1]) + " points. It includes zero, so retain the control and repeat the test with a larger audience.";
  }
  for (const id of ["period","channel","compare"]) el(id).addEventListener("change", render);
  fixedComparisons(); render();
})();
