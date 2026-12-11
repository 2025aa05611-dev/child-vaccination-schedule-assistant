# Child Vaccination Schedule Assistant

**Assignment 1, Phase I | Conversational AI (S1-26_AIMLCZG521) | Group 148**

| Member | Registration number |
|---|---|
| Pudur Swetha | 2025AA05814 |
| Chakka Sri Tejaswi | 2025AA05998 |
| Nersu Hemalatha | 2025AA05550 |
| Venna Veda Rishika | 2025AA05611 |

**Repository** [child-vaccination-schedule-assistant](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant)  
**GitHub history** [Commits on main](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant/commits/main/)  
**Microsoft Stream recording** [Watch the Group 148 demonstration](https://wilpbitspilaniacin0-my.sharepoint.com/:v:/g/personal/2025aa05611_wilp_bits-pilani_ac_in/IQA5kXW8Amb_Ro5I3oRHrJLZAY6l-h16W8JkkXZoQ-K0lsw?e=RTBa71)  
**Execution evidence** Five notebook scenarios and one test run are reproduced in Figures 3–8.

## Abstract

This project implements a task-oriented conversational assistant for a parent's review of a synthetic child vaccination history. The assistant collects a child's birth date and recorded doses, looks up a sample schedule, calculates which doses are due, and carries context across messages. A parent can correct a previously discussed dose date. The assistant checks schedule age and minimum interval rules, asks for confirmation before changing a record, and reports the result of a mock write service. The schedule and intervals are invented for this educational demonstration and are not medical guidance.

## 1. Problem definition and objectives

Parents may need to review recorded doses and ask what is due under a supplied schedule. A conversational interface lets them provide details over several turns, ask follow-up questions, and correct earlier entries. The intended users are parents working with synthetic records.

The Phase I application supports birth-date collection, dose-history recording, due-dose lookup, date correction, confirmation, and error handling. It rejects an unsupported vaccine, an invalid or too-early date, and an unresolved reference such as “change it” when no dose is in context. It does not diagnose a child, recommend treatment, or access real patient data.

The measurable objectives are five working scenarios, a confirmed mock write, a changed later-dose due date after a correction, no record change after a rejected action, and at least seven tests with two negative cases. The current local test suite contains 11 cases.

## 2. Conversational use cases

| ID | Goal and prior context | User input | Expected system action | Expected response | Success condition |
|---|---|---|---|---|---|
| UC1 | Start a session with no stored details | Give child name and birth date, then ask what is due | Extract both details, retain the birth date, look up the schedule | List due doses and dates | The second turn uses the first turn's birth date |
| UC2 | Record a dose after the birth date is known | Give DTaP dose 1 and a date, then say `yes` | Validate and stage the change, then call the mock write service | Confirm the saved dose and date | History changes only after confirmation |
| UC3 | Correct UC2 without repeating its vaccine name | Say `change it to 2025-06-10 instead`, then `yes` | Resolve `it` from dialogue state, update the dose date, recalculate later eligibility | Show old and new dates | DTaP dose 2 due date moves from 2025-05-01 to 2025-07-08 |
| UC4 | Handle missing context and invalid input | Say `change it` in a new session, then give MMR or a malformed date | Ask for the missing reference or reject the invalid value | Targeted clarification or validation message | History stays empty |
| UC5 | Recover from a mock service error | Give a valid dose, confirm, then retry | Simulate a failed write, retain the pending change, retry | State that nothing was saved, then report the successful retry | No dose after failure and one dose after retry |

## 3. Architecture and design

### High-level architecture

```mermaid
flowchart LR
    Parent --> Jupyter["Notebook, CLI or Streamlit"]
    Jupyter --> Assistant["VaccineAssistant"]
    Assistant --> Response
```

**Figure 1.** Parent-to-response path. The Jupyter notebook is the main demonstration interface. The terminal and Streamlit interfaces call the same assistant code. The browser sidebar reads the current session summary.

### Component and data flow

```mermaid
flowchart LR
    Input["Parent message"] --> Extract["Input extraction"]
    Extract --> Dialogue["Dialogue manager"]
    Dialogue <--> State[("Session state")]
    Dialogue --> Schedule["Schedule lookup and validation"]
    Schedule <--> JSON[("Synthetic JSON schedule")]
    Schedule --> Confirmation["Confirmation gate"]
    Confirmation --> Mock["Mock history service"]
    Mock --> Reply["Response and summary"]
    Schedule --> Reply
```

**Figure 2.** Component diagram. `Session` keeps the child name, birth date, recorded doses, pending write, focused dose, and transcript. The JSON file contains the schedule's synthetic dose ages and intervals.

| Component | Interface | Responsibility |
|---|---|---|
| Input extraction | `VaccineAssistant._extract(message)` | Recognize supported vaccine names, dose numbers, dates, and contextual corrections |
| Dialogue manager | `VaccineAssistant.reply(message)` and `_apply()` | Carry context, ask for missing details, validate requests, and route confirmations |
| Schedule engine | `_eligible_date()`, `due()`, `_history_problem()` | Calculate due dates and recheck dependencies after corrections |
| Mock service | `MockHistoryService.save_dose()` | Simulate a confirmed write or an unavailable service |
| Review output | `VaccineAssistant.summary()` | Return the synthetic child record and currently due doses |

The implementation uses Python rules and a JSON schedule because the Phase I vocabulary is small and the application must run in a basic Jupyter environment. This choice makes the behavior deterministic and easy to test. It limits the phrasing the assistant can understand. There is no LLM, model identifier, quantization setting, or inference framework. The synthetic data is kept separate from the dialogue code so rules can be inspected and changed without editing conversation logic.

| Design choice | Reason | Trade-off |
|---|---|---|
| Rule-based message parsing | Each supported name, date and correction can be exercised with a repeatable test. | Unrecognized phrasing can require another turn. |
| In-memory session and mock write service | The demo can show confirmation, failure and retry with synthetic records. | Closing the session discards its history. |
| JSON schedule | The team can inspect the exact age and interval rules behind a due date. | The schedule is synthetic and applies only to this demo. |

## 4. Implementation and reproducibility

Open `01_Group148_Vaccination_Assistant_veda.ipynb` from the repository root and run its cells in order. The notebook presents five scenarios and an automated test cell. The terminal alternative is `python3 src/05_vaccine_assistant_combined.py`. The test command is `python3 -m unittest discover -s tests -v`.

| Setting | Configuration or evidence |
|---|---|
| Python | 3.13.6 on macOS |
| Dependencies for the assistant | Python standard library only |
| Schedule | `Synthetic project schedule v1` in `data/02_sample_schedule_tejaswi.json` |
| Test framework | `unittest` |
| Workload | One synthetic session at a time, one user message per turn |
| Lab environment | JupyterLab, Python 3 (ipykernel); test runner at `/usr/local/bin/python` (Figure 8) |
| Integrated source revision | [5de59b2](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant/commit/5de59b2294951dfe87049df73db388caf8e3fe57) |

The sample schedule provides minimum ages in days after birth and minimum intervals from prior doses. For a later dose, the eligible date is the later of those two dates. A proposed change is checked against existing later doses before it is accepted. The mock write service can fail once to demonstrate that a failed action does not become a recorded dose.

## 5. BITS Prayogshala execution evidence

The five scenarios met their stated success conditions. Figures 3–7 show the inputs and observed outcomes.

**Figure 3, S1.** Context and due-dose lookup.

![S1 context and due-dose lookup](screenshots/S1_context.png)

**Figure 4, S2.** Dose history before and after confirmation.

![S2 confirmed mock write](screenshots/S2_confirmation.png)

**Figure 5, S3.** Date correction and changed DTaP dose 2 eligibility.

![S3 correction and recalculation](screenshots/S3_correction.png)

**Figure 6, S4.** Ambiguous reference and invalid input with unchanged history.

![S4 clarification and validation](screenshots/S4_validation.png)

**Figure 7, S5.** Mock service error and successful retry.

![S5 service failure and retry](screenshots/S5_failure.png)

## 6. Tests and observed results

The local command `python3 -m unittest discover -s tests -v` ran **11 tests and finished with `OK` on 2026-12-11**. All five scenarios met their success conditions. The confirmation and failure scenarios compare history before and after each write to check that a failed or unconfirmed proposal leaves the record intact. The table records expected and locally observed outcomes. Figure 8 shows the lab execution of the same 11 tests with a successful exit.

| Scenario test | Expected result | Actual local result |
|---|---|---|
| Due-dose lookup | DTaP dose 1 is due at age 60 days | DTaP dose 1 appeared in the due list; pass |
| Confirmed write | Dose absent before `yes`, recorded afterward | History changed from `[]` to DTaP dose 1 dated 2025-03-02; pass |
| Contextual correction | “change it” updates the focused DTaP dose | Date changed from 2025-03-02 to 2025-03-05 in the test; pass |
| Due-date recalculation | Later due date uses the corrected first-dose date | DTaP dose 2 was ineligible on 2025-06-30 and eligible on 2025-07-08; pass |
| Unknown vaccine, negative | MMR absent from the sample schedule is rejected | Assistant reported that MMR dose 1 was absent, with no write; pass |
| Malformed date, negative | Invalid calendar date is rejected | Assistant asked for a valid YYYY-MM-DD dose date; pass |
| Missing prior dose, negative | Dose 2 requires a recorded dose 1 | The assistant asked for DTaP dose 1 first; pass |
| Ambiguous reference, negative | Unresolved “it” triggers a question | Assistant asked for vaccine and dose; pass |
| Mock service error, negative | Failed write leaves history unchanged and retry succeeds | History was empty after failure, then contained one dose after retry; pass |

**Figure 8, S6.** Automated test output from Prayogshala.

![S6 test output](screenshots/S6_tests.png)

## 7. Limitations and Phase II plan

The parser recognizes a limited set of English phrases. The schedule and intervals are synthetic and have no clinical status. The record lasts only for the current Python process. Phase II could evaluate broader language handling, a reviewed schedule source, persistent synthetic records, and operational monitoring. These are proposed extensions to the same project and repository.

## 8. Individual contribution record

| Member | Component and source | Implementation challenge and solution | Commit evidence | Video time |
|---|---|---|---|---|
| Pudur Swetha · 2025AA05814 | Extraction and session state, `04_member_swetha_extraction.py` | Store the focused dose so a later correction can refer to “it”. | [0890121](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant/commit/08901215128a1e6e3095a0ae77a44437844e6801) | 11:05–14:20 |
| Chakka Sri Tejaswi · 2025AA05998 | Schedule and integration, `02_member_tejaswi_schedule.py` | Recalculate eligibility using both the birth date and the interval from the preceding dose. | [356b4cd](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant/commit/356b4cd2b2f77a24eb49f3306790a98c337b5c8e) and [5de59b2](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant/commit/5de59b2294951dfe87049df73db388caf8e3fe57) | 03:00–06:35 |
| Nersu Hemalatha · 2025AA05550 | Dialogue and mock writes, `03_member_hema_dialogue.py` | Keep the pending change when the mock write fails so the parent can retry. | [e55c8b4](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant/commit/e55c8b42c8967bec5e803aa44458b25eeb750ed1) | 06:36–11:04 |
| Venna Veda Rishika · 2025AA05611 | Public API and notebook, `01_member_veda_api.py` | Expose confirmed history through summary() so the notebook can show the effect of a write. | [d547692](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant/commit/d5476922fd71acf8c8263448202b3300afc6b74f) | 00:00–03:00 |

## 9. References and AI assistance

The course handout `Conversational_AI_Assignment-1_VS.pdf` supplied the project requirements and Group 148 allocation. The vaccine schedule and intervals in this project were invented as synthetic demonstration data. They are not taken from a medical guideline. OpenAI Codex assisted with initial code, tests, notebook, diagrams, and report drafting. Codex also assisted with integration, the Streamlit interface, and report preparation.

## Appendix A. Actual local conversation transcripts

These transcripts were generated from the application in the local workspace on 2026-12-11. The corresponding lab outputs appear in Figures 3–7.

### UC1 - collect context and answer due query

```text
Parent: My child is Asha, born 2025-01-01
Assistant: Tell me a dose to record, such as 'DTaP dose 1 on 2025-03-16', or ask which doses are due.
Parent: Which vaccines are due?
Assistant: According to the synthetic sample schedule, currently due: HepB dose 1 (due from 2025-01-01); DTaP dose 1 (due from 2025-03-02); IPV dose 1 (due from 2025-03-02); Hib dose 1 (due from 2025-03-02); PCV dose 1 (due from 2025-03-02); Rotavirus dose 1 (due from 2025-03-02).
```

Final synthetic history: []

### UC2 - confirmed mock history write

```text
Parent: born 2025-01-01
Assistant: Tell me a dose to record, such as 'DTaP dose 1 on 2025-03-16', or ask which doses are due.
Parent: DTaP dose 1 on 2025-03-02
Assistant: Please confirm recording DTaP dose 1 on 2025-03-02 by replying yes.
Parent: yes
Assistant: Recorded DTaP dose 1 on 2025-03-02 for the child.
Parent: Which vaccines are due?
Assistant: According to the synthetic sample schedule, currently due: HepB dose 1 (due from 2025-01-01); IPV dose 1 (due from 2025-03-02); Hib dose 1 (due from 2025-03-02); PCV dose 1 (due from 2025-03-02); Rotavirus dose 1 (due from 2025-03-02); DTaP dose 2 (due from 2025-05-01).
```

Final synthetic history: [{'vaccine': 'DTaP', 'dose': '1', 'date': '2025-03-02'}]

### UC3 - contextual date correction

```text
Parent: born 2025-01-01
Assistant: Tell me a dose to record, such as 'DTaP dose 1 on 2025-03-16', or ask which doses are due.
Parent: DTaP dose 1 on 2025-03-02
Assistant: Please confirm recording DTaP dose 1 on 2025-03-02 by replying yes.
Parent: yes
Assistant: Recorded DTaP dose 1 on 2025-03-02 for the child.
Parent: change it to 2025-06-10 instead
Assistant: This will correct DTaP dose 1 from 2025-03-02 to 2025-06-10. Please confirm recording DTaP dose 1 on 2025-06-10 by replying yes.
Parent: yes
Assistant: Recorded DTaP dose 1 on 2025-06-10 for the child.
Parent: Which vaccines are due?
Assistant: According to the synthetic sample schedule, currently due: HepB dose 1 (due from 2025-01-01); IPV dose 1 (due from 2025-03-02); Hib dose 1 (due from 2025-03-02); PCV dose 1 (due from 2025-03-02); Rotavirus dose 1 (due from 2025-03-02); DTaP dose 2 (due from 2025-07-08).
```

Final synthetic history: [{'vaccine': 'DTaP', 'dose': '1', 'date': '2025-06-10'}]

### UC4 - unknown item and ambiguous reference

```text
Parent: born 2025-01-01
Assistant: Tell me a dose to record, such as 'DTaP dose 1 on 2025-03-16', or ask which doses are due.
Parent: change it to 2025-03-05 instead
Assistant: Which vaccine and dose do you want to correct? Include its name, dose number, and new date.
Parent: MMR dose 1 on 2025-03-02
Assistant: MMR dose 1 isn't in this sample schedule. I haven't changed the record.
```

Final synthetic history: []

### UC5 - simulated service failure and retry

```text
Parent: born 2025-01-01
Assistant: Tell me a dose to record, such as 'DTaP dose 1 on 2025-03-16', or ask which doses are due.
Parent: DTaP dose 1 on 2025-03-02
Assistant: Please confirm recording DTaP dose 1 on 2025-03-02 by replying yes.
Parent: yes
Assistant: The mock history service is unavailable. No dose was saved. Reply yes to retry or no to cancel.
Parent: yes
Assistant: Recorded DTaP dose 1 on 2025-03-02 for the child.
```

Final synthetic history: [{'vaccine': 'DTaP', 'dose': '1', 'date': '2025-03-02'}]
