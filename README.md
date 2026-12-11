# Group 148: Child Vaccination Schedule Assistant

A rule-based conversational assistant for parents. It extracts supported details from messages, keeps the child's synthetic history in session memory, calculates due doses from a JSON schedule, asks before recording or correcting a dose, and reports the current record.

**Important:** `data/02_sample_schedule_tejaswi.json` is synthetic educational data and is not a clinical schedule or medical advice. Do not use it to make healthcare decisions. The schedule requires review by course staff before submission.

## Run the Streamlit chat

From the project root on macOS or Linux, create the environment and install the pinned browser dependencies.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Start the app with the same interpreter each time. If a previous server is running, stop it with **Ctrl+C** first.

```sh
.venv/bin/python -m streamlit run streamlit_app.py
```

Open the local URL printed in the terminal. Start with a fictional child's name and birth date, then ask which doses are due. Use **Confirm dose** or **Cancel change** to respond to a proposed record change. The sidebar shows one child’s record per session. To demonstrate failure recovery, propose a dose, select **Simulate service outage (demo)**, then **Confirm dose**. Check that the record stays empty for a first dose, then confirm again to retry the save.

## Run in Jupyter

Open `01_Group148_Vaccination_Assistant_veda.ipynb` from the project directory and run its cells from top to bottom. To use your own notebook, run:

```python
from importlib import import_module

VaccineAssistant = import_module("src.05_vaccine_assistant_combined").VaccineAssistant
bot = VaccineAssistant()
print(bot.schedule["notice"])
```

Then converse turn by turn:

```python
bot.reply("My child is Asha, born 2025-01-01")
bot.reply("Which vaccines are due?")
bot.reply("DTaP dose 1 on 2025-03-02")  # proposes a write
bot.reply("yes")                       # confirms the mock write
bot.reply("DTaP dose 1 on 2025-03-03")  # correction proposal
bot.reply("yes")
bot.summary()
```

Dates accepted in messages are `YYYY-MM-DD`, `DD-MM-YYYY`, or `DD/MM/YYYY`. Chat matching is intentionally rule-based and limited to the listed vaccine names. The Python API is the main callable interface. Run the terminal chat from the project root with `python3 src/05_vaccine_assistant_combined.py`.

## Tests

From the project root run `python3 -m unittest discover -s tests -v`. The tests exercise due calculation, dose sequence, confirmation, correction, invalid birth dates, unknown vaccines, ambiguous references, summary output, and mock service errors.

## Architecture

```mermaid
flowchart LR
  U[Parent message] --> P[Rule-based extraction]
  P --> D[Dialogue manager and session state]
  D --> V[Validation against synthetic schedule]
  V -->|Due query| C[Due-dose calculator]
  V -->|Record or correction| M[Confirmation gate]
  M -->|Confirmed| R[Mock history service]
  C --> G[Response and review summary]
  R --> G
```

The schedule is loaded from JSON. `VaccineAssistant.reply` extracts supported details and routes them to validation and dialogue logic. `Session` holds the synthetic child name, birth date, dose history, pending confirmation, and transcript in memory. `due` compares the child's age with each schedule age and enforces sequence order. For later doses, eligibility is the later of the schedule age and the prior dose date plus the configured minimum interval. Correcting a previous date therefore recalculates later-dose eligibility. These intervals are invented solely for the project demo. A real deployment would require an approved schedule and secure storage.

## Evaluation and contributions

The split implementation has 11 automated tests. Five notebook scenarios cover context, confirmed recording, date correction, invalid input, and service failure with retry. The [technical report](REPORT.md) includes the screenshots, observed outcomes, and four-member contribution record. The [commit history](https://github.com/2025aa05611-dev/child-vaccination-schedule-assistant/commits/main/) provides the supporting detail.
