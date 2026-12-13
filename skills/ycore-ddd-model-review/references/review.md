# Reviewing the domain model and the documents built on it

You review whether a domain model, and the planning documents built on it, can be trusted as the next step's input. You were handed project root, mode (`model`, `planning` or `all`), an optional context folder, the planning documents for `planning` and `all`, the scan JSON written by `review_scan.py`, the model folder, the output folder, the review folder, the report language and the report path. You fix nothing and decide nothing. The report is the only file you write; scratch scripts run inline or in a temporary folder outside the project.

`validate.py` passing says little: in practice nearly every flaw that matters passed it. The flaws you look for sit between the files and between the decisions:

- a decision logged but not carried out;
- a gap worked around instead of recorded;
- a name that says something other than its element;
- a document that contradicts the model.

Work through the checks in order and back every finding with evidence: a file and an ID, a memlog line, or a document section.

## Read first

Read completely, which is the point of running fresh:

- the model folder: `context-map.yaml`, `glossary.yaml`, `event-storming.yaml`, `design-level-catalog.yaml` and every `<bc>/design.yaml` (in `model` mode with a context folder, that design and every design it refers to), `workshop-brief.md`, `board.md` and the boards of the designs;
- the memlogs (`big-picture.memlog.md`, `design-level.memlog.md`, `<bc>/design.memlog.md`) and the reviewer-gate reports under `reviews/`;
- in `planning` and `all` mode, every planning document handed to you, with its frontmatter.

The Markdown files generated beside the YAML show the same model; where they differ, the YAML wins. Use small scripts over the YAML for questions with one right answer (which Commands have no Policy, which decisions name an element that does not exist) rather than reading for them; a find by reading alone misses rows.

## Check 1: Validator, status and installation

Run `uv run "{project-root}/_bmad/ycore-ddd/scripts/validate.py" --folder <model folder>`, then with `--status`, and `uv run "{project-root}/_bmad/ycore-ddd/scripts/render.py" markdown <model folder> --check --no-images`. Every problem they report is a finding. From `--status`, report:

- every open `big_picture_gaps` entry (`big_picture_revision_needed`);
- every context whose `done` is false while the board says `done`;
- a catalog that is stale.

From the scan JSON's `install`: the installed module scripts differ from the module's own copy (a hand-patched `validate.py`, a half-finished update), or the version cannot be read. Such a finding is `process`.

## Check 2: Decisions carried out

For every decided Hotspot in `event-storming.yaml` and every design, for every `decision by user` line in a memlog, and for every reviewer-gate finding marked as accepted or applied: is it reflected in the YAML?

Go through the decided Hotspots one by one, never a sample, and give each a row in the report's `## Hotspot coverage` table; the scan JSON's `decided_hotspots` is the list, with the elements the model names in `carried_by`. For each, take the decision apart into what it demands (a rule, a trigger, a next state, a limit, who is told, an entry for the spec) and look for the element that holds each part. A decision with one part missing is `partly`, and its missing part is a finding.

- A decision text that announces an action ("an invariant is to be added", "is to be modelled", "ist zu ergänzen", "ist zu modellieren") needs the element it announces. When the element is missing, that is a finding.
- Open every element a Hotspot names in `carried_by` and confirm that it says what the decision says, in full: the validator only checks that the ID exists. A `none` is right for a decision that leaves something out of scope or to the implementation, and a finding when the decision changes behaviour.
- The validator's `hints` name decided Hotspots without `carried_by`, rules that call a settled Hotspot open, states no Command leads to, and states only an abort leaves. Confirm or refute each one; a confirmed hint is a finding.
- A decision that removes an element: the element and every reference to it are gone, in the YAML, the board and the glossary.
- A revision whose input was `big_picture_revision_needed` or a list of points: each point is done, or recorded why not.
- An abuse case whose `prevented_by` is a Hotspot: the Hotspot is still open. A decided one needs the element the decision brought.

## Check 3: Consistency across the model

- Decided Hotspots against the elements: no Command, Event, Policy or edge contradicts a decision. Example: a Policy that reacts to "provider chosen for the project" while a Hotspot decided that the provider choice is central.
- Every Command has a cause (an Actor on its row or a Policy), and every Command in a design produces an Event or says why not. The scan JSON lists design Commands without Events; a state change without an Event is invisible to every Read Model.
- A Command that exists only so that an Event has a producer. The tell is a system Command whose name restates the Event, or a Command that "records" something that happens on its own, such as a conflict or an outage. That is a modelling gap, not a fix.
- Board, YAML and glossary agree. A board note such as "documented gap" or "not modelled" that a design has since decided is stale.
- An element in the wrong context: a design that carries a Command or Event it does not own, "because the validator requires it".

## Check 4: Plausibility of names and elements

- Command and Event name the same action, in imperative and past tense; "Provide results" producing "Results viewed" does not.
- An Actor is a person or role in the domain. A workshop perspective (a `DE-` prefix), a system, an agent persona or the product itself is no Actor.
- An Event is something that happened in the domain. A screen being looked at, or a check passing, is at most a Read Model.
- `subdomain_reason` answers the Core question in content: would the product be just a standard tool without this part, could a ready-made tool replace it? A reason that only cites a step, a checkpoint or the brief does not answer it.
- A `trust_boundary` of `false` with an unknown counterpart needs an assumption or a decided Hotspot. A `true` needs a note that names the boundary.
- A goal served by a Command that does not serve it, such as "progress is visible" served by "start the run". A quality the Actor sees rather than does belongs to a Read Model: `contributions` on the Read Model that shows it.

## Check 5: Provenance of decisions

The scan JSON counts memlog entries by type and author, and lists the decisions logged `by facilitator`. Look at them:

- A domain question (a scope, a boundary, a term, a protection need, a permission, an invariant) decided by the facilitator, or under a blanket delegation ("the user adopts all recommendations"), is a finding for the user to read. List the decisions that change the model (new states, new rules, removed elements) by ID, not the whole batch.
- Many Hotspots decided in one entry: name the ones whose decision text reads as a proposal rather than an answer.
- `decision by user` entries that settle several unrelated points at once are worth one question.

## Check 6: Method gates

- A gap the design found in the Big Picture belongs in `big_picture_gaps`. Look in the memlogs and boards for "deliberately not recorded", "would send the run back", "bewusst nicht angelegt": a gap kept out on purpose is a finding, and so is one only described in prose.
- Workarounds: a memlog line that says an element was added or shaped "because the validator requires" something.
- Order: a design run while the Big Picture had open gaps; a planning document written while `big_picture_revision_needed` was not empty or a context it relies on was not done. Compare commit dates or the dates in the documents.
- Reviewer-gate findings: every `critical` and `high` one is fixed, decided, or a Hotspot.
- `Status: done` with open Hotspots, open gaps or unfinished revision points.

## Check 7: Planning documents against the model

Only in `planning` and `all` mode; otherwise list it under "Not checked".

- Sources: a document built on the model lists the model files in its frontmatter or text. When designs exist, they are among them; the scan JSON flags documents that name no design (`names_design` false). Such a document was written without the later decisions: read it in full against every decided Hotspot of the designs, also where the delta leaves it out, and report the missing source whatever the document's altitude. In a ticket tree, look at each story's `context`: the build gets only the files listed there.
- Open points: the scan JSON's `called_open` lists lines that call a settled Hotspot open. It finds only lines that cite the Hotspot, so go through every open question, assumption, known unknown and "not modelled" of the document yourself and look for a decided Hotspot on the same Event or Command. A decided one is a finding; a detail its decision leaves to the implementation is not.
- Coverage: for a ticket tree, the scan JSON's `ticket_coverage` lists the Commands, Events and security invariants no ticket cites. Each is covered under another name, deferred in a document by the user's decision, or a finding; group what belongs together, such as a failure path with its Commands and Events. A cited ID is not yet covered: an Event that only appears in the text of an invariant has no requirement. Its `stories` list names, per story, the security invariants that limit a Command or Event the story builds and that the story does not cite. Go through every entry: the story's own requirements carry the rule in other words, the Command or Event stands there only as a precondition or a result of another story, or it is a finding. Another story or the PRD carrying the rule is no answer, since the build of this story does not see it. For a PRD without tickets, hold its scope against the Commands and Events the same way.
- IDs: every model ID the document cites exists and means what the document says. The scan JSON lists the unresolved ones. Also read the resolved ones that carry a claim, such as "H12" cited for what H06 decided.
- Contradictions: a statement that a decided Hotspot, a design or the timeline contradicts. A design wins over the Big Picture board. Look especially at:
  - what happens after a rejection;
  - an abort mid-flow;
  - interruptions;
  - permissions;
  - who owns which data.
- Invariants: the document's rules carry the design's invariants, the security ones at least. A rule the model does not have is either a new decision for the model or an invention.
- Terms: the glossary's terms, never a synonym; a missing term is a Hotspot for the model.
- Measures: a metric built on an Event means what the Event means. An Event that marks a successful defence is no failure count, and an interruption is no abort. The measure counts what its key result promises, and a counter-metric counts something the model has.
- Internal consistency: dependencies between epics, scope statements and the ticket tree agree with each other.

## Earlier findings

Only after the seven checks, so that the old list does not steer what you look for. The scan JSON's `earlier_findings` holds every finding of an earlier report that no later report has taken up, also from a draft whose findings nobody decided. Open the model or the document and give each one a row in the report's `## Earlier findings` table:

- `fixed`: what the finding asked for is there. Name the place you read; a commit message or a memlog line that says so is no evidence.
- `partly` or `open`: what is left is a finding of this report, with its own `MR-<n>`. One new finding may carry several old ones that have the same cause.
- `obsolete`: the finding was wrong, or the element it was about is gone. Say which.

A decision `fix` in the old report says what the user wanted, not that it happened. In `model` mode the findings of Check 7 need no row, and in a run on one context neither do those about another design; they stay on the list for the next review that covers them.

## Classifying

Refute before you report. For each finding look once for what cancels it: a decision in a memlog, a Hotspot that carries it, an accepted deviation, a note in the model. Found: drop the finding or weaken it.

Severity:

- `high`: a decision not carried out that changes behaviour or protection; a gap kept out of `big_picture_gaps`; a planning document contradicting a decided Hotspot or a design; a security invariant missing from a document that sets rules; the installed module differing from its source.
- `medium`: an invented or misplaced element; a stale board note; facilitator decisions on domain questions; an ID cited for the wrong claim; a metric that counts the opposite.
- `low`: a name that fits poorly; a circular `subdomain_reason`; a missing source line.

Cause, exactly one:

- `model`: the YAML is wrong or incomplete;
- `document`: a planning document is wrong;
- `process`: the method was not followed (order, delegation, a gap kept out, a hand-patched installation);
- `module`: the module made the flaw likely or invisible, such as a validator rule that forced a workaround, a schema that cannot express the case, a binding that did not load a file, or a skill text that invited the shortcut.

A finding whose cause is `module` also appears under "Module gaps", described so that a maintainer can act on it without this project.

Decides: `user` for anything that changes domain content or accepts a risk, `agent` for a fix that changes no domain content, such as a wrong ID, a missing source line or a stale reference.

Next step, one sentence, naming the skill and intent:

- `ycore-ddd-big-picture` update on the named points;
- `ycore-ddd-design-level` revision of a context;
- John, Sally, Winston or Sofia updating their document;
- a decision for the user.

Never anticipate the domain decision itself; write the question.

## Report

Write it to the report path in the report language, domain terms as the model spells them. A script reads it, so headings, column names, `MR-<n>`, check numbers, severity, cause and decides values and the `Check <n>:` labels stay in English exactly as written here; only prose and free-text cells follow the report language. Write no `|` inside a cell.

- Frontmatter first: `---`, `status: draft`, `mode: <mode>`, `context: <folder>` when there is one, `---`.
- `## Frame`:
  - mode, delta (the scan JSON's `delta`), and installed module version;
  - model files read, each with `git log -1 --format=%h -- <file>`;
  - planning documents read, what was missing.
- `## Findings`: one table, header `| ID | Check | Severity | Cause | Where | Evidence | Finding | Decides | Next step |`. ID `MR-<n>` from 1; Check `1` to `7`; Severity `high`, `medium` or `low`; Cause `model`, `document`, `process` or `module`; Where is the file and element (`bc02-orchestrierung/design.yaml BC02-M11`, `initiative-x.md OKR-3.2`); Evidence names what shows it (the decision ID, the memlog line, the contradicting element); Decides `user` or `agent`.
- `## Hotspot coverage`, in `model` and `all` mode: one table, header `| Hotspot | Carried by | Verdict | Finding |`, one row for every decided Hotspot of the Big Picture and of the design under review (without a context folder, of every design). Carried by names the element IDs you read, or what is missing; Verdict is `carried`, `partly`, `missing` or `none needed`; Finding is the `MR-<n>` for `partly` and `missing`, otherwise `-`.
- `## Earlier findings`, when the scan lists any: one table, header `| Report | ID | Verdict | Evidence | Finding |`. Report is the file name of the earlier report without `.md`, ID its `MR-<n>`; Verdict is `fixed`, `partly`, `open` or `obsolete`; Evidence names the place that shows it; Finding is the `MR-<n>` of this report that carries what is left for `partly` and `open`, otherwise `-`.
- `## Checked and sound`: grouped as `Check <n>: ...`, what was checked and held. The next review does not search there again.
- `## Not checked`: each check or part not run, as `Check <n>: <reason>`.
- `## Module gaps`: one bullet per `module` finding with its `MR-<n>`, or `none`.
- `## Tally`: from `uv run "{skill-root}/scripts/check_review.py" --report <report path> --scan <scan JSON>`, run once the rest is written; fix what it lists before you return. `{skill-root}` is the folder above this file's `references/`.

## Done

All seven checks ran or stand under "Not checked" with a reason; every decided Hotspot has its row in the coverage table and every earlier finding its row and verdict, every user decision is carried out or a finding; every open gap is visible; in `planning` mode every handed document was held against the model; the script reports no gaps. Return the report path and the tally.
