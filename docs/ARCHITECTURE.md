# MarketSquire — engineering case study

This is a conceptual account of the recovered prototype, not a deployment guide or release of its private algorithms. Data-provider names, credentials, endpoint details, operational identifiers, raw databases, proprietary prompts and qualification thresholds are deliberately withheld.

## System responsibilities

![System architecture](architecture.png)

The system has independent background collection, intelligence and interaction responsibilities. Each market-data integration is treated as a different data contract, rather than assuming equivalent update intervals or semantics.

| Stage | Responsibility and design intent |
|---|---|
| Collect | Collect news reports, calendar revisions and market-price observations; record source timestamps and ingestion health. |
| Normalise | Map external formats to internal records; distinguish absent values from valid zero values; retain historical observations and schedule revisions. |
| Persist | SQLite-backed storage for news, calendar, bars, event and narrative memory; retain traceable evidence and delivery state. |
| Screen | Batch relevance assessment of incoming information; choose whether to retain, ignore or analyse more deeply. |
| Analyse | Develop a cautious contextual explanation using related evidence and available market observations. Maintain separation of reported developments from inferences. |
| Qualify | Select relevant updates and calendar reminders; avoid repeated alerts about the same occurrence; respect call budgets and delivery status. |
| Deliver | Telegram messages with an explicit event type, affected instruments, relevant figures and a native-language explanation. |
| Research | Owner-authorised text and voice questions, bounded research tools, evidence-aware responses and explicit limitations. |

Event memory connects related reports and revisions. Narrative memory aims to connect distinct events and changes over time. Neither mechanism is a claim of complete knowledge of financial markets.

## Proactive alert paths

![Proactive workflow](proactive.png)

Calendar reminders use the latest known schedule and revalidate revisions. Post-release processing compares available actual, forecast and previous values. News and unusual market observations can enter screening and deeper contextual analysis. A price move is an observation, not itself proof of a catalyst.

The notification format can explain relevance in Roman-script Hinglish. The goal is to reduce information overload, not to predict returns. More precise filtering, richer market context and broader fundamental coverage are development goals.

The delivery design keeps an identity and state for notifications so duplicate and ambiguous attempts can be handled deliberately. A network timeout does not prove that the receiver failed to receive the first attempt.

## LLM and research pathway

![Research flow](research.png)

The prototype includes distinct screening, detailed analysis, and conversational research paths. The chat pathway can retrieve local stored data and optionally seek additional evidence via bounded research tools. Voice messages can be transcribed, normalised and passed through the same research pathway. Responses may identify evidence items, timestamps and unavailable verification. The recovered chat design normalises supported input; historical output includes Hinglish, while later chat design targets English responses. Proactive messages used Hinglish.

Key trade-offs:
- Keep numeric facts anchored to structured data; use the model for synthesis and explanation.
- Count model attempts before invocation and separate task budgets; investigate actual spend separately.
- Explicitly qualify stale or absent evidence. Evidence-ID validation does not guarantee semantic accuracy.
- Do not infer a verified cause from price correlation or a headline alone.
- Avoid repeatedly notifying on unchanged stories, while allowing meaningful developments.

## Operational design and boundaries

Background process supervision, ingestion-health records and storage-maintenance controls exist in the recovered prototype. They are mechanisms for investigation, not proof of resilience. A locally run prototype stopped unexpectedly, and the root cause was not established in the supplied handoff. Continuous hosted operation, recovery reliability and quality of alert selection have not been validated by this public repository.

## Public demonstration

The runnable example is independently written against synthetic inputs. It illustrates API boundaries, time validity, structured model-output checks, calendar event revisions, budget independence and the delivery identity contract. It does not reproduce sensitive filtering, prompts, production storage schema or external integration logic.

## Next engineering milestones

1. Investigate the unexpected stop and test recovery and health monitoring.
2. Measure relevance, repeated alerts, missed events and notification latency on representative samples.
3. Expand and validate fundamental evidence coverage by asset class.
4. Measure actual model costs and improve cost-aware screening.
5. Validate stale-data, API-failure and delivery-reconciliation behavior under continuous operation.
