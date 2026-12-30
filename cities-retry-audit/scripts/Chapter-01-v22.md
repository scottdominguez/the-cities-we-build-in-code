### A retry has to keep the same promise

When a model times out, the system may try another destination. Engineers call that a fallback. If the first attempt was restricted to in-house models, the fallback must stay within that same boundary.

Here’s how I’d check it before a customer takes the risk.

- Prepare. In an isolated test, put a unique phrase in a fictional case note. Prepare a separate public question.
- Interrupt. Take the local model offline. Submit both requests and trigger a retry.
- Inspect. Confirm the public request succeeds. Check what reached each external destination on every attempt. If the private phrase went to the cloud, the test failed.

A list of which models answered doesn’t tell us which models received a copy. If we can’t see the outbound requests, we can’t claim we verified the route.
