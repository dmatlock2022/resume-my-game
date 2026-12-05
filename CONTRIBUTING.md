# Contributing

Resume My Game is currently a student prototype developed for CEN 4010.

If the project is extended in the future:

1. Create a separate branch for the change.
2. Keep changes aligned with the existing architecture and requirements.
3. Preserve original source information and source references.
4. Do not bypass spoiler-boundary controls before AI processing.
5. Keep AI-generated information distinguishable from source-supported information.
6. Preserve player authority over corrections, conflict resolution, and acceptance of generated information.
7. Add or update tests for material behavior changes.
8. Run the complete test suite before submitting changes.

```bash
python -m pytest
```

Changes should not be considered complete solely because the output appears reasonable. Expected behavior and control requirements should also be validated.