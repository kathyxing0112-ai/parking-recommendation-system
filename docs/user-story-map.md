# User Story Map: UC.1 Find Suitable Parking

The driver's trip as user stories, from the 23 actions of UC.1 Find Suitable
Parking in the final Innoslate model. Requirements follow the model's
requirement-to-action trace. Acceptance criteria are the ones in `SPEC.md`;
this page adds no requirement.

## Map

Read left to right for the driver's trip, and top to bottom for how far each
version goes. Story IDs are explained in the next section.

| | 1. Describe the trip | 2. Get checked parking data | 3. Compare the options | 4. Choose and recheck | 5. Park |
|---|---|---|---|---|---|
| **UC.1 actions** | UC.1.1–UC.1.3 | UC.1.4–UC.1.11 | UC.1.12–UC.1.15 | UC.1.16–UC.1.21 | UC.1.22–UC.1.23 |
| **Walking skeleton** (fixed values) | US-1 | US-3 | US-6 | US-9, US-10 | — |
| **Final pilot** | US-1, US-2 | US-3, US-4, US-5 | US-6, US-7, US-8 | US-9, US-10 (terminal only) | No system message |
| **Later versions** | — | Live Cornell data | Search-time study with real drivers (SR-01) | Selection and recheck on the web page | — |

## Stories

Every story is told by the Cornell Driver (X.C.1), the primary actor of UC.1.

| ID | As a Cornell driver, I want to… | so that… | UC.1 actions | Requirement | Checked by | Status |
|---|---|---|---|---|---|---|
| US-1 | enter my destination, times, vehicle, permit and accessibility need, and confirm them | the search uses what I meant | UC.1.1–UC.1.3 | SR-12 | `test_SN08_SR12` | Done |
| US-2 | describe my trip in one sentence, or use a form if the assistant is unavailable | I do not have to learn the form, and I am never blocked | UC.1.2 | SR-12 | `tests/test_model_adapter.py` | Done |
| US-3 | have current parking, walking times and parking rules collected for me | I do not have to look in several places | UC.1.4–UC.1.9 | 1.4.1 (supports SR-08, SR-10) | `test_FR_1_4_1`, `tests/test_data_access.py` | Done, simulated data |
| US-4 | see when the parking data is out of date | I do not rely on old counts | UC.1.10 | SR-09 | `test_SN05_SR09`, `test_SN07_SR09` | Done |
| US-5 | see only lots my permit and needs allow | I do not park where I am not allowed | UC.1.11 | SR-10 | `test_SN06_SR10`, `test_SN08_SR10` | Done, team rule table |
| US-6 | get a first choice and a backup | I have a plan if the first lot is full | UC.1.13, UC.1.14 | SR-13 | `test_SN08_SR13` | Done |
| US-7 | see how many spaces are expected when I arrive, with a range | I can judge the risk | UC.1.12, UC.1.14 | SR-14, SR-11 | `test_SN08_SR14`, `test_SN07_SR11` | Done |
| US-8 | see why a lot is recommended | I can decide for myself | UC.1.13–UC.1.15 | SR-15 | `test_SN07_SR15`, `test_SN08_SR15` | Done |
| US-9 | select one option and see its details | I know where I am going | UC.1.16, UC.1.17 | SR-09, SR-11 | `python app.py` | Done, terminal only |
| US-10 | recheck the selected lot before I arrive | I can change my plan if it has filled up | UC.1.18–UC.1.21 | SR-08, SR-09 | `python app.py`; check 1.4.4 in `docs/verification/ch14/` | Done, terminal only |

In UC.1.22 and UC.1.23 the driver goes to the lot and parks. The system gives
advice only and has no part in these actions, so they have no story.

## Not on the map

- **Live status page** (`docs/route-table.md`, E7): a supplementary feature with
  no UC.1 action.
- **SR-02 to SR-07** (data permission, access control, retention, requirements
  baseline, handoff, owners): needs of the administration and the project team,
  not steps in the driver's trip. `SPEC.md` covers them.
