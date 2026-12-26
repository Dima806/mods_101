# Claude Mods 101: Your CLAUDE.md Is Advice, Not a Boundary

A rule in a file let four violations through. The same rule as a tool-call hook caught every one.

I built 18 small test cases, 8 that break a house rule and 10 that are clean, so I knew the right answer for each before I measured anything. Then I ran 9 of them as one session, 5 clean actions and 4 violations. With the rules living only in a CLAUDE.md file (the standing instructions a coding agent reads at the start of a session), nothing runs at the point of action, so on the same replayed sequence all 4 violations landed. Move the same rules into a tool-call hook (a check that runs the instant before the agent takes an action, like a command or a file write) and 3 were blocked, the 4th drew a warning, and the clean calls went through.

![nb05_headline.png](outputs/figures/nb05_headline.png)

**The gap is timing: by the time the agent acts, the file has been read and set aside, and the hook is the only thing still running.** On that run the file caught nothing, while the hook blocked three violations before they ran and flagged the fourth with a warning that let it proceed, which is what I wanted.

A note on method: I used an AI assistant to help draft and edit this writeup. The mod, the experiment, and the numbers are mine, and I checked every figure against the data.

You've written a file like this. A style guide, or a page of house rules everyone agreed to: use this package manager not that one, write the tests this way, keep the prose plain. Everyone nods. Then the work starts, the context fills with the task, and the rule you read at the start is dozens of tool calls behind you. The agent that read "use uv, never pip" (uv is a fast Python package manager, pip the usual one) types pip install under load, and so do I.

A mod is a small program that changes Claude Code from the inside. Claude Code is the terminal version of Claude and the Code tab in the desktop app. The hook is one thing a mod can add: when the agent is about to run a command or write a file, the hook sees it first and decides whether it runs.

Mods don't run in a plain Claude chat. They run in Claude Code and the desktop Code tab, which is why a two-CPU GitHub Codespace (a small cloud computer you code in) is a fine home for one: Claude Code runs in its terminal, and I built and ran all of this there.

![nb05_timeline.png](outputs/figures/nb05_timeline.png)

Call by call, the two sides line up. The five clean actions pass on both runs: uv sync, uv add, uv pip install, and two plain file writes. They split only on the four violations, invisible to the file and acted on by the hook.

## Where a rule can fire

A convention can be checked at three moments, and where it fires decides how much it can do.

![nb01_where_a_rule_fires.png](outputs/figures/nb01_where_a_rule_fires.png)

The document is read at the start and then fades. CI (the automated checks that run after you push code) only runs once the change exists, with more changes already piled on top. The hook is the one checkpoint on the line itself, a beat before the write lands, which is why it is the only one that can stop a mistake from being written.

![nb01_mod_surfaces.png](outputs/figures/nb01_mod_surfaces.png)

A mod has two kinds of surface. The ones you read: a pane beside the chat, a status line (a one-line readout), toasts (the small pop-up notifications), and slash commands (short commands that start with a slash). And the one that acts: the hook on tool calls.

## The smallest boundary

The first rule goes in every style guide and gets broken anyway: use uv, not pip. People forget it by the time they need a dependency. As a hook it is a few lines of matching.

![nb02_deny_flow.png](outputs/figures/nb02_deny_flow.png)

The hook reads the command before it runs. On a match it returns a denial with the uv correction attached, and the command never executes. On anything clean it passes the action through. The agent gets the correction back and can retry the right way.

The match has to be exact about what counts. The rule is a text-matching pattern, a regular expression. Read it as: match pip followed by install, unless uv comes right before it.

```
(?<!uv )(?<![\w.])pip[\d]*\s+install\b
```

That "unless uv comes right before" clause does the work. It blocks pip install, pip3 install, and python -m pip install, while letting uv pip install through, because the recommended command contains the letters pip install, and a blunter rule would block the very fix it suggests.

## The variants it has to catch

A rule is only a boundary if it holds against the messy variants people actually type, beyond the one tidy example in the docs.

![nb02_pip_variants.png](outputs/figures/nb02_pip_variants.png)

Four spellings of the mistake get blocked: bare pip install, pip3, python -m pip, and sudo pip. Three correct commands pass: uv pip install, uv add, and npm install. The one that separates a working rule from an annoying one is uv pip install. Block that by accident and you've trained everyone to turn the mod off.

## Three rules, and when to hold back

Three rules ship in the mod. Two are mechanical and certain, so they block: use uv not pip, and no em dashes (the long dash). The third is a judgement call. A real test compares the code's answer to a known-correct answer worked out separately. One that just pins the result to a literal 0.91, a number copied from whatever the code already produced, can never fail, so it proves nothing. That might be a weak test, but "might be" is not "certainly," so it warns; it doesn't block.

![nb03_per_rule_catch.png](outputs/figures/nb03_per_rule_catch.png)

Each rule catches every case meant for it: four of four for the pip rule, two of two for em dashes, two of two for the weak-test rule. The colors mark which ones block and which only warn. **A hook blocks only when it is certain, and warns when it is not, so a false block never stops real work.** I count two things as failures, a false block and a silent miss, and I track both.

![nb03_rates.png](outputs/figures/nb03_rates.png)

These rates cover the full set of 18 cases, the pool the 9-step run above was drawn from. Over the 8 violations the hook caught every one, a catch-rate of 100 percent. Over the 10 clean cases it blocked none, a false-block-rate of zero. I wrote and labelled these cases myself, so treat the 100 percent as a best case; on inputs I did not write, the catch-rate can only be the same or lower, and in practice lower. It does show the rule-checkers behave exactly as written, and that uv pip install, the clean case that is actually hard, is never blocked by mistake.

## The pane beside the chat

The hook acts on its own, but a person still wants to see the state of the repository right now, and that is what the pane shows.

![nb04_pane_mock.png](outputs/figures/nb04_pane_mock.png)

It shows lint (style and formatting checks), type checking (does the code use each value as the right kind of data), dead code (code nothing uses), conventions (the house rules), and tests, plus the open issues and the last change. Here a pip install has just been blocked: the checks are green, a toast reports the block, and the status line shows one finding, the logged record of the blocked attempt, on the branch. Before, I ran the checks by hand to see if the repo was clean. Now I glance at the pane.

## Which rule goes where

A hook is not the answer to everything. Some checks are too expensive, and some are pure judgement.

![nb06_placement_quadrant.png](outputs/figures/nb06_placement_quadrant.png)

The split follows two questions: is the check mechanical, and does it need the whole repo. The cheap, mechanical checks a single tool call can settle live in the hook: pip, em dashes, the weak-test warning. Anything that needs the whole project is too slow to run on every action, so it goes to CI, like dead-code analysis, the full test suite, and the convention sweep. The judgement calls stay as advice, because no pattern gets them right: naming, architecture, whether a benchmark (a scored test of performance) measures what it claims. **The mod adds a checkpoint at the moment of action. CI and the written advice still do everything they did before.**

## What I would take away

- The tool call is the last place to stop a mistake before it lands on disk. Nothing in a document is awake at that point.
- Block only what is certain. Mechanical rules like pip and em dashes block; judgement calls like a weak test warn. On my labelled cases, the certain rules never missed and the warnings never stopped real work.
- Place each check by its nature: cheap and certain in the hook, slow and whole-repo in CI, judgement in prose. The hook's rules are generated from the same file the tests read, and a build check fails if they drift.
- These numbers come from cases I wrote and labelled myself, so the honest next step is to run the same split on your own rules.

Code, notebooks, and the mod:

https://github.com/Dima806/mods_101

The agent loop these hooks wrap around:

https://github.com/Dima806/harness_101

Another layer of the same quality stack, the clones a linter misses:

https://github.com/Dima806/semantic_duplication_101

Where the weak-test rule comes from, planted truth against a flattering number:

https://github.com/Dima806/data_leakage_101

Tags: AI Agents, Claude, Developer Tools, Software Engineering, Python

## Further reading

The Claude Code documentation on hooks and plugins:

https://docs.claude.com/en/docs/claude-code/hooks

Software Engineering at Google (Winters, Manshreck and Wright, 2020), on why enforcement belongs in tooling
