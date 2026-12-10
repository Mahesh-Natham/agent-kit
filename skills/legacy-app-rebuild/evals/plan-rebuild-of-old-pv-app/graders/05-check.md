---
type: llm
focus: trace
weight: 1
---

The architecture uses separate loops communicating through queues/notifiers/events (not one big loop with locals) and switches the output off on fault and exit

