# How to Run AI Employee - Bronze Tier

## ✅ Quick Test (Already Completed)

Your system is **working correctly**! Here's what happened:

```
✓ Filesystem Watcher: Detected test_run.txt
✓ Action File Created: FILE_test_run_txt.md in Needs_Action/
✓ Orchestrator: Found 5 items to process
⚠ Qwen Code: Not installed (expected for testing)
```

---

## 🚀 Running the System

### Method 1: Single Cycle (Recommended for Testing)

```bash
# Navigate to project folder
cd D:\Quarter_4\Hackathone0-FTE

# 1. Drop a file
echo "Process this" > AI_Employee_Vault\Drop\myfile.txt

# 2. Run watcher (processes drop folder)
python -c "from watchers.filesystem_watcher import FilesystemWatcher; w = FilesystemWatcher('AI_Employee_Vault', 'AI_Employee_Vault/Drop'); w.run_once()"

# 3. Run orchestrator (triggers Qwen Code)
python orchestrator.py AI_Employee_Vault --once
```

### Method 2: Continuous Monitoring (Background Mode)

**Terminal 1 - Filesystem Watcher:**
```bash
cd D:\Quarter_4\Hackathone0-FTE
python watchers\filesystem_watcher.py AI_Employee_Vault AI_Employee_Vault\Drop 30
```

**Terminal 2 - Orchestrator:**
```bash
cd D:\Quarter_4\Hackathone0-FTE
python orchestrator.py AI_Employee_Vault --interval 60
```

**To Stop:** Press `Ctrl+C` in each terminal

### Method 3: Windows Task Scheduler (Automated)

For always-on operation, create scheduled tasks:

```powershell
# Create task for watcher (runs every minute)
$action = New-ScheduledTaskAction -Execute "python" -Argument "D:\Quarter_4\Hackathone0-FTE\watchers\filesystem_watcher.py AI_Employee_Vault AI_Employee_Vault\Drop"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)
Register-ScheduledTask -TaskName "AI_Employee_Watcher" -Action $action -Trigger $trigger

# Create task for orchestrator (runs every 5 minutes)
$action = New-ScheduledTaskAction -Execute "python" -Argument "D:\Quarter_4\Hackathone0-FTE\orchestrator.py AI_Employee_Vault --once"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5)
Register-ScheduledTask -TaskName "AI_Employee_Orchestrator" -Action $action -Trigger $trigger
```

---

## 📋 Step-by-Step Workflow

### Step 1: Drop a File

Place any file in the Drop folder:

```bash
# Example: Drop an invoice
echo "Invoice #123 - Client A - $500" > AI_Employee_Vault\Drop\invoice_jan.txt

# Example: Drop a document
echo "Meeting notes from today's client call" > AI_Employee_Vault\Drop\meeting_notes.txt
```

### Step 2: Watcher Processes

The filesystem watcher automatically:
1. **Detects** the new file
2. **Copies** it to `Drop/Archive/` with date prefix
3. **Creates** action file in `Needs_Action/`
4. **Removes** original from Drop folder

**Output:**
```
2026-03-02 01:04:38 - FilesystemWatcher - INFO - New file detected: invoice_jan.txt
2026-03-02 01:04:38 - FilesystemWatcher - INFO - Archived file to: AI_Employee_Vault\Drop\Archive\2026-03-02_invoice_jan.txt
2026-03-02 01:04:38 - FilesystemWatcher - INFO - Created action file: FILE_invoice_jan_txt.md
```

### Step 3: Orchestrator Triggers Qwen

The orchestrator:
1. **Finds** files in `Needs_Action/`
2. **Calls** Qwen Code with processing prompt
3. **Updates** Dashboard.md

**Note:** Qwen Code must be configured. See "Qwen Code Setup" below.

### Step 4: Review in Obsidian

1. Open Obsidian
2. Open `AI_Employee_Vault` as vault
3. Check files:
   - `Needs_Action/` - Pending items
   - `Dashboard.md` - Current status
   - `Logs/` - System logs

---

## 🤖 Qwen Code Setup

### Option A: Manual Processing (No Installation)

Since Qwen Code may not be installed, you can process manually:

1. **Open Obsidian** and navigate to `Needs_Action/`
2. **Read** an action file (e.g., `FILE_invoice_jan_txt.md`)
3. **Use Qwen Code** (web/API) with prompt:
   ```
   I have a file in my AI Employee vault that needs processing:
   
   [Copy content of action file here]
   
   Based on the Company Handbook rules:
   1. What action should be taken?
   2. Should this require approval?
   3. Create a plan for processing
   ```
4. **Manually move** file to appropriate folder based on Qwen's response

### Option B: Configure Qwen Code CLI

If you have Qwen Code CLI installed:

```bash
# Verify installation
qwen --version

# Test prompt
qwen --prompt "Hello, are you ready to help?"
```

The orchestrator will automatically call `qwen --prompt` for processing.

### Option C: API Integration

Edit `orchestrator.py` and modify `trigger_qwen()`:

```python
def trigger_qwen(self, prompt: str) -> bool:
    import requests
    
    # Your Qwen API configuration
    api_key = "YOUR_API_KEY"
    endpoint = "YOUR_API_ENDPOINT"
    
    response = requests.post(
        endpoint,
        headers={"Authorization": f"Bearer {api_key}"},
        json={"prompt": prompt}
    )
    
    return response.status_code == 200
```

---

## 📊 Monitoring & Logs

### View Current Status

```bash
# Check Needs_Action folder
dir AI_Employee_Vault\Needs_Action

# Check Done folder
dir AI_Employee_Vault\Done

# View Dashboard
type AI_Employee_Vault\Dashboard.md
```

### View Logs

```bash
# Today's watcher log
type AI_Employee_Vault\Logs\*.log

# Today's orchestrator log
type AI_Employee_Vault\Logs\*orchestrator.log
```

### Open in Obsidian

1. Launch Obsidian
2. Click "Open folder as vault"
3. Select `D:\Quarter_4\Hackathone0-FTE\AI_Employee_Vault`
4. Browse files visually

---

## 🧪 Testing Commands

### Test Filesystem Watcher

```bash
cd D:\Quarter_4\Hackathone0-FTE

# Create test file
echo "Test content" > AI_Employee_Vault\Drop\test.txt

# Run watcher
python -c "from watchers.filesystem_watcher import FilesystemWatcher; w = FilesystemWatcher('AI_Employee_Vault', 'AI_Employee_Vault/Drop'); print(f'Processed {w.run_once()} file(s)')"

# Check result
dir AI_Employee_Vault\Needs_Action\FILE_test_txt.md
```

### Test Orchestrator

```bash
cd D:\Quarter_4\Hackathone0-FTE

# Run single cycle
python orchestrator.py AI_Employee_Vault --once

# Check logs
type AI_Employee_Vault\Logs\*orchestrator.log
```

### Test Complete Workflow

```bash
# 1. Create test file
echo "Urgent: Process this invoice" > AI_Employee_Vault\Drop\urgent.txt

# 2. Run watcher
python -c "from watchers.filesystem_watcher import FilesystemWatcher; w = FilesystemWatcher('AI_Employee_Vault', 'AI_Employee_Vault/Drop'); w.run_once()"

# 3. Run orchestrator
python orchestrator.py AI_Employee_Vault --once

# 4. Check results in Obsidian
```

---

## ❓ Troubleshooting

### "Qwen Code not found"

**This is expected** if Qwen Code isn't installed. Options:

1. **Manual processing** (Option A above) - No installation needed
2. **Install Qwen Code** - Follow official documentation
3. **Use API** - Modify orchestrator for API calls

### Watcher Not Detecting Files

```bash
# Check drop folder
dir AI_Employee_Vault\Drop

# Check file isn't hidden
dir AI_Employee_Vault\Drop /a

# Verify permissions
icacls AI_Employee_Vault\Drop
```

### Orchestrator Not Running

```bash
# Check Python path
where python

# Verify orchestrator syntax
python orchestrator.py --help

# Check logs
type AI_Employee_Vault\Logs\*orchestrator.log
```

### Files Stuck in Needs_Action

This means Qwen Code isn't processing them. Either:

1. **Install/configure Qwen Code**
2. **Process manually** in Obsidian
3. **Move files manually** to Done after review

---

## 📈 Daily Operation

### Morning Check (2 minutes)

1. Open Obsidian vault
2. Check `Dashboard.md` for pending items
3. Review `Needs_Action/` folder
4. Process or approve items

### Evening Review (5 minutes)

1. Check `Done/` folder for completed items
2. Review `Logs/` for errors
3. Plan next day's priorities

### Weekly Audit (15 minutes)

1. Review all `Done/` files from the week
2. Check `Company_Handbook.md` for rule updates
3. Update `Business_Goals.md` with progress
4. Clear out `Rejected/` folder

---

## 🎯 Next Steps

After mastering Bronze Tier:

1. **Add more watchers** (Gmail, WhatsApp)
2. **Set up scheduled tasks** for automation
3. **Configure Qwen Code** for autonomous processing
4. **Upgrade to Silver Tier** with MCP servers

---

## 📚 Quick Reference

| Command | Purpose |
|---------|---------|
| `python watchers\filesystem_watcher.py AI_Employee_Vault AI_Employee_Vault\Drop` | Start watcher (continuous) |
| `python -c "from watchers.filesystem_watcher...w.run_once()"` | Run watcher (single cycle) |
| `python orchestrator.py AI_Employee_Vault --once` | Run orchestrator (single cycle) |
| `python orchestrator.py AI_Employee_Vault --interval 60` | Run orchestrator (continuous) |
| `dir AI_Employee_Vault\Needs_Action` | Check pending items |
| `type AI_Employee_Vault\Dashboard.md` | View dashboard |

---

*Bronze Tier - Powered by Qwen Code*
