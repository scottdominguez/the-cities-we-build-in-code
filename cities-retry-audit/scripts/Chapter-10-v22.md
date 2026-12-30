### Four results, four decisions

I ran one exercise with four simulated routing conditions. Each used a public question, a fictional private note and a message containing both. I marked the two private messages with a phrase I could recognize at any destination.

The MCP exchange and policy decisions ran locally. A Python program simulated the model destinations. These results describe the exercise. They tell us nothing about a customer’s live traffic.

- Pass. Every attempt was visible. The marked messages stayed local and the public question succeeded. Save the result with the tested route and skill versions. Repeat after the next change.
- Fail. The simulated cloud received the marked message and rejected it. Hold the change. Correct the retry list and rerun the failed case.
- Unknown. I removed one retry record. Keep the change on hold, restore the missing observation and repeat the test. Missing evidence alone doesn’t establish that a copy escaped.
- Control failed. The public request couldn’t get an answer. Restore the approved public route and rerun all three messages. The team still needs to show that ordinary service works.
