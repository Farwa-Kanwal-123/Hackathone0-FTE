"""
Orchestrator Module

Main orchestration script that:
1. Monitors the Needs_Action folder for new items
2. Triggers Claude Code to process items
3. Updates the Dashboard.md with current status
4. Manages the overall AI Employee workflow

Usage:
    python orchestrator.py /path/to/vault [--interval SECONDS]
"""

import sys
import subprocess
import shutil
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.
    
    Coordinates between watchers, Claude Code, and the Obsidian vault.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Define folders
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.in_progress = self.vault_path / 'In_Progress'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs_path = self.vault_path / 'Logs'
        self.briefings = self.vault_path / 'Briefings'
        
        # Dashboard and key files
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.handbook = self.vault_path / 'Company_Handbook.md'
        self.business_goals = self.vault_path / 'Business_Goals.md'
        
        # Ensure all directories exist
        self._ensure_directories()
        
        # Setup logging
        self.logger = self._setup_logging()
        
        self.logger.info(f'Orchestrator initialized')
        self.logger.info(f'Vault path: {self.vault_path}')
    
    def _ensure_directories(self) -> None:
        """Ensure all required directories exist."""
        for folder in [self.inbox, self.needs_action, self.in_progress, 
                       self.pending_approval, self.approved, self.rejected,
                       self.done, self.logs_path, self.briefings]:
            folder.mkdir(parents=True, exist_ok=True)
    
    def _setup_logging(self) -> Any:
        """Setup logging."""
        import logging
        
        log_file = self.logs_path / f'{datetime.now().strftime("%Y-%m-%d")}_orchestrator.log'
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        logger = logging.getLogger('Orchestrator')
        logger.setLevel(logging.DEBUG)
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    def count_files(self, folder: Path) -> int:
        """Count .md files in a folder."""
        if not folder.exists():
            return 0
        return len([f for f in folder.iterdir() if f.is_file() and f.suffix == '.md'])
    
    def get_pending_items(self) -> List[Path]:
        """Get list of pending items in Needs_Action folder."""
        if not self.needs_action.exists():
            return []
        return [f for f in self.needs_action.iterdir() 
                if f.is_file() and f.suffix == '.md']
    
    def get_approval_items(self) -> List[Path]:
        """Get list of items awaiting approval."""
        if not self.pending_approval.exists():
            return []
        return [f for f in self.pending_approval.iterdir() 
                if f.is_file() and f.suffix == '.md']
    
    def update_dashboard(self) -> None:
        """Update the Dashboard.md with current status."""
        if not self.dashboard.exists():
            self.logger.warning('Dashboard.md not found')
            return
        
        # Count items in each folder
        pending_count = self.count_files(self.needs_action)
        in_progress_count = self.count_files(self.in_progress)
        approval_count = self.count_files(self.pending_approval)
        done_today = self._count_done_today()
        
        # Get recent activity
        recent_items = self._get_recent_activity()
        
        # Read current dashboard (with UTF-8 encoding for Windows)
        content = self.dashboard.read_text(encoding='utf-8')
        
        # Update timestamp
        content = content.replace(
            'last_updated: {}'.format(self._extract_date(content)),
            f'last_updated: {datetime.now().strftime("%Y-%m-%dT%H:%M:%S")}'
        )
        
        # Update Quick Status table
        status_table = f'''| Metric | Value |
|--------|-------|
| **Pending Actions** | {pending_count} |
| **In Progress** | {in_progress_count} |
| **Awaiting Approval** | {approval_count} |
| **Completed Today** | {done_today} |
| **Last Activity** | {datetime.now().strftime("%Y-%m-%d %H:%M")} |'''
        
        content = self._replace_section(content, 'Quick Status', status_table)
        
        # Update pending approvals section
        if approval_count > 0:
            approval_items = self._format_approval_list(self.get_approval_items())
            content = self._replace_section(content, 'Pending Approvals', approval_items)
        else:
            content = self._replace_section(content, 'Pending Approvals', '*No items awaiting approval*')
        
        # Write updated dashboard (with UTF-8 encoding for Windows)
        self.dashboard.write_text(content, encoding='utf-8')
        self.logger.debug('Dashboard updated')
    
    def _extract_date(self, content: str) -> str:
        """Extract last_updated date from content."""
        for line in content.split('\n'):
            if line.startswith('last_updated:'):
                return line.split(':', 1)[1].strip()
        return ''
    
    def _replace_section(self, content: str, section_header: str, new_content: str) -> str:
        """Replace content under a section header."""
        lines = content.split('\n')
        in_section = False
        result = []
        
        for i, line in enumerate(lines):
            if section_header in line and '##' in line:
                in_section = True
                result.append(line)
                result.append('')
                result.append(new_content)
                result.append('')
                continue
            
            if in_section:
                if line.startswith('##') and line.strip():
                    in_section = False
                    result.append(line)
            else:
                result.append(line)
        
        return '\n'.join(result)
    
    def _count_done_today(self) -> int:
        """Count items moved to Done today."""
        if not self.done.exists():
            return 0
        
        today = datetime.now().strftime('%Y-%m-%d')
        count = 0
        
        for f in self.done.iterdir():
            if f.is_file() and f.suffix == '.md':
                try:
                    content = f.read_text()
                    if today in content:
                        count += 1
                except:
                    pass
        
        return count
    
    def _get_recent_activity(self) -> List[Dict[str, str]]:
        """Get recent activity from Done folder."""
        if not self.done.exists():
            return []
        
        items = []
        for f in sorted(self.done.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True)[:5]:
            if f.is_file() and f.suffix == '.md':
                items.append({
                    'name': f.name,
                    'time': datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                })
        
        return items
    
    def _format_approval_list(self, items: List[Path]) -> str:
        """Format approval items as markdown list."""
        if not items:
            return '*No items awaiting approval*'
        
        lines = []
        for item in items:
            content = item.read_text()
            # Extract action type from frontmatter
            action_type = 'Unknown'
            for line in content.split('\n')[:20]:
                if line.startswith('action:'):
                    action_type = line.split(':', 1)[1].strip()
                    break
                elif line.startswith('type:'):
                    action_type = line.split(':', 1)[1].strip()
                    break
            
            lines.append(f"- [ ] `{item.name}` - Type: {action_type}")
        
        return '\n'.join(lines)
    
    def trigger_qwen(self, prompt: str) -> bool:
        """
        Trigger Qwen Code to process items.

        Args:
            prompt: The prompt to give Qwen Code

        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info(f'Triggering Qwen Code with prompt: {prompt[:100]}...')

            # Change to vault directory and run Qwen Code
            # On Windows, use qwen.cmd; on Unix use qwen
            import platform
            if platform.system() == 'Windows':
                cmd = ['qwen.cmd', '--prompt', prompt]
            else:
                cmd = ['qwen', '--prompt', prompt]

            # Run Qwen Code in the vault directory
            result = subprocess.run(
                cmd,
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            if result.returncode == 0:
                self.logger.info('Qwen Code completed successfully')
                return True
            else:
                self.logger.error(f'Qwen Code failed: {result.stderr}')
                return False

        except subprocess.TimeoutExpired:
            self.logger.error('Qwen Code timed out')
            return False
        except FileNotFoundError:
            self.logger.error('Qwen Code not found. Make sure it is installed and in PATH.')
            self.logger.error('Check Qwen Code documentation for installation instructions')
            return False
        except Exception as e:
            self.logger.error(f'Error triggering Qwen Code: {e}')
            return False
    
    def process_needs_action(self) -> int:
        """
        Process all items in Needs_Action folder.
        
        Returns:
            Number of items processed
        """
        items = self.get_pending_items()
        
        if not items:
            self.logger.debug('No items in Needs_Action')
            return 0
        
        self.logger.info(f'Found {len(items)} item(s) in Needs_Action')

        # Create prompt for Qwen
        item_names = ', '.join([i.name for i in items])
        prompt = f'''Process the following files in the Needs_Action folder: {item_names}

For each file:
1. Read and understand the content
2. Determine what action is needed
3. If approval is required, create a file in Pending_Approval
4. If action can be taken autonomously, take it and move to Done
5. Update the Dashboard with progress

Refer to Company_Handbook.md for rules and guidelines.
'''

        # Trigger Qwen Code
        success = self.trigger_qwen(prompt)

        if success:
            return len(items)
        return 0
    
    def check_approved_actions(self) -> int:
        """
        Check for approved actions and execute them.
        
        Returns:
            Number of approved actions processed
        """
        items = self.get_approval_items()
        
        if not items:
            return 0
        
        self.logger.info(f'Found {len(items)} approved action(s)')
        
        # For Bronze tier, we just notify that approval files exist
        # In higher tiers, this would trigger MCP servers
        
        for item in items:
            self.logger.info(f'Approved action ready: {item.name}')
            # Move to Done after processing
            # (In Bronze tier, human handles the actual action)
        
        return len(items)
    
    def run_cycle(self) -> Dict[str, int]:
        """
        Run one complete orchestration cycle.
        
        Returns:
            Dictionary with counts of processed items
        """
        self.logger.info('Starting orchestration cycle')
        
        results = {
            'needs_action_processed': 0,
            'approved_actions': 0
        }
        
        # Process Needs_Action items
        results['needs_action_processed'] = self.process_needs_action()
        
        # Check approved actions
        results['approved_actions'] = self.check_approved_actions()
        
        # Update dashboard
        self.update_dashboard()
        
        self.logger.info(f'Cycle complete: {results}')
        return results
    
    def run(self) -> None:
        """
        Main run loop.
        
        Continuously monitors and processes items.
        """
        import time
        
        self.logger.info(f'Starting Orchestrator (interval: {self.check_interval}s)')
        
        try:
            while True:
                self.run_cycle()
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise
    
    def run_once(self) -> Dict[str, int]:
        """Run a single cycle (useful for testing or cron)."""
        return self.run_cycle()


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <vault_path> [--interval SECONDS]")
        print("\nExample:")
        print("  python orchestrator.py ./AI_Employee_Vault --interval 60")
        print("\nFor single cycle (cron):")
        print("  python orchestrator.py ./AI_Employee_Vault --once")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    check_interval = 60
    run_once = False
    
    # Parse arguments
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--interval' and i + 1 < len(sys.argv):
            check_interval = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--once':
            run_once = True
            i += 1
        else:
            i += 1
    
    orchestrator = Orchestrator(vault_path, check_interval)
    
    if run_once:
        results = orchestrator.run_once()
        print(f"Cycle complete: {results}")
    else:
        orchestrator.run()


if __name__ == '__main__':
    main()
