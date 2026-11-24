# Resume My Game

Resume My Game is an AI-assisted game re-entry system designed to help players return to unfinished video games after an extended break.

The system uses authorized gameplay progress information and player notes to eventually create a personalized, spoiler-safe re-entry briefing.

## Current Prototype Status

Checkpoint 3 adds controlled retrieval and spoiler-boundary protection to the prototype.

The current prototype supports:

- A Game Entry representing the player's game and confirmed progress point
- Structured JSON progress input
- Plain text or Markdown player notes
- Input validation
- Structured progress records
- Source references
- Preservation of original submitted source information
- Retrieval of information only for the selected Game Entry
- Spoiler-boundary filtering based on the player's confirmed progress
- Withholding spoiler-sensitive information when its progress position is unknown
- Preservation of source references after retrieval

The prototype does not yet generate an AI-assisted re-entry briefing or support player review and correction. Those features are planned for the final implementation stage.

## Project Structure

```text
resume-my-game/
├── data/
│   ├── sample_progress.json
│   └── player_notes.md
├── src/
│   ├── __init__.py
│   ├── models.py
│   ├── ingestion.py
│   ├── retrieval.py
│   └── main.py
├── tests/
│   ├── test_ingestion.py
│   └── test_retrieval.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Current Workflow

```text
Authorized Progress Data + Player Notes
                 |
                 v
              Ingestion
                 |
                 v
        Structured Game Context
                 |
                 v
             Retrieval
                 |
                 v
       Spoiler Boundary Check
            /          \
           /            \
     Safe Context     Withheld
         |
         v
Future AI Briefing Generation
```

## Input Data

The prototype currently accepts structured JSON progress information using the format defined in the project design.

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

Player notes are supplied separately as plain text or Markdown.

## Spoiler-Boundary Rules

The current prototype uses the player's confirmed progress order to determine whether spoiler-sensitive information can be returned.

The retrieval system follows these rules:

- Non-spoiler-sensitive information can be returned normally.
- Spoiler-sensitive information at or before the confirmed progress boundary can be returned.
- Spoiler-sensitive information beyond the confirmed progress boundary is withheld.
- Spoiler-sensitive information with an unknown progress position is withheld instead of automatically included.
- Information belonging to another Game Entry is not returned.

The system does not delete withheld information. It keeps the original record available while preventing it from entering the normal retrieved context.

## Source Preservation

Each progress item keeps the `source_id` of the Source Record it came from.

This allows retrieved information to remain traceable to the original authorized input.

The original JSON progress submission and player note are also preserved unchanged during ingestion.

## Running the Prototype

Install the required dependency:

```bash
python -m pip install -r requirements.txt
```

Run the prototype:

```bash
python -m src.main
```

The current demo displays:

- The selected game
- The confirmed progress boundary
- Safe retrieved gameplay context
- Source IDs
- Player notes
- The number of spoiler-sensitive items withheld
- The reasons those items were withheld

The withheld spoiler text is not displayed as normal retrieved context.

## Running the Tests

Run:

```bash
python -m pytest
```

Current result:

```text
7 passed
```

The current automated tests verify:

- Valid prototype JSON can be ingested
- Required fields are validated
- Malformed input is rejected
- Original progress data and player notes remain preserved
- Post-boundary spoiler content is withheld
- Spoiler-sensitive content with an unknown progress position is withheld
- Context from another Game Entry is not returned
- Source references remain attached after retrieval

## Checkpoint 3 Results

The sample game has a confirmed progress boundary of Chapter 4.

The retrieval component correctly returns three safe items:

```text
[objective] Reach the Northern Gate
[equipment] Iron Sword
[reminder] Healing abilities can be upgraded at camp.
```

Two spoiler-sensitive story items are withheld:

```text
WITHHELD - beyond confirmed progress boundary
WITHHELD - unknown progress position
```

This demonstrates that the prototype can retrieve authorized gameplay context without allowing known or uncertain spoiler-sensitive information into the normal context passed to later components.

## Planned Final Stage

The final implementation stage will add:

- AI-assisted candidate context generation
- Standard re-entry briefing sections
- Visible distinction between source-supported, inferred, uncertain, and conflicting information
- Player review and correction
- Briefing regeneration
- End-to-end validation of the complete prototype

The final system will continue to preserve original source information and will not modify game saves or make gameplay decisions for the player.