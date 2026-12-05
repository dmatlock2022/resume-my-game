# Resume My Game

Resume My Game is an AI-assisted game re-entry prototype designed to help players return to unfinished video games after an extended break.

Players returning to long-form games may forget current objectives, controls, equipment choices, story context, or what they planned to do next. Resume My Game combines authorized progress information with player notes to produce a short, spoiler-safe re-entry briefing while preserving source traceability and player control.

This project was developed for CEN 4010 - Principles of Software Engineering at Florida Atlantic University.

## Prototype Goals

The prototype demonstrates a bounded end-to-end workflow that can:

- Accept structured game-progress information
- Accept plain text or Markdown player notes
- Validate supported input
- Preserve original submitted sources
- Associate information with the correct Game Entry
- Retrieve only authorized context for the selected game
- Enforce a confirmed spoiler boundary
- Withhold spoiler-sensitive information with an unknown progress position
- Preserve source references throughout processing
- Identify conflicting values from different authorized sources
- Prepare source-supported and AI-assisted candidate context
- Keep AI-generated information visibly distinguishable from supported facts
- Allow player acceptance, correction, and rejection
- Regenerate a briefing after player review

The prototype does **not** modify game saves, control gameplay, or make gameplay decisions for the player.

---

## Architecture

Resume My Game follows a simplified Knowledge Intelligence workflow.

```text
Authorized Progress Data + Player Notes
                 |
                 v
              Ingestion
                 |
                 v
       Knowledge / Source Records
                 |
                 v
             Retrieval
                 |
                 v
       Spoiler Boundary Control
                 |
                 v
          Safe Context Only
                 |
                 v
          AI Processing
                 |
                 v
       Candidate Context Items
                 |
                 v
        Briefing Generation
                 |
                 v
          Player Review
       /       |        \
    Accept   Correct    Reject
                 |
                 v
       Regenerated Briefing
```

The AI-processing stage does not receive raw uncontrolled source data. Information must first pass ingestion, game isolation, retrieval, and spoiler-boundary controls.

---

## Project Structure

```text
resume-my-game/
├── data/
│   ├── sample_progress.json
│   ├── additional_progress.json
│   └── player_notes.md
├── src/
│   ├── __init__.py
│   ├── models.py
│   ├── ingestion.py
│   ├── knowledge.py
│   ├── retrieval.py
│   ├── ai_processing.py
│   ├── briefing.py
│   ├── review.py
│   ├── pipeline.py
│   └── main.py
├── tests/
│   ├── test_ingestion.py
│   ├── test_retrieval.py
│   └── test_final_pipeline.py
├── .gitignore
├── README.md
├── requirements.txt
└── requirements-live.txt
```

---

## Input Format

The prototype accepts structured JSON game-progress data.

Example:

```json
{
  "game_title": "Example Game",
  "progress_boundary": {
    "label": "Chapter 4",
    "order": 4
  },
  "context_items": [
    {
      "category": "objective",
      "text": "Reach the Northern Gate",
      "progress_order": 4,
      "spoiler_sensitive": true
    }
  ]
}
```

The `progress_boundary` contains a player-readable label and an integer order used by the prototype for spoiler comparison.

Each context item contains:

- `category`
- `text`
- `progress_order`
- `spoiler_sensitive`

Player notes are supplied separately as plain text or Markdown.

The repository contains synthetic sample data only. No private game-account or personal data is required.

---

## Spoiler Protection

The retrieval layer applies the confirmed player progress boundary before information reaches AI-assisted processing.

The current rules are:

- Non-spoiler-sensitive information may be returned normally.
- Spoiler-sensitive information at or before the confirmed progress boundary may be returned.
- Spoiler-sensitive information beyond the confirmed boundary is withheld.
- Spoiler-sensitive information with an unknown progress position is withheld from normal context and identified as uncertain.
- Information belonging to another Game Entry is not returned.

The withheld content remains preserved in its original Source Record but is not supplied as normal briefing context.

---

## Source Traceability

Every structured progress item keeps the `source_id` of the Source Record from which it originated.

The original JSON submissions and player notes remain unchanged after processing.

Player corrections update the reviewed candidate context without silently overwriting the original source or candidate value.

This allows the prototype to distinguish among:

- Source Supported
- AI Inferred
- Uncertain
- Conflicting
- Player Confirmed
- Player Corrected
- Rejected

---

## Conflict Handling

The sample prototype deliberately contains two different equipment values from separate authorized progress sources:

```text
Iron Sword
Steel Sword
```

The system does not automatically choose which value is correct.

Both remain visible as conflicting information until the player reviews them. The demonstration shows the player confirming one value and rejecting the other.

---

## AI Processing

The project includes an AI-processing boundary that receives only context that has already passed retrieval and spoiler controls.

The prompt requires the model to:

- Use only supplied safe context
- Avoid inventing missing facts
- Avoid spoilers
- Avoid making gameplay decisions
- Avoid silently resolving conflicts
- Identify when available information is insufficient

### Submitted Demonstration

The submitted prototype uses a **deterministic demonstration response** rather than requiring a live external model.

Run it with:

```bash
python -m src.main --demo-ai
```

The program clearly displays:

```text
AI Mode: Deterministic demonstration (no external model)
```

This simulated response is intentionally labeled `AI Inferred` and must be reviewed by the player before being treated as accepted context.

This approach allows the AI-processing, review, labeling, and regeneration workflow to be tested consistently without requiring API credentials, billing, or network availability.

An optional external-model adapter exists in the implementation for future experimentation, but live-model behavior is not used as validation evidence for this submission.

---

## Setup

Clone the repository:

```bash
git clone https://github.com/dmatlock2022/resume-my-game.git
cd resume-my-game
```

Install the required dependency:

```bash
python -m pip install -r requirements.txt
```

The required prototype only depends on `pytest` for automated testing.

---

## Run the Prototype

### Recommended Final Demonstration

```bash
python -m src.main --demo-ai
```

This demonstrates the full workflow:

1. Load authorized progress data and player notes
2. Preserve original Source Records
3. Retrieve context for the selected game
4. Apply spoiler-boundary controls
5. Identify conflicting information
6. Create source-supported candidate context
7. Add a clearly labeled deterministic AI candidate
8. Generate the initial re-entry briefing
9. Demonstrate player conflict resolution
10. Demonstrate a player correction
11. Demonstrate player approval of AI-generated context
12. Regenerate the briefing
13. Display validation results

### Source-Supported Mode

The prototype may also run without the AI demonstration:

```bash
python -m src.main
```

---

## Running the Tests

Run:

```bash
python -m pytest
```

Current validated result:

```text
15 passed
```

The tests cover:

- Valid JSON ingestion
- Required-field validation
- Malformed input rejection
- Preservation of original sources
- Cross-game isolation
- Post-boundary spoiler filtering
- Unknown-position spoiler handling
- Source-reference preservation
- Required briefing sections
- Prevention of spoiler text entering AI candidates
- Conflict visibility
- Uncertainty handling
- Controlled AI prompt input
- Player correction while preserving original values
- Player conflict resolution
- Prototype response time under the defined ten-second target

---

## Example Final Behavior

The sample player is confirmed through:

```text
Chapter 4
```

Safe context includes:

```text
Reach the Northern Gate
Iron Sword / Steel Sword conflict
Healing abilities can be upgraded at camp.
Player-created intended next actions
```

Two spoiler-sensitive story items are withheld:

```text
beyond confirmed progress boundary
unknown progress position
```

The initial briefing visibly distinguishes conflicting, uncertain, source-supported, and AI-inferred information.

The demonstration then records player review actions and regenerates the briefing using the reviewed context while keeping the original source information preserved.

---

## Validation Summary

The current demonstration produces:

```text
Original Source Records Preserved: 3
Safe Context Items: 4
Spoiler-Sensitive Items Withheld: 2
Player Review Actions Recorded: 4
```

The exact generated Source IDs change between runs because identifiers are created dynamically.

---

## Known Limitations

Resume My Game is a bounded course prototype rather than a production gaming platform.

Current limitations include:

- The prototype uses synthetic sample game data rather than information from a real gaming platform API.
- Progress boundaries use a simple integer order. Branching narratives, open-world progression, optional quests, and nonlinear games would require a more advanced representation.
- Conflict detection is intentionally limited and currently demonstrates conflicting equipment values rather than every possible contradiction.
- The submitted demonstration does not use a live external AI service. A deterministic response validates the AI-processing, labeling, player-review, and regeneration workflow without requiring credentials or network access.
- The optional live-model adapter was not used as validation evidence for the submitted prototype.
- The deterministic AI demonstration does not measure real model accuracy, hallucination frequency, or model-to-model variation.
- The system uses local files instead of a production database.
- Authentication, authorization, encrypted persistent storage, and production access controls are outside the current prototype scope.
- The command-line interface is intended as a technical demonstration rather than a finished consumer-facing interface.
- The prototype supports one controlled progression model and has not been validated across many real games.
- No direct integrations with Steam, PlayStation, Xbox, Nintendo, or individual game developers are implemented.

These limitations do not prevent validation of the prototype's main architectural controls: authorized input, source preservation, controlled retrieval, spoiler protection, candidate labeling, human review, correction, and briefing regeneration.

---

## AI-Assisted Development

Generative AI was used during development to help propose code structures, test cases, implementation alternatives, debugging ideas, and documentation.

AI-generated development work was treated as candidate work rather than automatically accepted.

Changes were reviewed against the project requirements and architecture and were validated by running the automated test suite and demonstration.

The final implementation decisions and submitted behavior remain the responsibility of the developer.

---

## Repository

GitHub:

https://github.com/dmatlock2022/resume-my-game

---

## Author

Dylan Matlock  
CEN 4010 - Principles of Software Engineering  
Florida Atlantic University