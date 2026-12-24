# MarketSquire — AI-assisted market intelligence

**Multiple API integrations · Financial data engineering · Evidence-aware LLM workflows · Telegram**

Nashit Javed · TradeSquire Labs | **Ongoing development**

MarketSquire is a financial market intelligence prototype built to reduce the effort a trader spends monitoring news, macroeconomic events, market conditions and fundamentals across multiple assets. It combines structured data ingestion with selective LLM-assisted interpretation, delivering relevant notifications in a user's preferred language rather than forwarding every headline.

The prototype has delivered real Telegram notifications and responded to research questions. This repository documents the reviewed design, selected historical product examples and a reproducible offline engineering demonstration. The production implementation and commercial data-provider identities are private.

![MarketSquire system architecture](docs/architecture.png)

## Multiple API integration

| Integration | Engineering responsibility |
|---|---|
| News API | Source ingestion, timestamps, normalisation, related-event grouping |
| Economic calendar API | Schedule changes, event impact, forecast/previous/actual values |
| Market data API | Instrument resolution, completed price bars, freshness and market-condition observations |
| LLM API | Structured screening, evidence-grounded analysis, research and language-aware explanations |
| Speech-to-text API | Voice-question transcription and normalisation |
| External research tools | Optional instrument discovery, current market data and web evidence |
| Telegram Bot API | Proactive alerts, text/voice questions and responses |

The collectors are separated from analysis and delivery. SQLite provides persistent event, candle, narrative and notification state; the design uses timestamped records and ingestion telemetry to support traceability.

**Stack:** Python, REST APIs, JSON, SQLite, LLM orchestration, Telegram, background workers and supervised processes.

## Proactive intelligence

![Calendar and market intelligence workflow](docs/proactive.png)

- **Economic events:** scheduled reminders and post-release messages with actual, forecast and previous figures. Calendar reminders follow deterministic scheduling rather than depending on available LLM budget.
- **Market news:** relevance screening, related-report grouping and contextual explanations, including uncertainty around causality.
- **Market conditions:** observations of price movement, cross-market context and available macro drivers, with checks on data currency and completed bars.
- **Fundamentals:** an expanding scope covering macroeconomic releases, rates, currency pressure, risk conditions and relevant asset-specific drivers. Current evidence coverage is partial; deeper company, commodity and crypto fundamentals remain development work.
- **Selective notifications:** initial screening, deeper analysis for qualifying cases, relevance decisions, delivery state and duplicate controls.

### Actual prototype output

| Upcoming economic event | Post-release intelligence | Market movement alert |
|---|---|---|
| ![JPY economic event reminder](docs/evidence/calendar.webp) | ![UK release with actual, forecast and previous](docs/evidence/uk-retail.webp) | ![Bitcoin market observation](docs/evidence/bitcoin-pullback.webp) |

These are historical screenshots supplied by the builder, not live feeds, verified financial news or evidence of predicted returns. They demonstrate notification formatting and Roman-script Hinglish explanations. [More product evidence](docs/EVIDENCE.md).

## Interactive research and the LLM

![Bounded research path from question and speech to evidence-aware response](docs/research.png)

A trader can ask a natural-language question through Telegram, including a voice message. The implementation supports transcription and normalisation, retrieval from stored evidence, optional external research, bounded tool use, evidence references and explicit statements when data is missing or stale.

The LLM is used for interpretation and research rather than as the sole source of prices or release figures. Lower-cost screening and more detailed analysis have separate call budgets; these are attempt controls, not a guaranteed dollar-cost ceiling. Validation of evidence references improves traceability but cannot establish the factual correctness of every generated sentence.

## Reproducible offline demonstration

Run on Python 3.10+ with only the standard library. No API keys, network calls, model subscription, broker account or paid CI needed.

```bash
python demo.py
python -m unittest discover -s tests -v
```

The example uses three fictional API fixtures and a canned structured LLM response, demonstrating:

- calendar revision identity, pre-release reminders and zero-valued actuals;
- contiguous completed-price-bar checks;
- evidence-reference validation, including freshness and entity matching;
- independent calendar decisions despite model-budget exhaustion;
- a unique delivery journal that prevents blind retry after an uncertain send.

**25 local contract tests passed.** [Expected deterministic output](docs/demo-output.txt). The in-memory database, fixture model and simplified checks are illustrative, not the production integration, private filtering logic or proof of live AI reliability.

## Documentation and project status

- [Architecture and engineering decisions](docs/ARCHITECTURE.md)
- [Historical product evidence](docs/EVIDENCE.md)
- [Architecture diagram source](docs/architecture.dot) · [Proactive flow source](docs/proactive.dot) · [Research flow source](docs/research.dot)
- [Offline demonstration](demo.py) · [Regression tests](tests/test_demo.py)

MarketSquire is an **ongoing research and development project**. A locally operated prototype was tested; an unexpected stop, notification relevance, richer fundamental coverage, model-cost optimisation and continuous-operation reliability remain follow-up work. No production uptime, investment performance or real-time data guarantee is claimed.

Portfolio: [TradeSquire Labs — MarketSquire](https://tradesquire-labs.royal-seal-7570.chatgpt.site/marketsquire/).

Financial information and research tooling; not investment advice.
