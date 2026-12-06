# PromptScope

**What is your prompt worth?** A prompt monitor for AI agents that measures tokens, complexity, context use and harness overhead, compares cost across models, and tracks which prompt versions earn their accuracy.

**Live:** https://kashup.github.io/Promptscope/
**Made by:** Suraj Suresh Kashyap · [github.com/Kashup](https://github.com/Kashup)
**License:** All rights reserved. See [LICENSE](LICENSE).

> © 2026 Suraj Suresh Kashyap. This repository is public so you can see and review the work. It is not open source: you may run a personal copy, but you may not copy, modify, re-host or redistribute it. Copies hosted anywhere other than the official address show an "unofficial copy" notice.

---

## Use it offline

1. Unzip the download.
2. Open `index.html` in Chrome, Edge, Firefox or Safari.

Nothing is installed and nothing is sent anywhere. Your agents, models and runs are saved in that browser. Use **Your data → Download backup** to keep a copy, and tick **Protect with a password** to encrypt it.

## What it does

- **Analyze:** paste an agent's system prompt, tool definitions, history and task. You get token counts, a 0–100 complexity score from seven signals, harness overhead, and the token cost of a full multi-turn agent run.
- **Model fit:** shows how much of each model's context window the prompt uses, the cost per call and per run, and the turn where the context overflows.
- **Experiments:** log the accuracy of each prompt version, or score it from expected vs actual outputs (exact, contains, token F1). A chart and a verdict name the version that buys the most accuracy per cent.
- **Your own agents and models:** keep several agents. Add any model, including self-hosted or local ones, with tiered pricing and tokenizer correction.
- **Privacy you can check:** there is no backend. A browser-enforced `connect-src 'none'` policy stops the page from sending data, a live counter shows requests sent, and backups can be AES-256-GCM encrypted.
- **Installable:** a PWA with an offline cache.

## Tech

One HTML file of vanilla JavaScript and CSS, with no frameworks, no build step and no dependencies. Charts are hand-drawn SVG. Encryption uses the Web Crypto API (PBKDF2-SHA256, 310k iterations, then AES-GCM). Data is stored in localStorage. A service worker caches the site for offline use.

## Contact

Questions, feedback, licensing or job opportunities: reach out via [github.com/Kashup](https://github.com/Kashup) or open an issue in this repository.
