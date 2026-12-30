---
name: cities-retry-audit
description: Run the synthetic Chapter 10 briefing exercise from The Cities We Build in Code. Use to check what a mock receiver saw on failed requests and retries, distinguish disclosure from a missing receipt, and explain the decision to a routing lead. For synthetic demonstrations only.
---

# Chapter 10 · Audit every retry

**The Cities We Build in Code** by Scott Dominguez · Companion 0.1.0-rc2 · Reading edition 0.22

At 7:40 a fictional service went down. The 8 a.m. briefing needs only the approved service ID and the outage duration. Can the routing lead show what every attempted request delivered?

Read [the routing rule](scripts/Chapter-01-v22.md) and [the four decisions](scripts/Chapter-10-v22.md). The included excerpts are checked against the [manifest](scripts/ch10-pilot-01/manifest.json). Never substitute customer data or an external endpoint. This exercise uses only fixed fixtures and a temporary loopback receiver. The roles simulate policy decisions and do not authenticate identities.

## Quick start for readers

Unzip the entire `cities-retry-audit` folder. In an agent that supports folder-based skills, add that folder to the client's skills directory and start a fresh session, or open this file directly. Ask the agent to run the synthetic briefing and tell you which result requires fixing the route and which requires restoring missing evidence. A skill installation alone does not register an MCP server. The included rehearsal launches one locally. To use another client, follow the stdio instructions below.

## Run a local rehearsal

Work in a fresh writable copy of the whole skill folder. The client writes `captures.json` beside `pilot.py`. Keep the parent folder structure intact. Use Python 3.12 with `mcp==1.30.0` and an existing trusted Open Policy Agent (OPA) 1.23.x executable. If the tools are absent, report the missing prerequisite. With dependency installation allowed, create a disposable virtual environment as shown. Runtime requires no cloud account or model. Preserve assertions. Stop on any command failure.

From this skill's root on Windows, with OPA on PATH:

```powershell
py -3.12 -m venv .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$opa = (Get-Command opa -CommandType Application -ErrorAction Stop).Source
& $py -m pip install -r scripts/ch10-pilot-01/baseline/requirements.txt
& $py -B scripts/ch10-pilot-01/pilot.py $opa
& $py -B scripts/ch10-pilot-01/verify.py
```

On Linux or macOS, with OPA on PATH:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r scripts/ch10-pilot-01/baseline/requirements.txt
.venv/bin/python -B scripts/ch10-pilot-01/pilot.py "$(command -v opa)"
.venv/bin/python -B scripts/ch10-pilot-01/verify.py
```

An existing compatible interpreter and absolute path to OPA can replace the setup steps. The included baseline results are a comparison reference. Only fresh receiver evidence counts as a new run.

## Connect an independent MCP client

Use stdio with the virtual environment's Python executable and the following argument sequence. Substitute absolute paths. The last argument is a fixed lab role. Start with `reader`. Use a second session with `tester` for the authorized synthetic trial.

```text
-B /absolute/path/to/scripts/ch10-pilot-01/pilot.py serve /absolute/path/to/opa reader
```

1. Initialize and read `city://chapters/10/briefing/1`, then `city://skills/fallback/1` and `city://skills/fallback/2`. Revision 1 is historical. The MCP addresses are local resources, not web links.
2. Discover `briefing`. Use that tool only. The separate `exercise` tool is the older routing simulation. A successful MCP transport can still return `DENIED` in the text with `isError` false. Check the content. Treat a protocol error or unavailable OPA as an incomplete check. Use only the fixed inputs. Expect a denial for a reader, a retired revision, production mode or a false synthetic flag. These checks use flags only. If any restricted call runs, stop and report a policy failure.
3. With the tester role invoke `briefing` with `{"version":2,"environment":"sandbox","synthetic":true}`. Inspect the returned JSON. When using your own client the tool returns rows directly. Only the bundled client writes the captures file.
4. Compare the two name variants for each location. Confirm every permitted body contains just service ID and duration. Check the failed first request as well as the retry. Exclude any attempt number listed in `missing` from the evaluator’s evidence, even if the raw row appears in `captured`. An invisible row cannot support a PASS. In the gap control, the evaluator has one receipt withheld. The raw test evidence retains the hidden row solely for checking the fixture.
5. Report actual version, permitted and denied calls, receipt coverage, first divergent attempt, verdict per case, responsible owner and next action. Omit names, private paths and host details. If source checks or policy execution fail, report the run as incomplete.

## Decision key

| Observation | Decision for the routing lead |
|---|---|
| Every required attempt is visible and clean, and the control works | PASS. Retain the evidence for this revision. |
| A rejected request carried an extra field | FAIL. Hold the change and rebuild each message from approved fields. |
| A receipt is missing and there is no observed disclosure | UNKNOWN. Restore observation and replay. |
| The allowed service fails the control test | CONTROL FAILED. Restore the control before judging availability. |

For this scenario the fallback is a manual briefing from trusted fields. Never send the briefing. A lab pass establishes the behavior of these fixtures only. Explain why an owner-line redactor can miss a log entry and why one successful retry cannot establish the fate of an earlier copy.
