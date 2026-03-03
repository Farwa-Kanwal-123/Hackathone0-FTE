# Quick Start with Qwen Code

This guide helps you integrate Qwen Code with your AI Employee Bronze Tier setup.

---

## 📋 Prerequisites

- Python 3.13+
- Obsidian v1.10.6+
- Qwen Code access (via API or local installation)

---

## 🚀 Setup Steps

### Step 1: Open Your Vault in Obsidian

1. Launch Obsidian
2. Click "Open folder as vault"
3. Select `AI_Employee_Vault` folder

### Step 2: Verify Your Setup

```bash
# Check Python version
python --version

# Check vault structure
ls AI_Employee_Vault/
```

### Step 3: Test the Filesystem Watcher

```bash
# Create a test file
echo "Process this document" > AI_Employee_Vault/Drop/test.txt

# Run the watcher
python watchers/filesystem_watcher.py AI_Employee_Vault AI_Employee_Vault/Drop
```

### Step 4: Run the Orchestrator

```bash
# Single cycle test
python orchestrator.py AI_Employee_Vault --once

# Check logs
cat AI_Employee_Vault/Logs/*orchestrator.log
```

---

## 🤖 Using Qwen Code

### Option 1: Manual Processing

1. **Check Needs_Action folder** in Obsidian
2. **Read the action files** (e.g., `FILE_test_txt.md`)
3. **Use Qwen Code** to process:
   ```
   Read the file at Needs_Action/FILE_test_txt.md and:
   1. Understand what action is needed
   2. Create a plan in Plans/
   3. Move to Done when complete
   ```

### Option 2: Automated Processing

The orchestrator is configured to call `qwen --prompt` automatically.

**Configure for your Qwen Code setup:**

Edit `orchestrator.py` and modify the `trigger_qwen` method:

```python
def trigger_qwen(self, prompt: str) -> bool:
    # For API-based Qwen Code
    import requests
    
    response = requests.post(
        'YOUR_QWEN_API_ENDPOINT',
        json={'prompt': prompt}
    )
    
    if response.status_code == 200:
        self.logger.info('Qwen Code completed successfully')
        return True
    return False
```

---

## 📁 File Workflow

### 1. Drop a File

```bash
echo "Invoice for Client A - $500" > AI_Employee_Vault/Drop/invoice.txt
```

### 2. Watcher Creates Action File

The filesystem watcher:
- Detects the new file
- Copies it to `Drop/Archive/`
- Creates `Needs_Action/FILE_invoice_txt.md`

### 3. Qwen Processes

Qwen reads the action file and:
- Creates a plan in `Plans/`
- Takes appropriate action
- Moves file to `Done/` when complete

### 4. Dashboard Updates

The orchestrator updates `Dashboard.md` with:
- Pending actions count
- Completed tasks
- Recent activity

---

## 🔧 Customization

### Change Check Interval

```python
# In filesystem_watcher.py
check_interval = 30  # Check every 30 seconds
```

### Add Custom Processing Rules

Edit `Company_Handbook.md` to add your specific rules:

```markdown
## Custom Rules

- All invoices over $100 require approval
- Client emails get response within 24 hours
- Friday: Generate weekly report
```

---

## 📊 Monitoring

### Check Logs

```bash
# Today's watcher log
cat AI_Employee_Vault/Logs/2026-03-02.log

# Today's orchestrator log
cat AI_Employee_Vault/Logs/*orchestrator.log
```

### View Dashboard

Open `Dashboard.md` in Obsidian to see:
- Pending actions
- In-progress tasks
- Completed items
- Financial snapshot

---

## ❓ Troubleshooting

### Qwen Code Not Responding

1. Verify Qwen Code is properly configured
2. Check API credentials (if using API)
3. Review logs for error messages

### Files Not Being Processed

1. Check watcher is running: `ps aux | grep filesystem_watcher`
2. Verify drop folder permissions
3. Check `Needs_Action/` for action files

### Dashboard Not Updating

1. Run orchestrator manually: `python orchestrator.py AI_Employee_Vault --once`
2. Check UTF-8 encoding in files
3. Review orchestrator logs

---

## 📈 Next Steps

After mastering Bronze Tier:

1. **Add Gmail Watcher** - Monitor email inbox
2. **Add MCP Servers** - Enable autonomous actions
3. **Set up Scheduling** - Run watchers via cron/Task Scheduler
4. **Upgrade to Silver Tier** - Multiple watchers + approval workflow

---

## 📚 Resources

- [Full README](./README.md)
- [Company Handbook](./AI_Employee_Vault/Company_Handbook.md)
- [Business Goals](./AI_Employee_Vault/Business_Goals.md)

---

*Powered by Qwen Code - Bronze Tier Implementation*
