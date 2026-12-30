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
