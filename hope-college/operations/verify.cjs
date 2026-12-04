/* Reproduce eligibility and report checks with Node.js after extracting the handoff. */
"use strict";
const assert = require("node:assert/strict");
require("./journey-rules.js");
require("./report-model.js");
require("./data/report-data.js");
const j=globalThis.HopeJourneys, r=globalThis.HopeReport, d=globalThis.HopeReportData;
const status = (profile, flow, opts = {}) => j.evaluate(profile, flow, opts).rows.map(row => row.status);
assert.deepEqual(status("june","giving"), ["ready","ready"]);
assert.deepEqual(status("june","giving",{change:"gift"}), ["ready","held"]);
assert.deepEqual(status("june","giving",{change:"optout"}), ["ready","held"]);
assert.deepEqual(status("june","giving",{change:"bounce"}), ["ready","held"]);
assert.deepEqual(status("june","giving",{atCap:true}), ["held","ready"]);
assert.deepEqual(status("june","giving",{pauseAsks:true}), ["held","held"]);
assert.deepEqual(status("june","giving",{consent:false}), ["held","held"]);
assert.deepEqual(status("avery","thanks"),["ready","exit"]);
assert.deepEqual(status("avery","first"),["ready","ready"]);
assert.equal(j.evaluate("avery","first",{replay:true}).repeated,true);
assert.deepEqual(status("avery","monthly"),[]);
assert.deepEqual(status("marin","event"),["ready","exit"]);
assert.deepEqual(status("marin","event",{change:"click"}),["ready","ready"]);
assert.deepEqual(status("ellis","monthly",{change:"monthly"}),["ready","held"]);
assert.deepEqual(status("ellis","monthly",{change:"click"}),["ready","ready"]);
assert.deepEqual(status("morgan","welcome",{change:"gift"}),["ready","exit"]);
assert.deepEqual(status("sam","lapsed",{change:"gift"}),["ready","held"]);
assert.deepEqual(status("wren","giving"),["held","held"]);
const covered=new Set(Object.values(j.profiles).flatMap(j.segments));
assert.equal(covered.size,8);
let scenarios=0;
for(const profile of Object.keys(j.profiles)) {
  for(const flow of Object.keys(j.workflows)) {
    for(const change of Object.keys(j.changes)) {
      for(const bits of Array.from({length:16},(_,n)=>n)) {
        const result=j.evaluate(profile,flow,{change,consent:!!(bits&1),pauseAsks:!!(bits&2),atCap:!!(bits&4),replay:!!(bits&8)});
        assert.equal(result.rows.length,result.entry?2:0);
        if(!(bits&1)) assert(result.rows.every(row=>row.status!=="ready"));
        if(result.repeated) assert(bits&8 && result.entry);
        scenarios++;
      }
    }
  }
}
const all = r.slice(d,"all","all");
assert.equal(all.gifts,179); assert.equal(all.completed,179); assert.equal(all.donors,150); assert.equal(all.newDonors,89);
assert.equal(all.recurring,26); assert.equal(all.giving,13710); assert.equal(all.attributed,11745); assert.deepEqual(r.retention(d),{retained:39,eligible:72,rate:39/72});
assert.equal(new Set(d.gifts.map(v=>v.sample_gift_id)).size,d.gifts.length);
assert.equal(new Set(d.gifts.map(v=>v.sample_session_id)).size,d.gifts.length);
assert.equal(d.traffic.length,20);
const donorById = new Map(d.donors.map(v=>[v.sample_donor_id,v]));
assert(d.gifts.every(v=>donorById.has(v.sample_donor_id)));
const giftById = new Map(d.gifts.map(v=>[v.sample_gift_id,v]));
for(const donor of d.donors.filter(v=>!v.gift_history_before_campaign)) assert.equal(giftById.get(donor.first_lifetime_gift_id).sample_donor_id,donor.sample_donor_id);
for(const period of ["all",1,2,3,4]) {
  const totals=r.slice(d,period,"all");
  const channelSlices=d.channels.map(ch=>r.slice(d,period,ch));
  for(const field of ["giving","attributed","completed","gifts","sessions","newDonors","attempted","delivered","clickers","unsubscribes"]) {
    assert.equal(channelSlices.reduce((sum,s)=>sum+s[field],0),totals[field]);
  }
  for(const channel of ["all",...d.channels]) {
    const x=r.slice(d,period,channel);
    assert(x.sessions>=x.engaged && x.engaged>=x.completed && x.starts>=x.completed && x.sessions>=x.starts);
    assert(x.giving>=x.attributed && x.donors<=x.gifts && x.recurring<=x.donors && x.newDonors<=x.donors);
    assert(x.attempted>=x.delivered && x.delivered>=x.clickers && x.delivered>=x.unsubscribes);
  }
}
const ab=r.experiment(d);
assert(ab.interval[0]<0 && ab.interval[1]>0);
assert.equal((100*ab.lift).toFixed(2),"1.02");
console.log(scenarios+" journey cases, 30 report slices and the fixed cohort/test comparisons passed.");
