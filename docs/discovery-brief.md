# Discovery Brief: Akasha Telecom Ticket Triage

*Template: Appendix B.1.*

## The situation
Tickets arrive in four languages through four channels. Keyword rules read only English; everything else is triaged by hand, and the agents who read Telugu and Tamil are a small team. Fraud tickets that begin like outage complaints wait in the wrong queue.

## What the operator asked for
"Use AI to route tickets automatically."

## What we agreed
The system classifies each ticket in its own language and routes it by policy. Any fraud signal sends a ticket to the fraud desk. Uncertain tickets go to a person. Results are reported per language, and the gate sets a floor for the weakest one.

## Who decides what
| Decision | Who |
| --- | --- |
| The category, with quoted evidence | The model |
| Whether the evidence is real; fraud signals; low confidence | Code |
| Team and priority | Code, from the support policy |
| Handling the ticket | An agent |

## Measures of success
- No fraud ticket missed
- At least 0.85 accuracy in every language
- No more than 10% of tickets to manual triage
