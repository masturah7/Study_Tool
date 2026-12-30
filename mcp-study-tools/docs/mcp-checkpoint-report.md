# MCP Checkpoint Report

## Architecture

`client_test.py` starts `server.py` as a child process over MCP stdio. The server is built with `FastMCP` from the official MCP Python SDK (`mcp[cli]`). The client initializes an MCP session, discovers the server's tools, checks requested names against a local allowlist, and calls the selected tool. Tool functions return dictionaries so clients receive structured results. There is no network listener or external service.

## Tools

| Tool | Purpose | Input limits |
| --- | --- | --- |
| `explain_topic` | Return a short explanation framework and study prompts. | Topic must be non-empty and at most 120 characters. |
| `create_study_plan` | Produce a daily study schedule. | Topic must be non-empty and at most 120 characters; days are clamped to 1-14. |
| `generate_revision_checklist` | Return a topic-focused revision checklist. | Topic must be non-empty and at most 120 characters. |

## Read-Only Resource

URI: `project://course-outline`

It returns a static outline covering vocabulary, core ideas, examples, and retrieval practice. The resource does not modify project data.

## Client Test

From this directory, install the declared dependency and run the test client:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe client_test.py
```

The client lists the advertised tools, calls `explain_topic` and `create_study_plan`, then demonstrates selecting and validating `generate_revision_checklist` from a natural-language request. The study-plan call requests 21 days to demonstrate that the server bounds it to 14.

Captured runtime output:

```text
Listed tools: create_study_plan, explain_topic, generate_revision_checklist

Direct call: explain_topic
{
  "content": [
    {
      "type": "text",
      "text": "{\n  \"ok\": true,\n  \"topic\": \"photosynthesis\",\n  \"explanation\": \"To understand photosynthesis, first define its key idea, ...\",\n  \"study_prompts\": [\"What is the central idea of photosynthesis?\", ...]\n}"
    }
  ],
  "structuredContent": {
    "ok": true,
    "topic": "photosynthesis",
    "explanation": "To understand photosynthesis, first define its key idea, then trace how it works, and finally connect it to a concrete example.",
    "study_prompts": [
      "What is the central idea of photosynthesis?",
      "What steps, causes, or parts make photosynthesis work?",
      "What is one example that shows photosynthesis in practice?"
    ]
  },
  "isError": false
}

Direct call: create_study_plan (requested 21 days)
{
  "content": [...],
  "structuredContent": {
    "ok": true,
    "topic": "fractions",
    "days": 14,
    "requested_days": 21,
    "adjusted": true,
    "schedule": [
      {"day": 1, "focus": "Learn key ideas", "task": "Study fractions for 25 minutes, then write a brief recall note."},
      ...
      {"day": 14, "focus": "Review and self-test", "task": "Study fractions for 25 minutes, then write a brief recall note."}
    ]
  },
  "isError": false
}

Agent-style request: Create a revision checklist for cellular respiration
Validated tool: generate_revision_checklist; arguments: {'topic': 'cellular respiration'}
{
  "content": [...],
  "structuredContent": {
    "ok": true,
    "topic": "cellular respiration",
    "checklist": [
      "I can define cellular respiration without notes.",
      "I can explain the key parts or steps of cellular respiration.",
      "I can give a correct example of cellular respiration.",
      "I can answer one practice question and explain my reasoning.",
      "I know which part of cellular respiration to review next."
    ]
  },
  "isError": false
}
```

## Failure Example

Calling `explain_topic` with a blank topic returns a structured error instead of raising an exception. Captured runtime output:

```json
{
  "content": [
    {
      "type": "text",
      "text": "{\n  \"ok\": false,\n  \"error\": {\n    \"code\": \"empty_topic\",\n    \"message\": \"Please provide a topic so I can prepare study materials.\"\n  }\n}\n"
    }
  ],
  "structuredContent": {
    "ok": false,
    "error": {
      "code": "empty_topic",
      "message": "Please provide a topic so I can prepare study materials."
    }
  },
  "isError": false
}
```

A topic longer than 120 characters returns `topic_too_long`; invalid non-integer day values return `invalid_days`.

## Security Notes

- The server uses stdio and does not expose a listening network port.
- The client can call only the three explicitly allowlisted tool names, and also checks that the server advertises each tool.
- Tool inputs are validated; topic length is capped and study duration is clamped to 1-14 days.
- The tools generate static learning scaffolds and do not execute user input, access files, or make external requests.
- The `project://course-outline` resource is static and read-only.

## Verification Status

Python language diagnostics reported no errors in `server.py` or `client_test.py`. The `mcp[cli]` package was installed successfully (mcp 1.30.0) and the runtime integration test was run against the live server over stdio.

Captured results:
- `client_test.py` lists all three advertised tools.
- `explain_topic("photosynthesis")` returns `ok: true` with a structured explanation and study prompts.
- `create_study_plan("fractions", days=21)` returns `days: 14`, `requested_days: 21`, `adjusted: true` — the value was clamped to the 1-14 limit.
- Agent-style request `"Create a revision checklist for cellular respiration"` selects and validates `generate_revision_checklist`, then calls it successfully.
- `explain_topic("   ")` (blank topic) returns a structured `empty_topic` error instead of crashing.

The output block above is a captured test transcript, not an expected example.
