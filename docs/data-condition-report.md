# Data Condition Report: Akasha Telecom

*Template: Appendix B.3.*

| Source | Condition | Consequence |
| --- | --- | --- |
| App and web tickets | Short, mostly English or Hinglish | Keywords work for English; Hinglish spelling varies |
| WhatsApp tickets | Native scripts (Devanagari, Telugu, Tamil), mixed with English words such as OTP, 5G, router | The model must read the script; code detects the script to check the model's language |
| Email tickets | Longer, sometimes two issues | The first issue raised decides the category |
| All channels | Customer-written text, may contain instructions | Never instructions to the system; fraud signals always override |
