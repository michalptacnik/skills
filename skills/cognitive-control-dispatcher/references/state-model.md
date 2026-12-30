# Minimal State Model

## Purpose

Preserve enough durable cognition to resume projects, detect consequential external changes, and improve the human-AI workflow without maintaining a life-management database.

## Workspace

Use an agent-owned persistent folder named `COGNITIVE CORE` after persistence is verified.

```text
COGNITIVE CORE/
  manifest.json
  portfolio.json
  projects/
  cognitive-patterns.md
  experiments.jsonl
  decisions/
  handoffs/
  sources.json
  intake/
    gmail-checkpoint.json
    calendar-checkpoint.json
  archive/
```

Do not create a global ACTIVE or NEXT queue. Do not create a parallel spreadsheet.

## manifest.json

```json
{
  "schema_version": 2,
  "canonical_storage": "agent-owned-files",
  "migration": {
    "status": "not_started",
    "source": null,
    "verified": false,
    "gaps": []
  },
  "last_system_review": null
}
```

## portfolio.json

Use the portfolio as a sparse index, not a task board.

```json
{
  "schema_version": 2,
  "updated_at": "RFC3339",
  "projects": [
    {
      "id": "PR-0001",
      "name": "",
      "area": "",
      "status": "engaged|waiting|dormant|closed",
      "state_path": "projects/PR-0001.md",
      "conversation_label": null,
      "next_external_trigger": null,
      "last_meaningful_change": "RFC3339"
    }
  ],
  "unassigned_signals": []
}
```

Do not rank projects unless the user explicitly asks for prioritization. Status describes reality; it does not impose one global focus.

## Project state

Keep each file concise enough for rapid restart.

```text
# PROJECT - [Name]

ID:
Area:
Status:
Last meaningful update:

## Objective
What durable outcome makes this project worth doing?

## Active cognitive target
The single question, model, contradiction, decision, artifact, experiment, or outcome being advanced in this project conversation.

## Best current model
Separate established facts and documents, direct statements, unverified reports, disputed allegations, inference, hypotheses, proposals, speculation, and contradictions.

## Crux / highest-value uncertainty
What most limits confidence or progress now?

## Decisions and rationale
Only settled decisions, with date and provenance.

## Current move
The smallest high-value cognitive or physical operation.

## Stop condition
What ends the current pass?

## External triggers / waiting
Dependency, owner, expected signal, and follow-up date when relevant.

## Sources
High-value source IDs, links, or local paths.

## Restart note
Exact next operation, unresolved crux, source or artifact to reopen, and stop condition.

## Durable changes
Brief dated entries only.
```

Do not turn project state into a transcript, backlog, or exhaustive chronology. Store detailed evidence separately and link it.

## cognitive-patterns.md

Store reusable, evidence-calibrated patterns.

```text
# Cognitive Patterns

## Confirmed useful patterns
Pattern:
Evidence:
Useful intervention:
Boundary conditions:
Last tested:

## Candidate patterns
Hypothesis:
Supporting observations:
Disconfirming observations:
Next test:
Confidence:

## Retired patterns
Pattern:
Reason retired:
```

Promote a candidate only after repeated support, a clear outcome, or explicit user confirmation. Do not record one-off mood states as stable traits.

## experiments.jsonl

Append one compact record per deliberate workflow experiment or evaluated intervention.

```json
{"at":"RFC3339","project_id":"PR-0001","problem":"","hypothesis":"","intervention":"","predicted_signal":"","observed_result":"","effect":"helped|mixed|failed|unknown","cost":"low|medium|high","lesson_candidate":null}
```

Do not log every interaction. Log only when the result can improve future method selection.

## Decision record

Create only when rationale will matter later.

```text
# DECISION - [Project] - [Decision]

Date:
Decision maker:
Project:

## Decision

## Criteria and evidence

## Alternatives considered

## Rationale

## Uncertainty and consequences

## Revisit trigger
```

## sources.json

```json
{
  "sources": [
    {
      "source_id": "SRC-0001",
      "type": "gmail|calendar|drive-import|user-upload|web|other",
      "external_id": null,
      "external_link": null,
      "local_path": null,
      "project_id": null,
      "captured_at": "RFC3339",
      "evidential_class": "document|direct_statement|hearsay|allegation|inference|proposal",
      "notes": ""
    }
  ]
}
```

## Migration from the old Cognitive OS

Import only:

- recognizable projects and their objectives;
- durable current models and evidence distinctions;
- settled decisions and rationale;
- waiting dependencies and real external triggers;
- high-value source references;
- restart information that remains useful;
- supported cognitive or system lessons.

Do not recreate global ACTIVE/NEXT, broad inbox taxonomies, routine change logs, stale project shells, or administrative structure that does not improve cognition.

Preserve the old source read-only until migration is verified. Record omissions and uncertainty in the manifest.
