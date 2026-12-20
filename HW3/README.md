# Travel Homework 3 bundle

## What you edit

Open `code/nb-homework-travel.ipynb`.
Edit ONLY its configuration cell to set your bucket, run ID, current GPU/judge
prices, global budget/deadline/quality floor and paid execution switch.
The notebook explains the pricing units, review reserve, and minimum pass rate.
`GROUP_SIZE` defaults to 25 orders per Job and must be an integer greater than five
for the interruption exercise. Use a new run ID when changing it.
The CSV is already prepared. Edit its prompts only if you want a different
creative direction; use a new run ID if changing inputs after a submission.

Use Python 3.12+ in your existing course notebook environment. Dependencies:
boto3, Pillow, pydantic, pydantic-ai, python-dotenv, and Jupyter.
The Nebius CLI, bucket credentials and Token Factory key must be configured.
Set NEBIUS_API_KEY in the environment before starting Jupyter; no keys are included.
The country worker is injected into the stock course container image and uses its
image-model functions, so the local Module 1 source folder is not needed.

## NEW files (not course files)

- `code/nb-homework-travel.ipynb`: one complete
  homework orchestration notebook; paid execution disabled by default.
- `code/country_worker.py`: country loader and text/illustration worker.
- `data/travel-orders.csv`: 200 original IDs with prepared travel text, plus
  country_name and audience_type.
- `data/countries.json`: 67 curated popular travel destinations in selection order,
  not an official statistical ranking or exhaustive country registry.
- `README.md`: this inventory and instructions.
- `MANIFEST.json`: machine-readable origin inventory.

## COPIED unchanged

Source: DataTalksClub/production-ai-agents-for-media-generation, revision a12fbe62293a0fc88d648f8060575f42887253f6.

- `LICENSE`
- `data/original-kids.csv`: optional unchanged homework source CSV, not used by the notebook.

## CHANGED course files

`code/batch_jobs.py`, `code/batch_costs.py`, `code/spot_resume.py`, and
`code/pause_worker.py` use country orders and the country worker.
`code/module2.py` and `code/agent_utils.py` adapt the judge for Gemma's
conversation format. Existing lesson notebooks, run-limits workers and
lesson_runs.py are omitted.

## CSV rules

Countries follow the curated selection order in countries.json, starting with
France, Spain, United States, Italy, and Turkey. This is not a statistical ranking.
They are crossed with audience types in this order:
`nature`, `culture`, `gastro_cuisine`. The first 200 pairs are assigned to the source
IDs in original CSV order. Thus 66 countries have three rows and the next country
has two; this is intentionally a truncated cross join, not balanced global coverage.
The exact pool is in countries.json. The corrected audience label is `gastro_cuisine`.

Original IDs are preserved in the prepared CSV; the notebook checks its row count
and uniqueness but does not compare it with the optional source CSV. The
country-specific CSV has no child names or ages;
`visual_checklist` supplies the travel judge's checklist. Country-specific `wish`,
`greeting`, and `prompt` are retained for the homework's text and illustration
steps. The custom `load_countries` replaces the homework's literal `load_kids`
instruction; it is not the stock child-based worker.

The nature/culture/food prompts are generic templates, not verified country-specific
facts; you can refine individual dishes, landmarks or landscapes in the CSV.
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

Use a new RUN_ID for the country worker and changed CSV; old child-worker runs
cannot be resumed with these inputs. Keep local runs/ receipts and the same new
RUN_ID to recover after a kernel restart.
Restart the notebook kernel after updating the judge code so its imports reload.
The deadline still runs from the original submission time when resuming.
A saved final outcome is reused without submitting again. Errors remain explicit.
Summary cost includes all attempt-lifetime GPU estimates and recorded review tokens;
it excludes disk/storage charges. Wall time includes waits and reviews. Fingerprints
and replacement illustration timing IDs provide interruption/recovery evidence.

## Submission

Submit the measured four answers and generated summary.json through the Module 3
homework page. Keep your notebook, CSV and outputs as evidence and follow the
homework's learning-in-public and cleanup instructions.
