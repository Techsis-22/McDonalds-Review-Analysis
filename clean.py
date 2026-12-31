"""Clean the McDonald's reviews and prepare the tables for Power BI.

Run:    python clean.py
Input:  raw/McDonald_s_Reviews.csv (Kaggle, nelgiriyewithana/mcdonalds-store-reviews)
Output: five tables in data/
"""
import re
from pathlib import Path
import pandas as pd

HERE = Path(__file__).parent
d = pd.read_csv(HERE / "raw/McDonald_s_Reviews.csv", encoding="utf-8", encoding_errors="replace")
d.columns = d.columns.str.strip()
raw_rows = len(d)

# 1. The file holds two downloads joined together. Restaurants that are in both start again from the
#    same review, so the longer copy already contains the shorter one. Keep the longer copy only.
d["copy"] = (d.store_address != d.store_address.shift()).cumsum()
size = d.groupby("copy").reviewer_id.transform("size")
d = d[size == size.groupby(d.store_address).transform("max")]
assert d.groupby("store_address").copy.nunique().max() == 1
after_copies = len(d)

# 2. Four restaurants have three reviews each. That is too few to say anything.
d = d[d.groupby("store_address").reviewer_id.transform("size") >= 30].copy()

# 3. Tidy the text and turn "4 stars" into 4.
d["stars"] = d.rating.str[0].astype(int)
d["text"] = (d.review.str.replace(r"[^\x00-\x7F]+", "'", regex=True).str.replace(r"\s+", " ", regex=True).str.strip())
d["words"] = d.text.str.split().str.len()
# One-word entries such as "Excellent" stand in for a star rating with no comment, so they are not read for complaints.
d["written"] = (~d.text.isin(["Excellent", "Good", "Neutral", "Poor", "Terrible"]) & (d.words >= 3)).astype(int)
age = d.review_time.str.extract(r"^(an?|\d+) (\w+)")
d["years_ago"] = [0 if not u.startswith("year") else 1 if n.startswith("a") else int(n) for n, u in zip(age[0], age[1])]

# 4. What an unhappy review (1 or 2 stars) complains about. One review can have several complaints.
COMPLAINTS = {
    "Slow service": r"\bslow(er|est|ly)?\b|\bwait(ed|ing)?\b|took (forever|so long|too long|a long)|long (line|time)|\d+ ?min|\bhours?\b.{0,20}(wait|line|food|order)|forever",
    "Rude or bad service": r"\brude|attitude|disrespect|unprofessional|\bignor(ed|es|ing)\b|yell(ed|ing)|nasty (staff|attitude|employee|worker|manager|people)|(bad|poor|terrible|horrible|awful|worst)( customer)? service",
    "Wrong order": r"wrong (order|food|item|drink|sandwich|thing)|(order|orders|it|everything|food|drink|sandwich)( \w+){0,4} wrong|messed up|\bmissing\b|forgot|incorrect|not what (i|we) ordered|never (get|gets|got) .{0,15}(right|correct)",
    "Dirty": r"\bdirty|filthy|unclean|not clean|disgusting|\bgross\b|smell(s|ed|y)?\b|stinks?\b|\btrash|sticky|roach|\bflies\b",
    "Cold or stale": r"\bcold (food|fries|burger|nugget|sandwich|and)|(food|fries|burgers?|nuggets|sandwich|it|was|were)( \w+){0,3} cold\b|stale|soggy|old (fries|food)|not (hot|fresh)|undercooked|\braw\b|\bburnt\b",
    "Safety worries": r"homeless|\bdrugs?\b|unsafe|sketchy|beggars?|begging|panhandl|\bfight(s|ing)?\b|dangerous",
    "Something broken": r"ice cream machine|machines? (is|was|are|were|been|always)|broken|out of order",
    "Price": r"expensive|over ?priced|overcharg|\bprices?\b",
}
low = d[(d.written == 1) & (d.stars <= 2)]
rows = []
for name, rule in COMPLAINTS.items():
    hit = low[low.text.str.contains(rule, case=False, regex=True)]
    rows += [(i, name) for i in hit.reviewer_id]
complaints = pd.DataFrame(rows, columns=["review_id", "complaint"])

# One real review for each complaint, word for word.
QUOTES = {
    "Slow service": "Took them 15 minutes to make a single cheeseburger",
    "Rude or bad service": "So so sorry I couldn't get over the managers attitude",
    "Wrong order": "They never get your food right at this one. EVER.",
    "Dirty": "Dirty front area, lots of flies..",
    "Cold or stale": "Food is always cold and takes forever.",
    "Safety worries": "Sketchy late at night. Cash only and no receipts.",
    "Something broken": "ice cream machine is always 'broken'. literally always.",
    "Price": "McChickens were expensive for some reason. I don't like it.",
}
for name, quote in QUOTES.items():
    ids = low[low.text.str.contains(quote, regex=False)].reviewer_id
    assert len(ids) and ids.isin(complaints[complaints.complaint == name].review_id).any(), name

# 5. Restaurants: a short name people can recognise, and the address.
place = {"429 7th Ave": "Penn Station, New York", "151 West 34th": "Inside Macy's, New York", "490 8th Ave": "8th Avenue, New York", "724 Broadway": "Broadway, New York",
         "262 Canal": "Canal Street, New York", "72-69 Kissena": "Queens, New York", "1650 Washington": "Miami Beach, Florida", "3501 Biscayne": "Biscayne Blvd, Miami",
         "501 W Imperial": "Imperial Hwy, Los Angeles", "690 Alameda": "Alameda St, Los Angeles", "9814 International": "International Dr, Orlando", "6875 Sand Lake": "Sand Lake Rd, Orlando",
         "11382 US-441": "US-441, Orlando", "8500 US-290": "US-290, Austin", "13749 US-183": "US-183, Austin", "By Mandalay": "Las Vegas Strip", "1916 M St": "M Street, Washington DC",
         "7010 Brad": "Annandale, Virginia", "702-2 Hadd": "Voorhees, New Jersey", "621 Broadway": "Newark, New Jersey", "1121 Garnet": "Garnet Ave, San Diego", "5920 Balboa": "Balboa Ave, San Diego",
         "2476 Kal": "Address cut off in the data"}
def label(a):
    for k, v in place.items():
        if a.startswith(k):
            return v
    state = {"TX": "Texas", "PA": "Pennsylvania", "CA": "California", "UT": "Utah", "NY": "New York", "IL": "Illinois", "FL": "Florida"}
    city, st = a.split(", ")[-3], a.split(", ")[-2].split()[0]
    return f"{city}, {state[st]}"
stores = d.groupby("store_address").agg(reviews=("stars", "size"), stars=("stars", "mean"), latitude=("latitude", "first"), longitude=("longitude", "first")).reset_index()
stores["restaurant"] = stores.store_address.map(label)
assert stores.restaurant.is_unique
stores["store_id"] = range(1, len(stores) + 1)
d["store_id"] = d.store_address.map(stores.set_index("store_address").store_id)

if __name__ == "__main__":
    d.rename(columns={"reviewer_id": "review_id"})[["review_id", "store_id", "stars", "written", "years_ago"]].to_csv(HERE / "data/reviews.csv", index=False)
    complaints.to_csv(HERE / "data/complaints.csv", index=False)
    stores[["store_id", "restaurant"]].to_csv(HERE / "data/restaurants.csv", index=False)
    pd.DataFrame(QUOTES.items(), columns=["complaint", "quote"]).to_csv(HERE / "data/complaint_types.csv", index=False)
    pd.DataFrame([(n, "Past year" if n == 0 else "1 year ago" if n == 1 else f"{n} years ago", 5 - n) for n in range(6)], columns=["years_ago", "age", "sort"]).to_csv(HERE / "data/ages.csv", index=False)
    print(f"{raw_rows:,} rows, {after_copies:,} after removing second copies, {len(d):,} kept from {len(stores)} restaurants")
    print("long reviews still repeated:", int((d.duplicated(["store_address", "text"]) & (d.words > 8)).sum()))
    print(d.stars.value_counts().sort_index().to_dict(), "average", round(d.stars.mean(), 3), "| written", d.written.sum(), "unhappy written", len(low))
    s = low.set_index("reviewer_id").stars
    allw = d[d.written == 1]
    for name, rule in COMPLAINTS.items():
        m = allw.text.str.contains(rule, case=False, regex=True)
        ids = complaints[complaints.complaint == name].review_id
        print(f"{name:15} {len(ids):5} {len(ids)/len(low):.1%} of unhappy | one star {(s[ids]==1).mean():.1%} | all reviews that mention it: {allw[m].stars.mean():.2f} stars")
    print("no complaint found:", f"{1-complaints.review_id.nunique()/len(low):.1%}", "| one star share of all unhappy", f"{(s==1).mean():.1%}")
    print(stores.sort_values("stars")[["restaurant", "reviews", "stars"]].to_string())
    print(d.groupby("years_ago").stars.agg(["size", "mean"]).round(2).T.to_string())
