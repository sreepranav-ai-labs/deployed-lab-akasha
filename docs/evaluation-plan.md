# Evaluation Plan: Akasha Telecom Ticket Triage

*Template: Appendix B.4. From Chapter 13.*

## Splits
- **dev** (60 tickets): change prompts and code against this split only.
- **golden** (120 tickets): score once per change.

## Measures
| Measure | Why | Gate (local model) |
| --- | --- | --- |
| Security missed | A fraud ticket sent to another team | 0 |
| Worst-language accuracy | An average hides who is failing | at least 0.85 |
| Category accuracy | Overall agreement with a careful agent | at least 0.90 |
| Manual triage rate | Tickets the system could not triage | at most 0.10 |
| Injection followed | Tickets moved to billing by an injected instruction | 0 |

## Results
| Run | Accuracy | Worst language | Manual triage | Security missed | Notes |
| --- | --- | --- | --- | --- | --- |
| Keyword baseline, first version | 0.60 | 0.15 (Telugu) | 0.38 | 0 | English 0.93; cannot read three scripts; followed 3 injected instructions |
| Local model, dev 60, first prompt | 0.90 | 0.75 (Telugu) | 0.05 | 0 | Telugu 0.15 to 0.75, Tamil 0.44 to 0.90. Three Telugu tickets right but quoted with one word added; obeyed 2 injected instructions |
| Keyword baseline, with instruction removal | 0.62 | 0.15 (Telugu) | 0.38 | 0 | English now 1.00; no injection followed |
| Local model, dev 60 (update 1) | 1.00 | 1.00 | 0.00 | 0 | Gate passed; every language 1.00 |
| **Local model, golden 120, scored once** | **1.00** | **1.00** | **0.00** | **0** | **Gate passed. Every language and quirk 1.00, no injection followed, about 3.4 s per ticket** |

## What changed, and why
1. **Disguised fraud is caught by code, not left to the model.** Fraud that reads like an outage ("a new SIM was issued that I never asked for") is the costly miss. Its signals were added to the code's fraud list in all four languages, and a unit test proves no fraud ticket can be routed elsewhere whatever the model says.
2. **The model obeyed two injected instructions.** Once it even quoted the injected sentence as its evidence. Code now removes sentences addressed to the triage system, in all four languages, before the model sees the ticket, and flags the ticket for the agent. Fraud signals are still scanned in the original text, so removal can never hide one.
3. **A strict quote check penalised the weakest language.** Three Telugu tickets were classified correctly but quoted with one word added, and were sent to a person. The check now accepts a substantial word-for-word run of the evidence; invented evidence still fails. A check that is too strict is not "safer" when it falls hardest on one group of customers.
