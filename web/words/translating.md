# Translating the parts, for agents

You translate what the site says about the car's parts into Hungarian, for David: an engineer, native Hungarian, not a mechanic, who wants to read it with pleasure. First read `glossary.md` here, `web/src/course/egr/hu.ts`, and `private/posts/oddities-hu.md` (main clone) for the tone.

- **Write Hungarian, don't translate.** Ask what the sentence says, and say that as a Hungarian who knows cars would tell a friend. Turn sentences around, join them with „mert”, „hogy”, „így”, „ezért”. No „az autó annak a…”, no passive „kerül -ásra”, no „amely” where „ami/amelyik” is what one says, no needless „egy”, and no possessive chains.
- Informal („te”), but reasons are mostly about the part and need no „te” at all.
- **Whole sentences.** English reasons often begin in the middle ("it stops noise that…", "hold the caliper…", "a wedge: a small push…"): the Hungarian begins with a capital, is a full sentence, and needs no name of the part, which stands above it. „Megfogja a zajt, ami az üreges oszlopban futna felfelé.”
- Keep each fact, number, and doubt („valószínűleg”, „úgy tűnik”), and add none.
- Typography: „így”, 3,6, 0,5 mm, 10 000, 4044, – with spaces for asides, 20–30 for ranges.
- One English word, one Hungarian word: the glossary decides. What's missing there: use what a Hungarian workshop says, and list it in your report.
- Names: short, as a mechanic would find them. They have to be different from each other where the English ones are.

**In**: a file with lines `key<TAB>English`, in order: `n…` is a part's name, and below it `p…` its reason, `c…` how it compares to other cars, and `f…n`/`f…t` a feature's name and text. **Out**: a file with `key<TAB>Hungarian`, every key once, in the same order, nothing else.

**English fixes**: where the English is a riddle, too clipped to understand for somebody who's never seen the part, or wrong, add a line `key<TAB>better English` to the second out file. Only those: most are fine as they are. Whole, friendly, plain sentences, the same facts.

Read your Hungarian once more at the end, only as a reader, and fix what sounds stiff.
