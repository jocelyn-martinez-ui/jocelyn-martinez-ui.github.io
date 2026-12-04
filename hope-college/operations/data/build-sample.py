"""Regenerate the Room to Learn reporting fixtures. All records are invented."""
import csv
import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
rng = random.Random(3117)
channels = ["Email", "Organic social", "Display", "Print QR", "Direct or untagged"]

# Each tuple is (sessions, engaged sessions, gift starts, completing sessions).
# The last column determines the number of synthetic gift records to generate.
weeks = [
    [(218, 148, 45, 18), (168, 84, 14, 4), (126, 46, 7, 1), (38, 27, 7, 3), (68, 41, 10, 3)],
    [(188, 135, 40, 16), (213, 111, 21, 6), (131, 45, 8, 1), (54, 38, 10, 4), (71, 49, 9, 4)],
    [(302, 201, 42, 20), (186, 99, 16, 5), (145, 55, 8, 2), (67, 47, 11, 5), (90, 59, 13, 5)],
    [(295, 208, 86, 49), (340, 175, 36, 12), (238, 82, 13, 2), (82, 60, 17, 8), (142, 101, 24, 11)],
]
traffic = []
gifts = []
for week, groups in enumerate(weeks, 1):
    for channel, (sessions, engaged, starts, completed) in zip(channels, groups):
        traffic.append(dict(week=week, channel=channel, sessions=sessions,
                            engaged_sessions=engaged, gift_starts=starts))
        for _ in range(completed):
            ix = len(gifts) + 1
            gifts.append(dict(sample_gift_id=f"G{ix:03d}", sample_session_id=f"S{ix:03d}",
                              week=week, channel=channel))

# The comparison cohort contains every donor from the previous comparable appeal,
# including people with no current-period gifts. A gift record represents one
# completed session. Prior-only donors remain in the donor file.
cohort = [f"C{i:03d}" for i in range(1, 73)]
earlier_other = [f"H{i:03d}" for i in range(1, 23)]
new = [f"N{i:03d}" for i in range(1, 90)]
current_donors = cohort[:39] + earlier_other + new
assignments = current_donors.copy()
assignments.extend(rng.choices(current_donors, k=len(gifts) - len(current_donors)))
rng.shuffle(assignments)
counts = Counter(assignments)
monthly = set(rng.sample(sorted(key for key in counts if counts[key] == 1), 26))
first_event = {}
for gift, donor in zip(gifts, assignments):
    gift["sample_donor_id"] = donor
    gift["fund"] = rng.choices(["scholarships", "academic", "community"], weights=[65, 23, 12])[0]
    if donor in monthly:
        gift["frequency"] = "monthly"
        gift["amount_usd"] = rng.choice([10, 15, 20, 25, 40, 50])
    else:
        gift["frequency"] = "once"
        gift["amount_usd"] = rng.choices([15, 25, 35, 50, 75, 100, 150, 250, 500],
                                         weights=[8, 16, 6, 23, 11, 18, 9, 7, 2])[0]
    first_event.setdefault(donor, gift["sample_gift_id"])

donors = [
    dict(sample_donor_id=donor, prior_comparable_appeal=int(donor in cohort),
         gift_history_before_campaign=int(donor not in new),
         first_lifetime_gift_id=first_event.get(donor, "") if donor in new else "")
    for donor in cohort + earlier_other + new
]

# Launch arms represent mutually exclusive eligible recipients. Every row is an
# individual deployment or test arm. Unique clickers are unique within a row.
def delivery(week, mailing, arm, sent, delivered, clickers, unsubscribes):
    return dict(week=week, mailing=mailing, arm=arm, attempted=sent, delivered=delivered,
                unique_clickers=clickers, unsubscribes=unsubscribes)

mail = [
    delivery(1, "Annual giving launch", "A", 2000, 1978, 86, 2),
    delivery(1, "Annual giving launch", "B", 2000, 1975, 106, 3),
    delivery(2, "Scholarship field note", "", 3420, 3382, 171, 3),
    delivery(3, "Alumni newsletter", "", 2730, 2708, 121, 2),
    delivery(3, "Giving Day announcement", "", 3440, 3400, 182, 4),
    delivery(4, "Giving Day reminder", "", 3090, 3054, 208, 5),
]

# First-time stewardship follows the first lifetime gift in the same sample week.
gift_week = {g["sample_gift_id"]: g["week"] for g in gifts}
for week in range(1, 5):
    sent = sum(gift_week[first_event[d]] == week for d in new)
    delivered = sent - int(week == 3)
    mail.append(delivery(week, "First-time donor thank-you", "", sent, delivered,
                         round(delivered * 0.16), 0))
mail.sort(key=lambda row: row["week"])

def write_csv(name, records):
    with (HERE / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["dataset", *records[0].keys()])
        writer.writeheader()
        writer.writerows(dict(dataset="synthetic_demo", **row) for row in records)

for filename, records in [
        ("sessions.csv", traffic), ("gifts.csv", gifts), ("donor-cohort.csv", donors),
        ("email-delivery.csv", mail)]:
    write_csv(filename, records)

# A local mirror lets the dashboard run from a downloaded folder as well as a
# web server. The CSV files above and the browser mirror originate from one model.
bundle = dict(channels=channels, traffic=traffic, gifts=gifts, donors=donors, mail=mail)
(HERE / "report-data.js").write_text(
    "/* Synthetic demonstration. Regenerate with build-sample.py. */\n"
    + "globalThis.HopeReportData = " + json.dumps(bundle, separators=(",", ":")) + ";\n",
    encoding="utf-8")
