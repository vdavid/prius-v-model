# The private catalog database

`private/catalog.sqlite`, built by `go run ./cmd/parts import` from the pages in `private/pages/`. It's rebuilt as a whole and swapped in, so open it read-only, keep it open briefly, and store nothing of your own in it. Never copy its tables into git.

- **`numbers`**: every part number once. Start here when you want them all.
  - `number` (`43512-42050`), `plain` (`4351242050`).
  - `seen_as`: `line` (the catalog lists it), `drawing` (a standard fastener that's only drawn), or `link` (known only as an older, newer, or alternative number).
  - `applies`: `yes`, `no`, `unknown`, or null for a `link`.
- **`number_links`**: `number`, `other`, `kind`. `replaced_by`: `other` is the newer one. `alternative`: either fits. It grows with every part page that's fetched (`-details`), so a missing link doesn't mean that there is none. Chains can run in circles.
- **`lines`**: one per part number, group, and period: `id`, `grp`, `number`, `name`, `from_month`, `to_month`, `ended`, `has_note`, `detail_read`, `notes`, `model_period`, `destination` (unexplained codes), `applies`, `why`.
- **`groups`** (`code`, `name`), **`sections`** (`id`, `name`), **`section_groups`** (`section`, `grp`).
- **`figures`** (`key`, `from_month`, `to_month`, `image_url`), **`section_figures`**, **`figure_lines`** (`figure`, `line`).
- **`callouts`**: the labels on a drawing: `figure`, `code`, `listed`, and `x`, `y`, `w`, `h` in percent of the picture. `code` is a group, or a standard fastener's number when `listed` is 0. A four-digit `code` there points to another section.
- **`line_codes`** (`line`, `code`, `meaning`), **`info`** (the catalog's own tables, as JSON rows), **`meta`**.

Most likely on this car: `select number from numbers where applies = 'yes'`. Then `unknown`.

After a change to the rules in `internal/catalog/applies.go` or to `private/car.json`, run `go run ./cmd/parts import -offline`. An import that was started before the change writes the old answers when it ends, so run it again then.

## Asking about this very car

`go run ./cmd/epc "which rear caliper does this car have, and what holds it?"` asks toyotaepc.com about this chassis number. It takes about half a minute, and it says more than our database: quantities, dates, and notes in plain words.

- **When**: a line is `unknown`, several numbers say `yes`, or you need a quantity. First look in the database.
- **Ask for a whole assembly in one question**, by catalog name or position code. It has at most eight calls per question.
- **Only about the parts you're modeling.** Never walk through all sections: the site's terms forbid bulk downloads.
- **Read-only**: no purchases, upgrades, or account changes. Its repair manual is locked, so there are no torques or limits.
- Answers stay in `private/epc/`, and the same question is answered from there. `-fresh` asks again.
- **Its words are Claude's summary**: take numbers, dates, and notes from it, and check its guesses. In `parts/`, the source is `toyotaepc`.
- It needs David's sign-in to the `toyotaepc` connector in Claude Code. If it says that it has no such tool, that's gone: tell David.
