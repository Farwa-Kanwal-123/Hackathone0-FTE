# Personal AI Employee Hackathon 0 - Project Context

## Project Overview

This is a **hackathon project** for building a "Digital FTE" (Full-Time Equivalent) - an autonomous AI employee powered by **Qwen Code** and **Obsidian**. The system proactively manages personal and business affairs 24/7 using a local-first, agent-driven architecture.

### Core Concept

The AI Employee follows a **Perception → Reasoning → Action** architecture:

| Layer | Component | Purpose |
|-------|-----------|---------|
| **Perception** | Python Watcher Scripts | Monitor Gmail, WhatsApp, filesystems for triggers |
| **Reasoning** | Qwen Code | Brain/reasoning engine with persistence loop |
| **Memory/GUI** | Obsidian (Markdown) | Dashboard, knowledge base, long-term memory |
| **Action** | MCP Servers | Hands for external actions (email, browser, payments) |

### Key Features

- **Monday Morning CEO Briefing**: Autonomous business audit generating revenue/bottleneck reports
- **Human-in-the-Loop**: Approval workflow for sensitive actions (payments, posts)
- **Watcher Architecture**: Lightweight Python scripts monitor inputs and create actionable `.md` files
- **Persistence Loop**: Pattern keeping Qwen iterating until tasks complete

---

## Directory Structure

```
Hackathone0-FTE/
├── .qwen/skills/           # Qwen Code skills configuration
│   └── browsing-with-playwright/
│       ├── SKILL.md        # Browser automation skill documentation
│       ├── references/
│       │   └── playwright-tools.md  # MCP tool schemas
│       └── scripts/        # Playwright MCP server helpers
├── .gitattributes          # Git text normalization config
├── skills-lock.json        # Skills version lock file
├── QWEN.md                 # This file - project context
└── Personal AI Employee Hackathon 0_*.md  # Full hackathon blueprint
```

---

## Building & Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Qwen Code | Latest | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Watcher scripts & orchestration |
| Node.js | v24+ LTS | MCP servers & automation |

### Key Commands

#### Playwright MCP Server (Browser Automation)

```bash
# Start browser server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Stop browser server
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh

# Verify server is running
python3 .qwen/skills/browsing-with-playwright/scripts/verify.py
```

#### Browser Operations (via mcp-client.py)

```bash
# Navigate to URL
python3 scripts/mcp-client.py call -u http://localhost:8808 -t browser_navigate \
  -p '{"url": "https://example.com"}'

# Get page snapshot (accessibility tree)
python3 scripts/mcp-client.py call -u http://localhost:8808 -t browser_snapshot -p '{}'

# Click element
python3 scripts/mcp-client.py call -u http://localhost:8808 -t browser_click \
  -p '{"element": "Submit button", "ref": "e42"}'

# Type text
python3 scripts/mcp-client.py call -u http://localhost:8808 -t browser_type \
  -p '{"element": "Search input", "ref": "e15", "text": "hello", "submit": true}'
```

---

## Development Conventions

### Obsidian Vault Structure (Recommended)

```
Vault/
├── Dashboard.md              # Real-time status summary
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Q1 objectives & metrics
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Items requiring processing
├── In_Progress/<agent>/      # Claimed tasks (prevents double-work)
├── Pending_Approval/         # Awaiting human approval
├── Approved/                 # Approved actions (triggers execution)
├── Done/                     # Completed tasks
└── Briefings/                # CEO briefings & audits
```

### Watcher Script Pattern

All watchers inherit from `BaseWatcher`:

```python
class BaseWatcher(ABC):
    def check_for_updates(self) -> list:      # Return new items
    def create_action_file(self, item) -> Path # Create .md in Needs_Action
    def run(self):                             # Infinite loop with interval
```

### Human-in-the-Loop Pattern

For sensitive actions, Qwen writes an approval request file instead of acting:

```markdown
---
type: approval_request
action: payment
amount: 500.00
status: pending
---

## To Approve
Move this file to /Approved folder.
```

### Persistence Loop

```bash
# Start a loop for autonomous task completion
qwen "Process all files in /Needs_Action, move to /Done when complete"
```

---

## Hackathon Tiers

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12h | Obsidian dashboard, 1 watcher, basic Qwen integration |
| **Silver** | 20-30h | 2+ watchers, MCP server, approval workflow, scheduling |
| **Gold** | 40+h | Full integration, Odoo accounting, multiple MCPs, audit logging |
| **Platinum** | 60+h | Cloud deployment, work-zone specialization, A2A upgrade |

---

## Available Skills

### browsing-with-playwright

Browser automation via Playwright MCP server with 22 tools:

- **Navigation**: `browser_navigate`, `browser_navigate_back`, `browser_tabs`
- **Interaction**: `browser_click`, `browser_type`, `browser_fill_form`, `browser_select_option`
- **Observation**: `browser_snapshot`, `browser_take_screenshot`, `browser_console_messages`
- **Advanced**: `browser_run_code` (multi-step Playwright), `browser_evaluate` (JavaScript)

**Important**: Always use `--shared-browser-context` flag to maintain state across calls.

---

## Research & Community

- **Weekly Meeting**: Wednesdays 10:00 PM PKT on Zoom
- **First Meeting**: January 7th, 2026
- **YouTube**: [Panaversity Channel](https://www.youtube.com/@panaversity)

---

## References

- [Full Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Playwright Tools Reference](./.qwen/skills/browsing-with-playwright/references/playwright-tools.md)
- [Qwen Code Documentation](https://github.com/anthropics/qwen-code)
