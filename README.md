# What goes wrong at McDonald's?

A two page Power BI report on 28,729 Google reviews of 36 US restaurants. The complaints are drawn as a box of fries, and each fry is a live bar.

![What goes wrong](what-goes-wrong.png)

![Where it goes wrong](where-it-goes-wrong.png)

## What the reviews say

- **Slow service is the top complaint.** It comes up in 29% of unhappy written reviews (1 or 2 stars).
- **Rude or bad service makes people angriest.** 88% of those reviews give one star, against 76% of all unhappy reviews.
- **The ice cream machine joke is mostly a joke.** About 1 in 100 unhappy reviews mention it.
- **The restaurant matters more than the menu.** Penn Station, New York averages 3.7 stars. 8th Avenue, 300 metres away, averages 3.0.
- **Ratings slipped three years in a row,** from 3.33 to 3.08.

## How the data was cleaned

The file has 33,396 rows, but it is two downloads joined together, so many restaurants appear twice. Keeping the longer copy of each left 28,741 rows. Four restaurants with three reviews each were then left out. `clean.py` does all of this.

## Things to know before using it

- Complaints are found by key words. 37% of unhappy reviews matched none, and one review can match several.
- The restaurant inside Macy's has only 60 reviews, so treat its 1.9 as a rough guide.
- One restaurant's address is cut off in the source, so it is listed that way.
- These are 36 restaurants that happen to be in the file, not a fair sample of all McDonald's.
- "Three years ago" is counted from when the reviews were collected, by June 2023.

## Files

| File | What it is |
|---|---|
| `mcdonalds.pbix` | The Power BI report, with the data inside |
| `mcdonalds.pdf` | The same report as a PDF |
| `clean.py` | Cleans the reviews and finds the complaints |
| `data/` | The five cleaned tables the report uses |
| `build_report.py`, `art/art.py` | Lay out the pages and draw the artwork |

The report opens without any setup. To rerun `clean.py`, download the file from Kaggle into a folder called `raw`. To refresh the report itself, put the `data` folder at `C:\mcdonalds\data` or change the path in Power Query.

## Source

[McDonald's Store Reviews, Kaggle](https://www.kaggle.com/datasets/nelgiriyewithana/mcdonalds-store-reviews). Fonts: Bowlby One and Covered By Your Grace (SIL Open Font License).

This is an independent project. It is not connected to or approved by McDonald's. The golden arches are a trademark of their owner and are used here only to show which company the report is about.
