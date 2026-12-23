"""Builds the sample (synthetic) training data: data/complaints.csv"""
import csv
P = {
"Road maintenance": "road has many potholes|road is badly damaged|tar has come off the street|big crater on the main road|road is broken after rain|speed breaker is damaged|footpath slabs are broken|road is uneven and vehicles skid|bridge road has cracks|mud road needs asphalt|road caved in|potholes causing bike accidents",
"Water supply": "there is no water supply|drinking water not coming for days|water pipe is leaking|tap water is dirty and smells|low water pressure in taps|borewell motor is not working|water tank is empty|pipeline burst and water is wasting|water comes only once a week|public hand pump is broken|contaminated drinking water|water valve is damaged",
"Drainage": "drainage is blocked|sewage is overflowing|drain water entering houses|gutter is clogged|manhole cover is open|stagnant drain water breeding mosquitoes|sewer line is broken|bad smell from the open drain|rain water not draining|drain wall collapsed|underground drainage choked|dirty water flowing on street from drain",
"Waste management": "garbage is not collected|waste is dumped on the roadside|dustbin is overflowing|garbage van has not come|people are burning plastic waste|dead animal lying near the bin|trash piled near school|no dustbin in our area|market waste is rotting|litter scattered everywhere|dogs spreading garbage|construction debris dumped",
"Streetlight": "streetlight is not working|street lamp bulb is fused|whole lane is dark at night|light pole is damaged|streetlight stays on during day|street lights flicker|electric wire hanging from light pole|no lights near bus stop|lamp post has fallen|new streetlight needed on dark road|switch box of street light is open|only one lamp glows on our street"}
starts = ["", "Please note ", "Sir, ", "In our village ", "Complaint: "]
ends = ["", " near the school", " in ward 3", " since last week", " near the temple", " please fix urgently"]
with open("data/complaints.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["text", "category", "phrase_id"])
    n = 0
    for cat, phrases in P.items():
        for p in phrases.split("|"):
            n += 1
            for s in starts:
                for e in ends:
                    w.writerow([s + p + e, cat, n])
