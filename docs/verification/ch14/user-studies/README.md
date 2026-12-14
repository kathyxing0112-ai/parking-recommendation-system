# User studies for SR-09, SR-11 and SR-15

Run by Katherine Xing on 2026-12-09. Ten participants (P01–P10) filled in
all three questionnaires in Chinese; two more (P11, P12) filled in the SR-11
questionnaire only: they took part remotely with little time, so they were sent
only the questionnaire that needs no written answers. Every returned
questionnaire is counted. The questionnaires
are built from screenshots of the product at `a53b08a` (tag `ch14-submission`)
on simulated data.

| File | What it is |
|---|---|
| `raw/sr09-responses.docx` | Questionnaire 1 (SR-09), ten filled copies |
| `raw/sr11-responses.docx` | Questionnaire 2 (SR-11), ten filled copies (P01–P10) with task times |
| `raw/sr11-responses-P11.docx`, `raw/sr11-responses-P12.docx` | Questionnaire 2 (SR-11), P11 and P12 |
| `raw/sr15-responses.docx` | Questionnaire 3 (SR-15), ten filled copies |
| `raw/researcher-guide-and-answer-key.docx` | Researcher guide: procedure, answer key, pass rules, screenshot sources |
| `responses.csv` | Every checked answer and task time, exported from the files in `raw/` |
| `answer-key.json` | Correct option for each item, as in the researcher guide |

`tests/test_spec_acceptance.py` scores `responses.csv` against
`answer-key.json` and checks the SPEC.md thresholds.

## Scoring rules (from the researcher guide)

- "看不出来 / 不知道" counts as wrong. More than one checked option counts as wrong.
- **SR-09:** a participant recognizes stale information only if all four
  screens are judged correctly. Pass: at least 9 of 10 participants.
- **SR-11:** 5 tasks for each participant, at least 10 participants. Pass: at
  least 85% of all attempts correct. Time target: the median time of each task
  is at most 60 s.
- **SR-15:** 2 scenarios × 10 participants = 20 explanations, scored on the
  multiple-choice items 1a and 2a. Pass: at least 17 correct (85%). The
  free-text items 1b and 2b are supporting evidence only.

## Results

| Requirement | Result | Threshold | Verdict |
|---|---|---|---|
| SR-09 | 9 of 10 participants all correct. P02 answered "看不出来" on screen 2 (fresh). | ≥ 9 of 10 | **Pass** |
| SR-11 accuracy | 57 of 60 correct (95%), 12 participants. P01 missed task 2 (range) and task 3 (current count); P12 missed task 4 (eligibility). | ≥ 85% (51 of 60) | **Pass** |
| SR-11 time | Median per task: 32, 7, 7, 28.5 and 3.5 s | each ≤ 60 s | **Pass** |
| SR-15 | 20 of 20 correct | ≥ 17 of 20 | **Pass** |

Most free-text answers for SR-15 (1b, 2b) are empty or say "as above", so
they add little evidence beyond the multiple-choice items.

## Deviations and limitations

1. **Order.** The guide asks for questionnaire 1 (SR-09) first, before any
   explanation of the interface. By the start times written on the forms,
   SR-09 came first for 3 participants (P05, P07, P09). Four participants
   (P01, P02, P06, P10) did SR-11, whose task 5 asks about data freshness,
   before SR-09. Their SR-09 answers may have been primed.
2. **Coverage.** The guide set at least 3 participants who hold a permit or
   drive to campus. Among P01–P10, two said they drive (P01, P06), three said
   they are dropped off by car (P02, P05, P08), four do not drive (P03, P07,
   P09, P10) and P04 left the item blank. P11 and P12 drive, so SR-11 has four
   drivers; SR-09 and SR-15 have two.
3. **Representatives.** Participants are students and acquaintances acting as
   drivers, not user representatives endorsed by Transportation and Parking
   Services. SR-11 asks for "representatives of the pilot user groups".
4. **Registration.** The thresholds are those in `SPEC.md`. The answer key was
   written before the sessions but committed to the repository only after
   them, not before the first session as the guide asks.
5. **Data.** All screens show simulated data.
