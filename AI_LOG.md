# AI Use Log

This log describes how I used AI for Steam Game Picker and what I chose to keep or change.

## 2026-12-10  Finding a data source

**What I asked AI to do**

I asked AI to find Steam game data that I could download for free. I looked for titles, genres, tags, prices, and review counts.

**What I kept or changed**

I chose the *Steam Games - UOC Project* dataset on Zenodo. It was created by Carlos Díez García and Pedro Vega Navarro and has a CC BY-SA 4.0 license.

I organized the download and import steps for this project. The import skipped 23 error records and kept 2,904 games.

## 2026-12-12  Currency conversion

**What I asked AI to do**

The dataset uses euros. I asked AI to help convert prices to U.S. dollars and Chinese yuan.

**What I kept or changed**

I kept the logic that converts euro prices for display and converts budgets back to euros for filtering. I used the European Central Bank reference rates from December 11, 2026. One euro was about 1.0820 USD or 7.2284 CNY. Missing prices show as “Price unavailable.” The conversion function also accepts CNY and RMB.

## 2026-12-13  Improving the project

**What I asked AI to do**

I asked AI to review the code and documents and suggest improvements.

**What I kept or changed**

I kept the README instructions, the algorithm explanation in SPEC, and the pytest tests. The program can search, filter, and rank the top five games by review count.

I made a web preview during development. I chose the command-line version for the submission folder and left out the web preview and local database. I also left out personalized scoring.

**Why**

The command-line version meets the course requirements and is simple to run. Personalized scoring would need user preference data, which this project does not have.

## 2026-12-15  Preparing the demo video

**What I asked AI to do**

I asked AI to help draft the narration and plan the order for the features, algorithm, test, and limitation.

**What I kept or changed**

I kept the order for showing search, filters, and recommendations. I edited the subtitles and project introduction myself and used only part of the draft.

