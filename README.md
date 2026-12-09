# Zero Trust Security Broker

A Python-based **Zero Trust Security Broker** for AI agents and Model Context Protocol (MCP) tool execution. Every agent request is evaluated against identity, permission, prompt-injection, data-exfiltration, and risk-level policies before any action or MCP tool call is permitted, with tamper-evident audit logging.

## Features

- **Agent Identity & RBAC (`broker/security.py`)**: Enforces strict per-agent resource permissions (`Finance AI`, `HR AI`, `Cloud AI`, `Security AI`, `Customer Support AI`).
- **Prompt Injection Detection**: Blocks requests containing suspicious instruction-override phrases.
- **Data Exfiltration Prevention**: Detects sensitive data (emails, 10-digit phone numbers) in `send_email` actions and blocks external destinations outside `@acme.com`.
- **Risk-Based Decisions**:
  - `ALLOW` — Authorized low-risk requests.
  - `ALLOW WITH MONITORING` — Authorized email actions with monitoring enabled.
  - `STEP-UP VALIDATION` — High-risk actions (`delete_resource`, `delete_records`) requiring extra approval.
  - `BLOCK` — Unauthorized, unknown, or malicious requests.
- **MCP Server Integration (`mcp_server/server.py`, `mcp_client_demo.py`)**: Demonstrates gating MCP tool calls (`read_financial_records`, `read_salary_records`, `delete_cloud_resource`) through the security broker before forwarding to the MCP server.
- **Audit Logging (`audit/logger.py`)**: Records security decisions to `audit/audit_log.jsonl` and supports audit log verification.

## Project Structure

```text
ZERO-TRUST-BROKER/
├── main.py                 # Standalone security broker test runner
├── mcp_client_demo.py      # MCP client demo gated by the security broker
├── broker/
│   ├── __init__.py
│   └── security.py         # Core policy evaluation (evaluate_request)
├── mcp_server/
│   └── server.py           # Demo MCP server ("Acme Enterprise Server")
└── audit/
    ├── logger.py           # Audit log writer and verifier
    └── audit_log.jsonl     # Recorded security decisions
```

## Getting Started

### Prerequisites

- Python 3.10+
- `mcp` Python SDK (required for `mcp_client_demo.py` and `mcp_server/server.py`)

```bash
pip install mcp
```

### Running the Demos

1. **Standalone Security Broker Demo** (runs sample test cases and verifies the audit log):

   ```bash
   python main.py
   ```

2. **MCP Client + Security Broker Demo** (launches the MCP server over stdio and gates tool calls through the broker):

   ```bash
   python mcp_client_demo.py
   ```
