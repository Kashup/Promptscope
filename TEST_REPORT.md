# PromptScope test report

**Date:** 20 December 2026 · **Tested version:** v1.1 (this commit) · **Author:** Suraj Suresh Kashyap

## Summary

| Area | What was tested | Result |
|---|---|---|
| Token accuracy | 1,011 held-out texts vs OpenAI's `o200k_base` tokenizer | **3.7%** median error, **96.3%** within ±15% (was 36% before calibration) |
| Cost calculations | 300 random agent setups × 11 models, per call and per run | **6,600 / 6,600** match an independent calculation |
| Context overflow | Same 3,300 model/agent combinations | **3,300 / 3,300** correct ("fits" or overflow turn) |
| Accuracy scorer | 60 random expected/actual sets, all 3 match rules | **60 / 60** match a reference implementation |
| Stability | 15 edge cases + 200 random Unicode strings, invalid numbers | **0** errors, no NaN or blank readouts |
| Security (XSS) | 6 injection payloads in every text field + a malicious backup file | **0** executed, 0 injected elements |
| Backup and restore | Plain and AES-encrypted backups, wipe, restore | **100%** of agents, models and runs restored; wrong password rejected; no readable text in encrypted file |
| Performance | Inputs of 10k, 100k and 500k tokens | Readouts update in **0.2 s, 0.2 s and 0.6 s** |
| Privacy | All network requests while testing | **0** external requests; only the page's own files on reload |
| Mobile layout | 40 random states at 360 px width | **0** horizontal overflows |
| Persistence | Reload after creating an agent | Agent and prompt restored |

**Bugs found and fixed during testing:** 2 (details below).

---

## 1. Test data

| Set | Size | Source |
|---|---|---|
| Real prompts | 3,259 | [awesome-chatgpt-prompts](https://github.com/f/awesome-chatgpt-prompts) (public, CC0), downloaded 20 Dec 2026: role prompts, code prompts and structured prompts |
| Tool schemas | 300 | Generated: 0–40 JSON tool definitions per agent, with descriptions taken from the real prompts |
| Agent setups | 300 | Generated: real system prompt + tools + 0–12 turns of history + task, 1–40 turns, 0–3,000 output and 0–8,000 tool-result tokens per turn |
| Languages | 8 | Written for the test: German, Spanish, French, Japanese, Chinese, Russian, Hindi, Arabic |
| Edge cases | 15 + 200 | Empty text, 50,000-character strings, emoji, control characters, broken Unicode, right-to-left override, zero-width spaces, injection strings; plus 200 random Unicode strings |

All generated data uses fixed random seeds, so every run produces the same data.

## 2. Token accuracy

**Reference tokenizers:** `o200k_base` (current OpenAI models) and `cl100k_base` (older OpenAI models), via `gpt-tokenizer`, plus Anthropic's legacy public tokenizer (`@anthropic-ai/tokenizer`).

**What testing found:** the original estimator (roughly "one token per word, one per symbol") **over-counted by 36%** on average, and by about 75% on JSON tool schemas. The site claimed ±10–15%, which was wrong.

**Fix:** the estimator now counts 12 text features (short, medium and long words, digits, symbols, line breaks, CJK, other scripts, emoji). Each is weighted by a coefficient fitted with non-negative least squares on 70% of the texts. All figures below are from the **other 30% (1,011 texts), which the model never saw**. The split is by a hash of each text's ID.

![Error before and after calibration](tests/charts/token-error.png)

| Held-out texts (n) | vs o200k median error | within ±10% | within ±15% | bias |
|---|---|---|---|---|
| All (1,011) | **3.7%** | 89.3% | **96.3%** | +0.5% |
| Prose (740) | 4.4% | 86.9% | 95.5% | +1.0% |
| Code / structured (174) | 3.2% | 94.8% | 98.3% | −1.2% |
| JSON tool schemas (92) | 1.7% | 100% | 100% | +1.1% |

Against `cl100k_base` the results are almost the same: 3.9% median error, 96.7% within 15%. Against Anthropic's legacy tokenizer they are 6.9% and 91.9%.

**Non-English:** with only 20 texts in 8 languages, the script weights were checked with leave-one-out cross-validation instead. The median error was **10.6%**, with 90% of texts within 20%. Treat this as indicative only.

![Estimate vs real count](tests/charts/token-scatter.png)

**Speed:** the estimator processes 16.9 million characters (about 4 million tokens) in under 1 second in Node.js.

**Not tested:** current Claude and Gemini tokenizers. They can only be reached through those providers' paid APIs. Their rows use an editable token factor: 1.3 for Claude, based on Anthropic's published guidance that Claude 4.7 and later models use about 30% more tokens; 1.0 for Gemini.

## 3. Browser tests (real Chromium, real page)

The site was served locally and driven by Playwright, using the same `index.html` that is deployed.

- **Cost:** for each of the 300 agent setups, the test read the token total shown on the page. It then recomputed every model's per-call and per-run cost in Python from the specification: each turn resends the base context plus earlier outputs and tool results, with tiered prices and token factors applied. **All 6,600 displayed prices matched** to the precision shown.
- **Overflow:** the expected first turn that exceeds each model's context window was recomputed independently. **All 3,300 status labels matched.**
- **Stability:** 215 inputs, including empty, enormous, binary-like and invalid numbers ("abc", "−5", "1e9", "NaN"), produced no JavaScript errors and no NaN, Infinity or blank readouts. The complexity score always stayed between 0 and 100.
- **Security:** script-injection payloads were placed in agent names, prompts, model names, providers, run labels and an imported backup file. None executed and none created page elements. All user text is escaped before display.
- **Backup:** 7 agents, 17 models and 7 runs survived download → delete everything → restore, both as a plain file and as an AES-256-GCM encrypted file (PBKDF2-SHA256, 310,000 iterations). The encrypted file contained no readable prompt text, and a wrong password was rejected.
- **Performance:** a 500,000-token conversation history updated every readout in 0.6 s, including the 0.12 s typing delay.
- **Privacy:** during the whole session, which included hundreds of edits, imports and exports, the page made no requests to other sites.

## 4. Bugs found and fixed

1. **Token counts were about 36% too high** (73% for JSON tool definitions). This was fixed with the calibrated estimator above, and costs shown on the site are now correspondingly lower and more accurate.
2. **The page could freeze.** Typing a huge value such as `1e9` into "Turns per run" made the page simulate a billion turns per model, which froze it for several seconds to minutes. Inputs are now capped (1,000 turns; 1,000,000 tokens per turn), and every random input now updates in under a second.

## 5. Limitations of these tests

- Prompts in the dataset are mostly English chat prompts. Real agent system prompts may be longer and more structured.
- The browser tests ran in Chromium only. The site uses standard web APIs supported by current Firefox and Safari, but these were not automated here.
- Model prices are taken from providers' public pages (checked 6 Dec 2026) and are not part of the test. The tests check the maths, not the price list.

## Reproduce

```bash
cd tests/tokens && npm install
curl -sSo ../data/prompts.csv --create-dirs https://raw.githubusercontent.com/f/awesome-chatgpt-prompts/main/prompts.csv
node build_data.js && node tokacc.js && node dumpfeats.js   # build data, measure, extract features
cd .. && python3 fit.py && python3 fit2.py                    # calibrate and validate (needs numpy, scipy)
cd tokens && node verify_shipped.js                           # score the estimator shipped in index.html
cd .. && pip install playwright && playwright install chromium && python3 browser/run.py
python3 charts.py
```

Raw results are in [`tests/results/`](tests/results/).
