export const messages = [
  {
    "id": "launch",
    "label": "Launch",
    "a": "Plum, just after dusk",
    "b": "A different light at 20:15",
    "test": "Subject line",
    "url": "../launch.html"
  },
  {
    "id": "discovery",
    "label": "Discovery",
    "a": "Follow one rib of Amber glass",
    "b": "Follow one rib of Amber glass",
    "test": "CTA: Study Amber at 16:40 vs Explore the Amber finish",
    "url": "../discovery.html"
  },
  {
    "id": "conversion",
    "label": "Return visit",
    "a": "Compare three finishes at 20:15",
    "b": "Compare three finishes at 20:15",
    "test": "None",
    "url": "../conversion.html"
  }
];
export const profiles = [
  {
    "id": "P01",
    "label": "New subscriber → engaged → returning",
    "consent": true,
    "optInDay": 0,
    "visitDay": 1,
    "returnDay": 4,
    "saveDay": null,
    "unsubscribeDay": null,
    "bounceDay": null,
    "variant": "A"
  },
  {
    "id": "P02",
    "label": "New subscriber, no visit",
    "consent": true,
    "optInDay": 0,
    "visitDay": null,
    "returnDay": null,
    "saveDay": null,
    "unsubscribeDay": null,
    "bounceDay": null,
    "variant": "B"
  },
  {
    "id": "P03",
    "label": "Saved study before return",
    "consent": true,
    "optInDay": 0,
    "visitDay": 1,
    "returnDay": 4,
    "saveDay": 3,
    "unsubscribeDay": null,
    "bounceDay": null,
    "variant": "B"
  },
  {
    "id": "P04",
    "label": "Unsubscribed on day 1",
    "consent": true,
    "optInDay": 0,
    "visitDay": 1,
    "returnDay": 4,
    "saveDay": null,
    "unsubscribeDay": 1,
    "bounceDay": null,
    "variant": "A"
  },
  {
    "id": "P05",
    "label": "No consent",
    "consent": false,
    "optInDay": 0,
    "visitDay": 1,
    "returnDay": 4,
    "saveDay": null,
    "unsubscribeDay": null,
    "bounceDay": null,
    "variant": "B"
  },
  {
    "id": "P06",
    "label": "Hard bounce on day 1",
    "consent": true,
    "optInDay": 0,
    "visitDay": 1,
    "returnDay": 4,
    "saveDay": null,
    "unsubscribeDay": null,
    "bounceDay": 1,
    "variant": "A"
  },
  {
    "id": "P07",
    "label": "Engaged, no return",
    "consent": true,
    "optInDay": 0,
    "visitDay": 1,
    "returnDay": null,
    "saveDay": null,
    "unsubscribeDay": null,
    "bounceDay": null,
    "variant": "B"
  }
];
export const sample = [
  {
    "stage": "launch",
    "variant": "A",
    "sent": 200,
    "bounced": 4,
    "opens": 82,
    "clicks": 28,
    "conversions": 8,
    "unsubs": 2
  },
  {
    "stage": "launch",
    "variant": "B",
    "sent": 200,
    "bounced": 5,
    "opens": 91,
    "clicks": 34,
    "conversions": 10,
    "unsubs": 3
  },
  {
    "stage": "discovery",
    "variant": "A",
    "sent": 75,
    "bounced": 1,
    "opens": 35,
    "clicks": 15,
    "conversions": 6,
    "unsubs": 1
  },
  {
    "stage": "discovery",
    "variant": "B",
    "sent": 75,
    "bounced": 0,
    "opens": 39,
    "clicks": 20,
    "conversions": 8,
    "unsubs": 1
  },
  {
    "stage": "conversion",
    "variant": "A",
    "sent": 60,
    "bounced": 1,
    "opens": 29,
    "clicks": 17,
    "conversions": 9,
    "unsubs": 1
  }
];
export function evaluate(p,day){
 const out=[]; const eligible=d=>p.consent&&p.optInDay<=d&&(p.unsubscribeDay===null||p.unsubscribeDay>d)&&(p.bounceDay===null||p.bounceDay>d)&&(p.saveDay===null||p.saveDay>d);
 const launch=p.optInDay, discovery=launch+2, conversion=launch+5;
 for(const [id,d,condition] of [["launch",launch,true],["discovery",discovery,p.visitDay!==null&&p.visitDay>=launch&&p.visitDay<=discovery],["conversion",conversion,p.returnDay!==null&&p.returnDay>=discovery&&p.returnDay<=conversion]]){
 let status="Scheduled",reason="Waiting for day "+d;
 if(d<=day){if(!eligible(d)){status="Suppressed";reason=!p.consent?"No marketing consent":p.unsubscribeDay!==null&&p.unsubscribeDay<=d?"Unsubscribed":p.bounceDay!==null&&p.bounceDay<=d?"Hard bounce":"Study already saved";}
 else if(!condition){status="Skipped";reason=id==="discovery"?"No qualifying visit by day 2":"No qualifying return visit by day 5";}
 else {status="Simulated send";reason="Eligible; no actual delivery";}}
 out.push({id,day:d,status,reason,variant:id==="conversion"?"A":p.variant});
 }
 return out;
}
export function metrics(rows){const sum=k=>rows.reduce((a,r)=>a+r[k],0);const sent=sum("sent"),bounced=sum("bounced"),delivered=sent-bounced,clicks=sum("clicks"),opens=sum("opens"),conversions=sum("conversions"),unsubs=sum("unsubs");const rate=(a,b)=>b?100*a/b:null;return {sent,delivered,bounced,clicks,opens,conversions,unsubs,delivery:rate(delivered,sent),click:rate(clicks,delivered),open:rate(opens,delivered),conversion:rate(conversions,delivered),bounce:rate(bounced,sent),unsubscribe:rate(unsubs,delivered)};}
