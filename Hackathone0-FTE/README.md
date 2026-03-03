# AI Employee - Bronze Tier

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

This is a **Bronze Tier** implementation of the Personal AI Employee Hackathon 0. It provides the foundational layer for an autonomous AI assistant powered by Qwen Code and Obsidian.

---

## 📋 Bronze Tier Deliverables

- [x] Obsidian vault with `Dashboard.md` and `Company_Handbook.md`
- [x] One working Watcher script (File System monitoring)
- [x] Qwen Code integration for reading/writing to the vault
- [x] Basic folder structure: `/Inbox`, `/Needs_Action`, `/Done`
- [x] Orchestrator for triggering Qwen Code

---

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  File Drop      │────▶│  Filesystem      │────▶│  Needs_Action   │
│  (Drop Folder)  │     │  Watcher         │     │  Folder        │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
                                                          ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Dashboard.md   │◀────│  Orchestrator    │◀────│   Qwen Code     │
│  (Status)       │     │  (Coordinator)   │     │  (Reasoning)    │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

---

## 📁 Project Structure

```
Hackathone0-FTE/
├── AI_Employee_Vault/          # Obsidian vault
│   ├── Dashboard.md            # Real-time status dashboard
│   ├── Company_Handbook.md     # Rules of engagement
│   ├── Business_Goals.md       # Objectives and metrics
│   ├── Inbox/                  # Raw incoming items
│   ├── Needs_Action/           # Items requiring processing
│   ├── In_Progress/            # Claimed tasks
│   ├── Pending_Approval/       # Awaiting human approval
│   ├── Approved/               # Approved actions
│   ├── Rejected/               # Rejected items
│   ├── Done/                   # Completed tasks
│   ├── Logs/                   # System logs
│   ├── Briefings/              # CEO briefings
│   ├── Drop/                   # Archived dropped files
│   └── Accounting/             # Financial records
│
├── watchers/                   # Watcher scripts
│   ├── base_watcher.py         # Abstract base class
│   └── filesystem_watcher.py   # File system monitor
│
├── orchestrator.py             # Main orchestration script
└── README.md                   # This file
```

---

## 🚀 Quick Start

### Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| [Python](https://python.org) | 3.13+ | Watcher scripts |
| [Qwen Code](https://github.com/anthropics/qwen-code) | Latest | Reasoning engine |
| [Obsidian](https://obsidian.md) | v1.10.6+ | Dashboard/Knowledge base |

### Installation

1. **Clone or download this repository**

2. **Install Python dependencies** (optional, for advanced features):
   ```bash
   pip install watchdog
   ```

3. **Verify Qwen Code installation**:
   ```bash
   qwen --version
   ```

4. **Open the vault in Obsidian**:
   - Launch Obsidian
   - Click "Open folder as vault"
   - Select `AI_Employee_Vault` folder

---

## 📖 Usage

### Method 1: File Drop (Simplest)

1. **Drop a file** into the `Drop` folder:
   - Any file you place here will be detected
   - The watcher creates an action file in `Needs_Action`

2. **Run the orchestrator**:
   ```bash
   python orchestrator.py AI_Employee_Vault --once
   ```

3. **Review Qwen's processing** in Obsidian:
   - Check `Needs_Action/` for new items
   - Qwen will create plans and take actions

### Method 2: Continuous Monitoring

1. **Start the Filesystem Watcher** (in one terminal):
   ```bash
   python watchers/filesystem_watcher.py AI_Employee_Vault AI_Employee_Vault/Drop 30
   ```

2. **Start the Orchestrator** (in another terminal):
   ```bash
   python orchestrator.py AI_Employee_Vault --interval 60
   ```

3. **Drop files anytime** - they'll be processed automatically!

### Method 3: Manual Trigger

1. **Create a file directly** in `Needs_Action/`:
   ```markdown
   ---
   type: manual_task
   priority: high
   ---

   # Task Description

   Please process this task...
   ```

2. **Run the orchestrator**:
   ```bash
   python orchestrator.py AI_Employee_Vault --once
   ```

---

## 🔧 Configuration

### Watcher Settings

Edit `watchers/filesystem_watcher.py` to customize:

```python
# Check interval (seconds)
check_interval = 30

# Drop folder location
drop_folder = Path("AI_Employee_Vault/Drop")
```

### Orchestrator Settings

Edit `orchestrator.py` to customize:

```python
# Check interval (seconds)
check_interval = 60

# Qwen Code timeout (seconds)
timeout = 300
```

---

## 📊 Workflow

### File Processing Flow

1. **File dropped** → Detected by Filesystem Watcher
2. **Action file created** → Metadata `.md` in `Needs_Action/`
3. **Orchestrator triggers Qwen** → Reads and processes file
4. **Qwen takes action** → Creates plans, moves files
5. **Dashboard updated** → Status reflects current state

### Human-in-the-Loop

For actions requiring approval:

1. Qwen creates file in `Pending_Approval/`
2. **You review** the file in Obsidian
3. **Move to `Approved/`** to authorize action
4. Orchestrator processes approved actions
5. File moves to `Done/` when complete

---

## 🧪 Testing

### Test the Filesystem Watcher

1. **Create a test file**:
   ```bash
   echo "Test content" > AI_Employee_Vault/Drop/test_file.txt
   ```

2. **Run watcher once**:
   ```bash
   python watchers/filesystem_watcher.py AI_Employee_Vault AI_Employee_Vault/Drop --help
   ```

3. **Check Needs_Action folder**:
   - Should see `FILE_test_file.txt.md`

### Test the Orchestrator

```bash
# Single cycle
python orchestrator.py AI_Employee_Vault --once

# Check logs
cat AI_Employee_Vault/Logs/*orchestrator.log
```

---

## 📝 Example: Processing a Document

### Step 1: Drop a File

Place `invoice_template.pdf` in `AI_Employee_Vault/Drop/`

### Step 2: Watcher Creates Action File

```markdown
---
type: file_drop
source: filesystem_watcher
original_name: invoice_template.pdf
file_size_human: 245.00 KB
detected: 2026-03-02T10:30:00
status: pending
---

# File Drop for Processing

## Suggested Actions
- [ ] Review file content
- [ ] Categorize file
- [ ] Take necessary action
```

### Step 3: Qwen Processes

Qwen reads the file and:
- Creates a plan in `Plans/`
- Categorizes the document
- Moves to `Done/` when complete

### Step 4: Dashboard Updates

```markdown
| Metric | Value |
|--------|-------|
| Pending Actions | 0 |
| Completed Today | 1 |
```

---

## 🔍 Troubleshooting

### Qwen Code Not Found

```bash
# Install Qwen Code (if applicable based on your setup)
# Note: Qwen Code may be accessed via API or local installation
# Check documentation for your specific setup
```

### Watcher Not Detecting Files

- Check file isn't being written (no `.tmp` extension)
- Verify drop folder path is correct
- Check logs in `AI_Employee_Vault/Logs/`

### Orchestrator Not Processing

- Ensure Qwen Code is properly configured
- Check vault path is absolute
- Review orchestrator logs

---

## 📈 Next Steps (Silver Tier)

To upgrade to Silver Tier, add:

1. **Gmail Watcher** - Monitor email inbox
2. **WhatsApp Watcher** - Monitor messages (Playwright)
3. **MCP Server** - Send emails autonomously
4. **Scheduled Tasks** - Cron/Task Scheduler integration
5. **Plan.md Creation** - Qwen creates detailed plans

---

## 📚 Resources

- [Full Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Qwen Code Documentation](https://github.com/anthropics/qwen-code)
- [Obsidian Help](https://help.obsidian.md)

---

## 🤝 Contributing

This is a hackathon project. Feel free to:

1. Fork and enhance
2. Add new watcher types
3. Improve Qwen integration
4. Share your extensions

---

## 📄 License

This project is part of the Personal AI Employee Hackathon 0.

---

*Built with ❤️ for the AI Employee Hackathon 0*
