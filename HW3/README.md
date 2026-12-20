# Travel Homework 3 bundle

## What you edit

Open `03-batch-media-generation-at-scale/code/nb-homework-travel.ipynb`.
Edit ONLY its configuration cell to set your bucket, run ID, current GPU/judge
prices, global budget/deadline/quality floor and paid execution switch.
The CSV is already prepared. Edit its prompts only if you want a different
creative direction; use a new run ID if changing inputs after a submission.

Extract into your other repository and preserve these two sibling module folders.
The stock Module 3 judge imports `agent_utils.py` by this relative layout.
Use Python 3.12+ in your existing course notebook environment. Dependencies:
boto3, Pillow, pydantic, pydantic-ai, python-dotenv, and Jupyter.
The Nebius CLI, bucket credentials and Token Factory key must be configured.
Set NEBIUS_API_KEY in the environment before starting Jupyter; no keys are included.
The remote worker runs from the stock course container image, so the local Module 1
source folder is not needed for this notebook.

## NEW files (not course files)

- `03-batch-media-generation-at-scale/code/nb-homework-travel.ipynb`: one complete
  homework orchestration notebook; paid execution disabled by default.
- `data/travel-orders.csv`: 200 original IDs with prepared travel text, plus
  country_name and audience_type.
- `data/countries.json`: 67 curated popular travel destinations in selection order,
  not an official statistical ranking or exhaustive country registry.
- `README.md`: this inventory and instructions.
- `MANIFEST.json`: machine-readable origin inventory.

## COPIED unchanged

Source: DataTalksClub/production-ai-agents-for-media-generation, revision a12fbe62293a0fc88d648f8060575f42887253f6.

- `03-batch-media-generation-at-scale/code/batch_jobs.py`
- `03-batch-media-generation-at-scale/code/spot_resume.py`
- `03-batch-media-generation-at-scale/code/pause_worker.py`
- `03-batch-media-generation-at-scale/code/batch_costs.py`
- `03-batch-media-generation-at-scale/code/module2.py`
- `02-multi-agent-media-workflows/code/agent_utils.py`
- `LICENSE`
- `data/original-kids.csv`: unchanged homework source CSV, retained for reference.

## CHANGED course files

None. Existing lesson notebooks, run-limits workers and lesson_runs.py are omitted
because the new notebook does not import them.

## CSV rules

Countries follow the curated selection order in countries.json, starting with
France, Spain, United States, Italy, and Turkey. This is not a statistical ranking.
They are crossed with audience types in this order:
`nature`, `culture`, `gastro_cuisine`. The first 200 pairs are assigned to the source
IDs in original CSV order. Thus 66 countries have three rows and the next country
has two; this is intentionally a truncated cross join, not balanced global coverage.
The exact pool is in countries.json. The corrected audience label is `gastro_cuisine`.

Original `id`, `name`, and `age` are preserved. Names/ages are compatibility
metadata and do not define the travel audience. `wishlist` is replaced by the
travel visual checklist. `wish`, `greeting`, and `prompt` are added because the
unmodified worker requires them. The worker ignores country_name/audience_type,
but their values are already embedded in prompt and used directly by the judge.

The nature/culture/food prompts are generic templates, not verified country-specific
facts; you can refine individual dishes, landmarks or landscapes in the CSV.
No tests, builds, dependency installation, or cloud generation were performed.
Do not report the packaged data as completed homework: your paid run supplies the
measured answers and summary.json.

## Limits and measurement

One Job runs at a time. The first group pauses after five complete PNGs and is
cancelled; its replacement receives missing IDs only. All readable pictures are
reviewed with a travel-specific brief, never the stock Christmas checklist.
The notebook checks global limits between attempts/reviews and uses remaining
budget/time to shorten native Job timeouts. Review reserve is an admission estimate,
not a guaranteed hard cap. The minimum pass rate is checked after each group.
It saves honest partial results on limits and cancels registered Jobs on errors.
Never leave a paused Job running; cancellation is essential.

Keep local runs/ receipts and the same RUN_ID to recover after a kernel restart.
A saved final outcome is reused without submitting again. Errors remain explicit.
Summary cost includes all attempt-lifetime GPU estimates and recorded review tokens;
it excludes disk/storage charges. Wall time includes waits and reviews. Fingerprints
and replacement illustration timing IDs provide interruption/recovery evidence.

## Submission

Submit the measured four answers and generated summary.json through the Module 3
homework page. Keep your notebook, CSV and outputs as evidence and follow the
homework's learning-in-public and cleanup instructions.
