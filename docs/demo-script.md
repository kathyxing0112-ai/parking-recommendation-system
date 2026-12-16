# Demonstration Script — UC.1 Find Suitable Parking

Chapter 13, task K5. A step-by-step run of the primary use case, UC.1 Find
Suitable Parking, from a clean checkout. Each step says what to do and what you
should see. All data are simulated (seed 5151), and the parking rules are the
team's pilot rules, not Cornell policy.

## What the demo covers

| Part | Path | UC.1 sequence (Seq #) | Needs the model |
|---|---|---|---|
| A | Browser, chat message interpreted by Qwen3 | #1–#10 | Yes (local machine) |
| B | Browser, six-field form | #1–#10 | No (works in Codespaces) |
| C | Terminal, `python app.py` | #1–#16 | No (uses the form when no model runs) |

The browser covers the request, the confirmation and the ranked
recommendations (#1–#10). Selecting an option and rechecking it before arrival
(#11–#16) run only in the terminal (Part C).

Numbers on screen change with the time of day, because the simulated feed
replays occupancy for the current time. The steps below describe what you
should see, not exact counts.

## 0. Start the product

**On your own machine** (macOS, Linux or Windows, Python 3.13):

1. Follow "Setting Up From a Clean Checkout" in `README.md`.
2. Optional, for Part A: install [Ollama](https://ollama.com), run
   `ollama pull qwen3:4b`, and keep Ollama running.
3. Run `python web_app.py`.
4. Open `http://127.0.0.1:8000`.

**In GitHub Codespaces:** follow "GitHub Codespaces" in `README.md`. When
the codespace has finished installing, run `python web_app.py` and open the
forwarded address from the **Ports** tab. Ollama is not installed there, so
skip Part A.

**You should see:** the terminal prints
`Cornell Smart Parking: open http://127.0.0.1:8000`. The page "Live parking
status" shows three lots (Hoy Road Garage, Peterson Lot, Robert Purcell
Community Center Parking Lot), each with free spaces and capacity, and the
header says **SIMULATED DATA**. The counts refresh every 30 seconds.

## Part A — Chat message, with the model (Seq #1–#10)

| Step | Do | You should see |
|---|---|---|
| A1 | Click **Plan Your Trip**, then the **Ask the assistant** tab. | A message box with an example in grey, and the note "Arrival and departure times are required: include both in your message, and check every value before you confirm." |
| A2 | Type a trip with both times, for example: `Duffield Hall, arriving 3:30 pm, leaving 6 pm, sedan, O permit, no accessible space`. Pick times later today, no more than 72 hours ahead. Click **Send**. (UC.1.1) | After a few seconds, "Here's what I understood. Please confirm:" with six values: destination, arrival → departure, vehicle, permit, accessible space. **Confirm & search** and **Edit in form** buttons. (UC.1.2) |
| A3 | Check each value against your message. If one is wrong, click **Edit in form** and correct it. | The model only fills in the form. A value the model got wrong is caught here, by you, before any search. |
| A4 | Click **Confirm & search**. (UC.1.3) | The results page (see "Results" below). |
| A5 | Click **Edit trip** and go back to **Ask the assistant**. The box now holds your last trip as a sentence: clear it, then send a message without times, for example: `I need parking near Duffield Hall, sedan, O permit, no accessible space`. | "Here's what I understood so far:" with four values, "Still needed: Arrive, Leave", and "Arrival must be no more than 72 hours from now, and departure must be after arrival." A **Complete in form** button. No recommendation is given until both times are filled in. |

If the model is not running, step A2 gives Part B's fallback message instead.

## Part B — Six-field form, without the model (Seq #1–#10)

| Step | Do | You should see |
|---|---|---|
| B1 | Click **Plan Your Trip**. Optionally, on the **Ask the assistant** tab, send any message. | Without a model: "I couldn't read that, so please use the form." and an **Open the form** button. |
| B2 | On the **Form** tab, choose: destination **Duffield Hall**; arrival and departure later today (departure after arrival); **Sedan**; **O permit**; accessible space **Not needed**. | Dates are offered for today and the next three days only, because arrival must be within 72 hours. |
| B3 | Click **Find parking →**. Submitting the form is the confirmation (UC.1.3). | The results page (see "Results" below). |

## Results (UC.1.14, end of Parts A and B)

For Duffield Hall with an O permit and a sedan, you should see:

1. A summary line with the confirmed trip and an **Edit trip** link.
2. **PRIMARY** and **BACKUP** cards. Each shows the walking time, the lot
   name, "About N free spaces when you arrive", "Likely between L and U free
   (80% chance)", the current count "for reference", a "Why:" line and how old
   the data are.
   - If the arrival is 3 hours or more away, the card also says the forecast is
     the usual level for that day and time, "For reference only".
   - If no forecast is available for a lot, the card shows **No forecast**, and
     the options are ranked by walking time.
3. "Not shown:" listing any lot that is not eligible for this trip.
4. "Advice only: spaces are not reserved or guaranteed, and availability can
   change before you arrive."
5. **How A1 prepared this result**: A1.1 (the six confirmed fields), A1.2
   (what was requested), A1.3 (a table of occupied, capacity, free and
   freshness for each lot; current means a reading no more than 120 s old) and
   A1.4 (Eligible or Excluded for each lot, with the reason).

On 2026-12-06 at about 10 pm, this trip gave Hoy Road Garage as primary,
Peterson Lot as backup, and Robert Purcell Community Center Parking Lot as not
eligible. Xichen Wang's Codespaces run (X2) gave the same three outcomes for a
Sunday afternoon trip. At other times, the closure and permit rules can give a
different result.

## Part C — The whole thread in the terminal (Seq #1–#16)

| Step | Do | You should see |
|---|---|---|
| C1 | Stop the web app (Ctrl+C) or open a second terminal. Run `python app.py`. | Six blocks, each headed by its UC.1 message identifiers. It finishes in a few seconds. |
| C2 | Read the first block. (UC.1.1 → UC.1.2) | The sample message is interpreted. Its times are relative ("in 30 minutes"), so the reply is often `incomplete` with the two times missing, or `form_required` with no model. Either way, the next block fills in the six-field form. |
| C3 | Read the block "UC.1.3 … UC.1.14". | Two options, `primary` and `backup`, each with `ranking_basis`, `stale`, `last_observed_at`, a `forecast` (estimate and 80% interval) and an `explanation`. |
| C4 | Read the block "UC.1.16 Select Parking Option → UC.1.17". | The primary option, selected by the driver. |
| C5 | Read the block "UC.1.18 … UC.1.21 Present Updated Parking Status". | The rechecked lot, `data_mode: 'simulated'`, the number of space observations and the time of the newest one. |

## Not exercised, or a stub, in this build

| Element | State in this build | Model entity |
|---|---|---|
| SYS.1 Authorize Protected Data Operations, A5 | Implemented and tested at contract level. No product code calls it, because no trip record is stored. | SYS.1 (230525), A5 (264236), C.5 (279942) |
| SYS.2 Delete Expired Personal Records, A6 | As for A5. The pilot stores no trip records (team decision 2026-11-03). | SYS.2 (230526), A6 (264237), C.6 (279943) |
| X.C.5 Cloud and Network Infrastructure | Placeholder package. The product runs on one machine, and DEC.1 is still open. | X.C.5 (183864), DEC.1 (289322) |
| Live parking status page | Runs, but is a supplementary feature outside UC.1. | None |

These match INT-8 "not exercised" in `docs/integration/interface-verification.md`
and items 6 and 8 of `docs/adr/0005-model-build-divergence.md`.

## Evidence for these steps

- Part B and the results: X2 clean-machine run in GitHub Codespaces by Xichen
  Wang, 2026-12-06, on `182e178` (branch `ch13-k2-runnable-build`). No model;
  323 passed and 5 expected failures; the form fallback and the results page
  passed.
- Part A and Part C: K3 integration run on `1ebfdc5`
  (`docs/integration/interface-verification.md`), and a walkthrough of Parts A
  and B on this branch on 2026-12-06 with Ollama 0.40.13 and `qwen3:4b`.
- Final run: Katherine Xing, 2026-12-16, about 1:20-1:35 am, on macOS with
  Python 3.13 and `qwen3:4b`, on the code of main `6c42e13`. The browser steps
  and the tests ran from `ebb77b4`, whose files are identical to `6c42e13`.
  - Part A, A1-A4: the message for Duffield Hall was read with all six values
    correct. Hoy Road Garage was primary, Peterson Lot backup, and Robert
    Purcell Community Center Parking Lot not eligible. A5 was not repeated.
  - Part B: the form gave the same three outcomes for Upson Hall. The model was
    running, so the optional fallback message in B1 was not shown.
  - No forecast: started with `PARKING_FORECAST=none`, the page showed
    "No forecast" and ranked the two lots by walking time.
  - Part C: the first run stopped after C3 with no options. The model read
    "in 30 minutes" as the current minute, and that minute had passed before the
    request was confirmed, so the arrival time was rejected. This is the
    relative-time limit in `docs/model-adapter.md`. The second run reported both
    times missing, used the form values, and completed C1-C5.
  - `python -m pytest tests/ -q`: 347 passed, 1 failed (SR-01, not run because it
    needs real drivers).
