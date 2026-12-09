---
name: project-architecture
description: Create or update architecture and project-context documentation that explains the implemented system and helps readers navigate its code. Use when writing or maintaining ARCHITECTURE.md, PROJECT-CONTEXT.md, or an equivalent overview of an existing project.
---

# Project Architecture

Document the implemented system so a human or a fresh agent can understand
its purpose, follow its important interactions, and locate relevant code
without broad rediscovery.

Connect concepts to implementation locations. Explain responsibilities,
relationships, boundaries, and important behavior at a level that remains
useful across individual tasks.

## Establish the documentation scope

Determine whether the request is for initial documentation, a full refresh,
or a focused update.

Read applicable instructions and relevant existing documentation. Preserve
the project's organization and terminology where they remain useful.

Use `docs/ARCHITECTURE.md` relative to the project root as the default for
a new document. Respect a user-specified destination. If an equivalent
architecture or project-context document already exists, update it rather
than creating a competing explanation.

Describe the current implementation. Keep proposed changes in planning
documents and session progress in handoffs.

## Ground the explanation in the project

Survey the project structure before choosing what to inspect. Identify
major applications, packages, configuration areas, entry points, tests,
and external integrations as relevant.

Use existing documentation as a starting point to verify. Inspect actual
source, manifests, configuration, callers, and tests to establish the
important facts and relationships.

Trace representative execution or data flows through their relevant
components. Inspect additional paths when behavior differs materially
between subsystems.

For project-wide documentation, cover the major parts of the project,
including those unrelated to the latest task. Avoid exhaustive file
reading when targeted inspection can establish the required context.

For focused updates, inspect the affected area and its relationships.
Expand the investigation when findings reveal wider documentation drift.

Distinguish implemented behavior, configuration, test evidence, and
observed runtime behavior. Source inspection alone does not establish
that a feature works in a running or deployed environment.

Label unresolved questions and limits of inspection. Do not present
inferred design intent or an incompletely checked absence as fact.

## Explain the system at useful levels

Adapt the structure to the project. Include the following material where
it helps understanding; omit empty or irrelevant sections.

### Project overview

Explain the problem the project solves, its main capabilities, and its
users or consumers.

Identify the system's boundaries and important external dependencies.
Define project-specific terminology needed for the rest of the document.

### Project map and entry points

Provide a selective, annotated tree or equivalent map of meaningful
directories and files.

Identify where execution begins and where the main responsibilities live.
Include configuration, tests, scripts, or generated artifacts when they
matter to navigation.

Choose depth according to usefulness. Exclude dependency installations,
build output, and exhaustive inventories unless their role needs explaining.

### Components and relationships

Explain what each major component owns, the interfaces or concepts it
exposes, and its important dependencies.

Connect these explanations to actual repository paths and meaningful
symbols. Make interactions and boundaries clear enough that readers can
locate the implementation of a behavior.

Describe architectural constraints and invariants when supported by
project instructions, design records, tests, or sufficient implementation
evidence. Distinguish an observed pattern from an intentional rule.

Avoid repeating the same descriptions in both a directory map and a
component list.

### Important flows and state

Describe representative workflows from their trigger or input through
processing to output or side effects.

Explain where important state lives, who owns it, and how it changes.
Include persistence, background work, or external communication when
these affect understanding.

Use a small diagram when it makes relationships or ordering clearer.
Keep diagram names consistent with the prose and implementation. Include
only levels of detail that help the reader.

### Cross-cutting behavior and constraints

Explain concerns that materially affect several components, such as
configuration, validation, authentication, error handling, concurrency,
logging, or deployment boundaries.

Select what matters to this project. Avoid turning the document into a
generic checklist or imposing an architectural pattern that the project
does not use.

### Navigation, references, and limitations

Identify useful starting points for common areas of work and the relevant
tests or fixtures.

Link to deeper documentation with a short explanation of what it covers
and when the reader should consult it.

Record important known limitations and unresolved architectural questions.
Separate established limitations from suspected issues. Keep investigation
backlogs and proposed remedies in their appropriate documents.

## Choose detail that earns its place

Prioritize information that is difficult to infer from a quick lookup:
component relationships, ownership of state, boundaries, unusual behavior,
and supported reasons behind consequential decisions.

Include readily discoverable details when they materially improve
orientation. Avoid copying full dependency lists, configuration files,
function inventories, or implementation blocks.

Use repository-relative paths and stable symbol names. Add precise line
references only when they provide enough value to justify their maintenance.

Keep the explanation understandable without the original conversation.
Provide essential context directly and use references for deeper detail.

Around 800–2,000 words is a loose guide for a substantial project overview,
not a minimum or a hard limit. Use less for simple projects. Preserve
necessary information when complexity requires more space.

Respect existing detailed documentation rather than duplicating it or
automatically splitting it into new files.

## Update coherently and preserve useful stability

Reconcile changed facts across the document. A component change may affect
the project map, responsibility descriptions, flows, diagrams, and links.

Remove obsolete explanations instead of appending contradictory updates.
Keep historical reasoning only when it still explains a current constraint
or decision; reference a decision record when one exists.

Preserve accurate wording, headings, and ordering when they remain useful.
Make localized edits instead of regenerating unchanged sections for style.

Avoid unnecessary timestamps, inventories, and cosmetic changes. Record
inspection scope or dates when needed to explain the reliability or limits
of a claim.

Accuracy, clarity, and usefulness take priority over cache reuse. Rewrite
or reorganize whenever that produces better documentation. Never preserve
stale or confusing material for caching.

Treat cache friendliness as a secondary optimization. Do not claim an
improved cache-hit rate without measurements from the relevant workflow.

## Check the documentation before presenting it

Perform one focused read-through against the inspected project:

- Can a new reader explain the project's purpose and system boundaries?
- Are the major components, responsibilities, and relationships represented?
- Can the reader locate important entry points, implementation, and tests?
- Do descriptions and diagrams agree with the inspected source and configuration?
- Are architectural rules, design reasons, and behavioral claims supported?
- Are uncertainties and inspection limits clear?
- Do references resolve, and do they explain when deeper reading is useful?
- Has the document avoided stale information, unnecessary duplication,
  secret values, and unrelated planning or session history?

Verify commands against the project's actual definitions when including
them. Execute checks when needed to establish a documented claim and within
the authorized scope. Do not require a full test run merely to update prose.

Fix concrete gaps and contradictions, then inspect the corrections.

Present the saved path and briefly report the coverage, important updates,
verification performed, and remaining limitations.

Writing architecture documentation does not authorize changing the
implementation, introducing new project rules, or restructuring unrelated
documentation.
