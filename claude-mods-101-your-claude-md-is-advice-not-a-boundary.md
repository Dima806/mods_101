# Claude Mods 101: Your CLAUDE.md Is Advice, Not a Boundary

A rule in a document gets read once and then forgotten. The same rule as a tool-call hook fires every time, at the moment you try to break it.

I put the house rules in a CLAUDE.md file, the way every project does, then ran a realistic run of nine tool calls past them. Four broke a rule, and all four landed in the files. Wired into a hook instead, the same rules caught every one and blocked nothing clean.

You have written a file like this. A CONTRIBUTING page, a style guide, a CLAUDE.md (the file of standing instructions a coding agent reads when a session starts). It lists the rules the team agreed to: use this package manager and not that one, write the tests this way, keep the prose plain. Everyone nods. Then the work begins, the context fills with the actual task, and the rule from line 12 is forty tool calls behind you. The agent that read "use uv, never pip" types pip install under load. So do you.

A mod is a small program that changes Claude Code (the terminal version of Claude, and the Code tab in the desktop app) from the inside. It can add a panel, some status text, and the piece that acts, a hook. A hook is a function that runs at a fixed moment. The moment I care about is the tool call: the instant before the agent runs a command or writes a file. The hook sees the action first and decides whether it happens.

Mods do not run in a plain Claude chat. They run in Claude Code and the desktop Code tab, which is why a two-CPU GitHub Codespace is a fine place to build one. Claude Code runs in its terminal, and I built and ran all of this there.

**A rule in a document is advice: read once, then drifting out of attention as the work piles up. The same rule as a tool-call hook is a boundary. It fires at the moment of action and cannot be skipped.**

To put a number on advice against enforcement, I set the truth myself. I wrote 18 labelled tool calls, 8 that break a house rule and 10 that are clean, each tagged with the rule it should trip and whether that rule should block or only warn. Then I wrote a second run of 9 tool calls that mixes clean work with 4 planted violations, the kind of sequence a session actually produces. One set of rules feeds both sides: a Python module for the tests and a Node twin for the live hook read the same rule file, so the written version and the enforced version cannot quietly disagree. It runs on two CPU cores, with no GPU, no API, and no account.

![nb05_headline.png](outputs/figures/nb05_headline.png)

On the nine-step run, the document let all four violations land. Advice does not act; it hopes. The mod caught all four and passed every clean action through. Same rules, same sequence. One side watched the violation go by. The other stopped the write.

![nb05_timeline.png](outputs/figures/nb05_timeline.png)

Step by step, the difference shows per call. The five clean actions (uv sync, uv add, uv pip install, and two plain file writes) pass on both sides. On the four violations the document goes red every time, while the mod shows the catch: three blocked outright and one warned. The single warning is deliberate, and the section below says why.

## Where a rule can fire

A convention can be checked at three moments, and the moment decides how much it is worth.

![nb01_where_a_rule_fires.png](outputs/figures/nb01_where_a_rule_fires.png)

The document sits at the far left, read at the start and fading as the session runs. CI (continuous integration, the automated checks that run on a push) sits at the far right, after the change is written and after more changes have piled on top of it. The hook sits on the line itself, firing just before the write lands. Only one of the three can stop a mistake from being written at all.

![nb01_mod_surfaces.png](outputs/figures/nb01_mod_surfaces.png)

A mod has a handful of surfaces. A pane shows repo health. A status line carries the branch and the open findings. Toasts pop when something is blocked. Slash commands run the usual checks. Those four are for a person to read. The hook on tool calls is the one that acts, and it is where a rule stops being a suggestion.

## The smallest boundary

The first rule is the one everyone writes down and nobody keeps: use uv (a fast Python package manager), not pip. As advice it is forgotten by the time a dependency is needed. As a hook it is three lines of matching.

![nb02_deny_flow.png](outputs/figures/nb02_deny_flow.png)

The hook reads the command before it runs. On a match it returns a denial with the uv correction attached, and the command never executes. On anything clean it calls next, and the work continues. The agent sees the correction, not a silent failure, so the next command is the right one.

The match has to be exact about what counts. A real pip install is certain, so it blocks:

```
(?<!uv )(?<![\w.])pip[\d]*\s+install\b
```

The lookbehind is the whole trick. It blocks pip install, pip3 install, and python -m pip install, but lets uv pip install through, because the recommended command contains the letters "pip install" and a blunter rule would block the fix it is supposed to suggest.

## One rule, every disguise

A rule is only a boundary if it holds against the variants, not just the clean example in the docs.

![nb02_pip_variants.png](outputs/figures/nb02_pip_variants.png)

Four spellings of the mistake get blocked: bare pip install, pip3, python -m pip, and sudo pip. Three correct commands pass: uv pip install, uv add, and npm install. The one that separates a working rule from an annoying one is uv pip install. Block that by accident and you have trained everyone to turn the mod off.

## Three rules, and when to hold back

Three rules ship in the mod. Use uv not pip, and no em dashes, are mechanical and certain, so they block. The third is a judgement call: a test that asserts a bare constant such as a hardcoded score, instead of comparing to a planted value, is probably a weak test, but "probably" is not "certainly," so it warns and never blocks.

![nb03_per_rule_catch.png](outputs/figures/nb03_per_rule_catch.png)

Each rule catches every planted case meant for it: four of four for the pip rule, two of two for em dashes, two of two for the test-quality rule. The split in color is the discipline. **A hook blocks only when it is certain. When it cannot be certain, it warns, so a false block never stops real work.** A false block is a failure. The silent passage of a certain violation is a failure too. The job is to block the first kind of mistake and warn about the second.

![nb03_rates.png](outputs/figures/nb03_rates.png)

Across all 18 labelled cases, the mod catches every violation and blocks nothing clean: a catch-rate of 100 percent and a false-block-rate of zero. Those are the two numbers that matter, and they are measured against labels I set in advance, not eyeballed after the fact.

## The pane beside the chat

The hook acts on its own, but a person still wants to see what the repo looks like right now. That is the pane.

![nb04_pane_mock.png](outputs/figures/nb04_pane_mock.png)

It shows the state of lint, type checking, dead code, conventions, and tests, plus the open findings and what the last tool call changed. Here a pip install has just been blocked: the checks are green, a toast reports the block, and the status line reads one open finding on the branch. "Is this repo healthy right now" stops being something you run a command to learn and becomes something you can see.

## Which rule goes where

A hook is not the answer to everything. Some checks are too expensive, and some are pure judgement.

![nb06_placement_quadrant.png](outputs/figures/nb06_placement_quadrant.png)

The split runs along two lines: how mechanical the check is, and how much it costs to run. Mechanical and cheap enough to decide from a single tool call goes in the hook: pip, em dashes, the test-quality warning. Whole-repo and expensive goes in CI: dead-code analysis, the full test suite, the convention sweep over every file. Pure judgement stays as advice: naming, architecture, whether an arena measures what it claims. **The mod adds the moment-of-action boundary. It does not replace CI, and it does not replace the advice.** Each layer catches what the others cannot, so you keep all three.

## What I would take away

- A rule in a document is read once and then fades. The same rule as a tool-call hook fires at the moment of action, the only moment that can stop a mistake from being written.
- Block only what is certain. Mechanical rules such as pip and em dashes block; judgement calls such as a weak test warn. On planted cases this caught every violation and false-blocked nothing.
- Keep one copy of each rule. The hook and the tests read the same rule file here, so the enforced version and the written version cannot drift apart.
- A hook does not replace CI or advice. Put the cheap, certain, single-action checks in the hook, leave the expensive whole-repo checks to CI, and leave the judgement calls in prose.
- These numbers come from planted cases, a set I labelled myself, so the honest next step is to run the same split on your own rules.

Code, notebooks, and the mod:

https://github.com/Dima806/mods_101

The agent loop these hooks wrap around:

https://github.com/Dima806/harness_101

Another layer of the same quality stack, the clones a linter misses:

https://github.com/Dima806/semantic_duplication_101

Where the arena rule comes from, planted truth against a flattering number:

https://github.com/Dima806/data_leakage_101

Tags: Claude Code, AI Agents, Developer Tools, Software Engineering, Python

## References

1. Winters, Manshreck and Wright, Software Engineering at Google (2020), O'Reilly
2. Humble and Farley, Continuous Delivery (2010), Addison-Wesley
3. Fowler, Continuous Integration (2006), martinfowler.com
4. Hunt and Thomas, The Pragmatic Programmer (1999), Addison-Wesley
5. Anthropic, Claude Code plugin and hooks reference (2026)
