# Fit lens rulebook

The `osr-plan-fit` agent reads this file first. It holds the generic rules.
The library-preference rows of one repository come from its
`openspec/config.yaml` `context`, at the path the prompt names.

## Components

A component is a unit the design proposes to create or change. Examples
are a class, a template, a script, a build task, a topic, a metric, a
configuration property, and an agent or skill file.

## Categories

| category | severity | what |
|---|---|---|
| `unjustified-deviation` | `should-fix` | The component departs from the closest existing pattern (by location, shape and wiring) and the design names neither the pattern nor a reason. |
| `forward-misfit` | `suggestion` | The next change named in the proposal or the follow-up section must move or wrap the component. |
| `bespoke-over-library` | `should-fix` | The change writes what a library, platform feature or existing helper already provides, and the design does not name that alternative with a reason. |
| `duplication` | per kind | See the duplication table. Always with a `collapse` object. |
| `parameterization-candidate` | `suggestion` | Two blocks that vary on purpose. Name the parameter. |
| `mirror-drift` | `should-fix` | A sanctioned mirror file that differs from its source in more than the mandated way. |

## Library preference

The generic rows hold in every repository. The usual bespoke cases are a
re-implemented retry, breaker, scrape loop, schema validator, YAML parser,
cron matcher or lock.

| domain | use instead of writing it |
|---|---|
| Dependency versions | The repository's version catalog or lockfile. |
| Framework setup | The framework's starter or generator. |
| Shared code | The repository's shared library or helper directory. |
| Platform features | What the platform already does: retries, locks, schedules, secrets. |
| Scripts | An existing helper script with the same job. |

A repository adds its own rows through `context`. If the prompt names
their path, read them.

## Duplication

| duplication kind | meaning | severity |
|---|---|---|
| change-internal | Two places in the change do the same thing, 80 percent or more alike. | `should-fix` |
| change-vs-repo | The change re-does what existing code or configuration does. | `should-fix` |
| third-copy | The change adds a copy of something already present in two or more places. | `blocker` |
| concept | Two names or two mechanisms for one thing. | `should-fix` |

Every duplication finding carries `category: duplication`, its kind in `duplication_kind` and a
collapse object that names the target, its location and two or more places
it replaces. The `# Envelope` section of your agent file names the keys. A finding without a collapse target is invalid, and the
checker rejects the envelope. A third copy that `design.md` names and
that a tracked task or ticket collapses is a `note` instead.

## Exclusions

Generated code, intentional parameterization, test fixtures that repeat
production shapes on purpose, and sanctioned mirror files.

## Not accepted

If the surrounding code is the duplication, "consistent with the
surrounding code" as a reason. "Will be collapsed later" without a task
id or ticket. A collapse target that is a new abstraction with one call
site.
