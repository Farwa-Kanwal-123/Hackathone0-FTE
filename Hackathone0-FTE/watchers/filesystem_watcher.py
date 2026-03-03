"""
File System Watcher Module

Monitors a drop folder for new files and creates action files in the Needs_Action folder.
This is the simplest watcher to set up and test for the Bronze tier.

Usage:
    python filesystem_watcher.py /path/to/vault /path/to/drop_folder
"""

import sys
import hashlib
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

# Add watchers directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))
from base_watcher import BaseWatcher


class FileDropItem:
    """Represents a file dropped for processing."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.file_name = file_path.name
        self.file_size = file_path.stat().st_size
        self.file_size_human = self._human_readable_size(self.file_size)
        self.created_time = datetime.fromtimestamp(self.file_path.stat().st_ctime)
        self.modified_time = datetime.fromtimestamp(self.file_path.stat().st_mtime)
        self.file_hash = self._calculate_hash()
    
    def _calculate_hash(self) -> str:
        """Calculate MD5 hash of file for deduplication."""
        hash_md5 = hashlib.md5()
        with open(self.file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for action file creation."""
        return {
            'file_name': self.file_name,
            'file_path': str(self.file_path),
            'file_size': self.file_size,
            'file_size_human': self._human_readable_size(self.file_size),
            'created_time': self.created_time.isoformat(),
            'modified_time': self.modified_time.isoformat(),
            'file_hash': self.file_hash
        }
    
    @staticmethod
    def _human_readable_size(size: int) -> str:
        """Convert bytes to human readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"


class FilesystemWatcher(BaseWatcher):
    """
    Watches a drop folder for new files.
    
    When a file is detected, it:
    1. Copies the file to the vault
    2. Creates a metadata .md file in Needs_Action
    """
    
    def __init__(self, vault_path: str, drop_folder: str, check_interval: int = 30):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            drop_folder: Path to the folder to watch for new files
            check_interval: Seconds between checks (default: 30)
        """
        super().__init__(vault_path, check_interval)
        
        self.drop_folder = Path(drop_folder)
        self.files_archive = self.vault_path / 'Drop' / 'Archive'
        
        # Ensure directories exist
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        self.files_archive.mkdir(parents=True, exist_ok=True)
        
        # Load previously processed file hashes
        self.processed_hashes = self._load_processed_hashes()
        
        self.logger.info(f'Drop folder: {self.drop_folder}')
    
    def _load_processed_hashes(self) -> set:
        """Load previously processed file hashes."""
        state_file = self.logs_path / 'filesystem_watcher_hashes.txt'
        if state_file.exists():
            content = state_file.read_text().strip()
            if content:
                return set(content.split('\n'))
        return set()
    
    def _save_processed_hashes(self) -> None:
        """Save processed file hashes to state file."""
        state_file = self.logs_path / 'filesystem_watcher_hashes.txt'
        state_file.write_text('\n'.join(self.processed_hashes))
    
    def check_for_updates(self) -> List[FileDropItem]:
        """
        Check the drop folder for new files.
        
        Returns:
            List of new FileDropItem objects
        """
        if not self.drop_folder.exists():
            self.logger.warning(f'Drop folder does not exist: {self.drop_folder}')
            return []
        
        new_items = []
        
        # Get all files in drop folder (not directories)
        for file_path in self.drop_folder.iterdir():
            if file_path.is_file() and not file_path.name.startswith('.'):
                try:
                    item = FileDropItem(file_path)
                    
                    # Skip if already processed
                    if item.file_hash in self.processed_hashes:
                        self.logger.debug(f'File already processed: {item.file_name}')
                        continue
                    
                    # Skip temporary files (being written)
                    if file_path.name.endswith('.tmp') or file_path.name.endswith('.part'):
                        continue
                    
                    new_items.append(item)
                    self.logger.info(f'New file detected: {item.file_name} ({item.file_size_human})')
                    
                except Exception as e:
                    self.logger.error(f'Error processing file {file_path}: {e}')
        
        return new_items
    
    def create_action_file(self, item: FileDropItem) -> Optional[Path]:
        """
        Create an action file for the dropped file.
        
        Args:
            item: FileDropItem to create action file for
            
        Returns:
            Path to created action file
        """
        try:
            # Copy file to archive
            archive_path = self.files_archive / f"{datetime.now().strftime('%Y-%m-%d')}_{item.file_name}"
            shutil.copy2(item.file_path, archive_path)
            self.logger.info(f'Archived file to: {archive_path}')
            
            # Create metadata content
            content = f'''---
type: file_drop
source: filesystem_watcher
original_name: {item.file_name}
archive_path: {archive_path}
file_size: {item.file_size}
file_size_human: {item.file_size_human}
detected: {datetime.now().isoformat()}
file_hash: {item.file_hash}
status: pending
priority: medium
---

# File Drop for Processing

## File Details

- **Original Name**: {item.file_name}
- **Size**: {item.file_size_human}
- **Detected**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Archived At**: `{archive_path}`

## Suggested Actions

- [ ] Review file content
- [ ] Categorize file
- [ ] Take necessary action
- [ ] Move to Done when complete

## Notes

```
Add notes here...
```

---
*Generated by Filesystem Watcher*
'''
            
            # Create action file
            safe_name = "".join(c if c.isalnum() or c in ' -_' else '_' for c in item.file_name)
            action_filename = f"FILE_{safe_name}.md"
            action_filepath = self.needs_action / action_filename
            
            action_filepath.write_text(content)
            
            # Mark as processed
            self.processed_hashes.add(item.file_hash)
            self._save_processed_hashes()
            
            # Remove original file from drop folder
            item.file_path.unlink()
            self.logger.info(f'Removed original file from drop folder: {item.file_name}')
            
            return action_filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            return None
    
    def run_once(self) -> int:
        """
        Run a single check cycle (useful for testing or cron jobs).
        
        Returns:
            Number of new files processed
        """
        items = self.check_for_updates()
        for item in items:
            self.create_action_file(item)
        return len(items)


def main():
    """Main entry point for running the watcher."""
    if len(sys.argv) < 3:
        print("Usage: python filesystem_watcher.py <vault_path> <drop_folder> [check_interval]")
        print("\nExample:")
        print("  python filesystem_watcher.py ./AI_Employee_Vault ./Drop_Folder 30")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    drop_folder = sys.argv[2]
    check_interval = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    
    watcher = FilesystemWatcher(vault_path, drop_folder, check_interval)
    watcher.run()


if __name__ == '__main__':
    main()
