# OCEANS 2026 Monterey Explorer

Explore 391 research contributions at [OCEANS 2026 Monterey](https://monterey26.oceansconference.org/), held in Monterey, California, September 21–24. The [public PaperCept programme](https://controls.papercept.net/conferences/conferences/OCEANS26B/program/) lists technical presentations on September 22–24. It carries a September 23 update date and marks the schedule as tentative.

| Presentation type | Distinct works | Scheduled appearances |
| --- | ---: | ---: |
| Oral | 222 | 222 |
| General poster | 147 | 147 |
| Student poster | 22 | 44 |
| **Total** | **391** | **413** |

The [Student Poster Competition](https://monterey26.oceansconference.org/student-poster-competition/) lists the same 22 submissions on Tuesday and Wednesday. Each appears once in this index, with Tuesday as the primary date and Wednesday's code, time and room in the `poster` field. Together the 45 primary sessions and Wednesday's repeat session cover all 46 research sessions. The index excludes 12 workshops and tutorials, nine town halls and panels, plenaries and social events.

## Data sources

The [Tuesday](https://controls.papercept.net/conferences/conferences/OCEANS26B/program/OCEANS26B_ContentListWeb_2.html), [Wednesday](https://controls.papercept.net/conferences/conferences/OCEANS26B/program/OCEANS26B_ContentListWeb_3.html) and [Thursday](https://controls.papercept.net/conferences/conferences/OCEANS26B/program/OCEANS26B_ContentListWeb_4.html) schedules supply titles, author order, affiliation labels, rooms and local times in Monterey (PDT, UTC−7). Each record links to its presentation. The `id` field uses the PaperCept submission number and `code` identifies the session. The `presentation` field retains the full PaperCept slot, for example TuA2.1 within TuA2.

The [author index](https://controls.papercept.net/conferences/conferences/OCEANS26B/program/OCEANS26B_AuthorIndexWeb.html) supplies consistent names across sessions. The build checks the byline for each of the 413 appearances. It normalizes name order and casing, removes repeated affiliation labels within a work and skips one incomplete single-letter affiliation. Organization names may still appear under different abbreviations. The [keyword index](https://controls.papercept.net/conferences/conferences/OCEANS26B/program/OCEANS26B_KeywordIndexWeb.html) supplies 150 distinct terms. All 391 entries include authors, affiliations and keywords.

The dataset contains public metadata only. Abstracts, paper files and contact details are excluded.

## Rebuild

Use Python 3.10 or later. Run the following commands from this repository.

```sh
python -m pip install requests beautifulsoup4
python build.py
```

To reuse source snapshots, run `python build.py --cache ../monterey-sources`. The script validates submission IDs, bylines, keyword coverage and repeat presentations before writing `data.json`.

## Using the explorer

[Open the explorer](https://gisbi-kim.github.io/oceans-monterey2026-explorer/) · [All conferences](https://gisbi-kim.github.io/conference-explorers/) · [Trends](https://gisbi-kim.github.io/oceans-monterey2026-explorer/#trends)

Use the search box to match every entered word across the public metadata. Choose a filter or select a name, session or chart bar to narrow the list. Copy link preserves the view and filters. Bookmarks are kept in this browser only. CSV exports all matching rows across pages.

The charts count distinct records per exact label. Names can have variants or refer to different people. Title terms are lowercased words with a common-word exclusion list. Counts reflect the indexed snapshot. They do not estimate acceptance rates.

The static frontend uses `index.html`, `style.css`, `app.js`, the APRL theme and mascot, and `data.json`. GitHub Pages serves the root of `main`. To verify a refresh, compare the total and session filters with the source, test search and bookmarks, and check that the row count of a filtered CSV matches the displayed total.
