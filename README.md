# PromptScope

**What is your prompt worth?** A monitor for AI agent prompts. It measures tokens, complexity, context use and harness overhead, prices them across 11 models from Anthropic, OpenAI and Google, and tracks which prompt versions actually earn their accuracy.

**▶ Live demo: [kashup.github.io/Promptscope](https://kashup.github.io/Promptscope/)**

Built by **Suraj Suresh Kashyap** · [github.com/Kashup](https://github.com/Kashup) · kashupmay@gmail.com

![PromptScope demo: editing an agent prompt and taking the guided tour](docs/demo.gif)

---

## The problem

Teams building AI agents pay per token, and agents resend their whole context every turn. A system prompt, a set of tool schemas and a growing history can cost far more than the user's actual task. Meanwhile the question that matters, *did the longer prompt actually make the agent more accurate?*, usually lives in a spreadsheet, if anywhere.

PromptScope puts the cost and the accuracy of a prompt side by side, so you can see what each version is worth.

## Features

| | |
|---|---|
| ![Analyzer](docs/analyze.png) | **Analyze.** Paste an agent's system prompt, tool definitions, history and task. You get live token counts, a 0–100 complexity score built from seven signals, the share of the input that is harness rather than task, a multi-turn agent-run estimate, and concrete tips such as "vague wording" or "large toolset". |
| ![Model fit](docs/model-fit.png) | **Model fit and cost.** For every model: how much of the context window the prompt fills, the cost per call, per agent run and per 1,000 runs, and the turn where the context would overflow. Handles tiered pricing and tokenizer differences. |
| ![Experiments](docs/experiments.png) | **Prompt vs accuracy.** Log each prompt version's accuracy, or score it from expected vs actual outputs (exact, contains or token F1). A chart and a verdict show which version and model buy the most accuracy per cent. |
| ![Privacy proof](docs/privacy-proof.png) | **Privacy you can verify.** No backend. A browser-enforced policy blocks the page from sending data, a live counter shows requests sent, and backups can be AES-256 encrypted. |

It also supports several saved agents, your own models (including self-hosted ones at $0), backup and restore, installation as an offline app, and phone screens.

<p align="center"><img src="docs/mobile.png" width="280" alt="PromptScope on a phone"></p>

## Tested

The tool was tested on 3,567 texts (3,259 real prompts from a public dataset, 300 generated tool-schema sets, 8 languages and edge cases) and 300 random agent setups in a real browser. Results: token estimates have 3.7% median error on held-out texts; **6,600 / 6,600** cost figures match an independent calculation; 215 random and malformed inputs ran with no errors; 7 injection attacks were blocked; backups restored 100% (plain and encrypted). Two bugs were found and fixed. See **[TEST_REPORT.md](TEST_REPORT.md)**.

## Design decisions

- **No server at all.** Prompts are often confidential, so the safest place for them is the user's own browser. Everything is computed client-side and stored in `localStorage`. This also means zero hosting cost and nothing to breach.
- **Enforced, not promised.** A Content Security Policy with `connect-src 'none'` blocks the page from sending data with fetch, XHR or WebSocket. Scripts, fonts and images may load only from the site itself, except one image request to the visit counter. The browser enforces this, and anyone can check it in the source.
- **Encrypted backups with the Web Crypto API.** PBKDF2-SHA256 (310,000 iterations) derives an AES-256-GCM key from the user's password. The password never leaves the device.
- **Multi-turn cost model.** An agent's cost isn't one call: each turn resends the base context plus every earlier output and tool result. PromptScope sums that growth turn by turn and applies the right price tier per turn.
- **Explainable complexity score.** Seven weighted signals, each shown on its own bar: length, instruction density, branching, structure, output-format demands, number of tools and vagueness. That's more useful than a single opaque number.
- **"Worth" = accuracy per cent.** Among runs within 5 points of the best accuracy, the verdict picks the one with the most accuracy per cent spent, then states what the extra points of the most accurate run would cost.
- **No frameworks, no build step.** One HTML file of vanilla JavaScript, hand-drawn SVG charts and self-hosted fonts. It loads fast, works offline as a PWA, and is easy to audit.
- **Anonymous, cookieless analytics.** GoatCounter counts page views and downloads using an image request, which keeps the no-network-request rule intact. It sends nothing a user types and respects Do Not Track and Global Privacy Control.

## Limitations

- Token counts are estimates. Against OpenAI's o200k tokenizer the median error is 3.7%, with 96% of held-out texts within 15% (see [TEST_REPORT.md](TEST_REPORT.md)). Non-English text was validated on only 8 languages (about 10% median error). Claude and Gemini tokenizers could not be tested offline; their rows use an editable token factor.
- The complexity score is a heuristic for comparing prompt versions, not a measure of quality.
- PromptScope doesn't call models itself. Accuracy comes from your own evals or the built-in scorer.
- Prices were checked on 6 December 2026 and are editable in the app.

## Roadmap

- Optional bring-your-own-API-key mode, to run a prompt on several models and score accuracy automatically
- Exact tokenizers where they are available in the browser
- Shareable, encrypted experiment reports

## Run it locally

Download the repository (or the `.zip` from the live site) and open `index.html` in any modern browser. Nothing needs installing.

## How it was built

Designed and directed by Suraj Suresh Kashyap, and implemented with the help of an AI coding assistant (Claude by Anthropic).

## License

© 2026 Suraj Suresh Kashyap. **All rights reserved.** This repository is public so the work can be seen and reviewed; it is not open source. You may use the live site and run a personal, unmodified copy, but you may not copy, modify, re-host or redistribute it. See [LICENSE](LICENSE). Copies hosted anywhere other than the official address show an "unofficial copy" notice.

For permissions, feedback or opportunities: kashupmay@gmail.com
