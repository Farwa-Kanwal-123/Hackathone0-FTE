"""
Base Watcher Module

Abstract base class for all watcher scripts in the AI Employee system.
Watchers monitor external inputs and create actionable .md files in the Needs_Action folder.
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Any, Optional


class BaseWatcher(ABC):
    """
    Abstract base class for all watcher scripts.
    
    Watchers run continuously in the background, monitoring various inputs
    and creating actionable files for Claude Code to process.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.in_progress = self.vault_path / 'In_Progress'
        self.logs_path = self.vault_path / 'Logs'
        self.check_interval = check_interval
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.in_progress.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Track processed items to avoid duplicates
        self.processed_ids: set = set()
        
        self.logger.info(f'{self.__class__.__name__} initialized')
    
    def _setup_logging(self) -> None:
        """Setup logging to both file and console."""
        log_file = self.logs_path / f'{datetime.now().strftime("%Y-%m-%d")}.log'
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # Setup logger
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.DEBUG)
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    @abstractmethod
    def check_for_updates(self) -> List[Any]:
        """
        Check for new items that need processing.
        
        Returns:
            List of new items to process
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item: Any) -> Optional[Path]:
        """
        Create an action file in the Needs_Action folder.
        
        Args:
            item: The item to create an action file for
            
        Returns:
            Path to created file, or None if creation failed
        """
        pass
    
    def _is_already_processed(self, item_id: str) -> bool:
        """Check if an item has already been processed."""
        return item_id in self.processed_ids
    
    def _mark_as_processed(self, item_id: str) -> None:
        """Mark an item as processed."""
        self.processed_ids.add(item_id)
    
    def _get_existing_files(self) -> set:
        """Get set of existing file stems in Needs_Action folder."""
        if not self.needs_action.exists():
            return set()
        return {f.stem for f in self.needs_action.iterdir() if f.is_file()}
    
    def run(self) -> None:
        """
        Main run loop for the watcher.
        
        Continuously checks for updates and creates action files.
        Runs until interrupted (Ctrl+C).
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        
        try:
            while True:
                try:
                    # Check for new items
                    items = self.check_for_updates()
                    
                    if items:
                        self.logger.info(f'Found {len(items)} new item(s)')
                        for item in items:
                            try:
                                filepath = self.create_action_file(item)
                                if filepath:
                                    self.logger.info(f'Created action file: {filepath.name}')
                            except Exception as e:
                                self.logger.error(f'Error creating action file: {e}')
                    else:
                        self.logger.debug('No new items')
                    
                except Exception as e:
                    self.logger.error(f'Error in check cycle: {e}')
                
                # Wait before next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise
        finally:
            self.logger.info(f'{self.__class__.__name__} shutting down')


def load_processed_ids(vault_path: str, watcher_name: str) -> set:
    """
    Load previously processed IDs from a state file.
    
    Args:
        vault_path: Path to the Obsidian vault
        watcher_name: Name of the watcher (for state file naming)
        
    Returns:
        Set of processed item IDs
    """
    state_file = Path(vault_path) / 'Logs' / f'{watcher_name}_state.txt'
    if state_file.exists():
        content = state_file.read_text().strip()
        if content:
            return set(content.split('\n'))
    return set()


def save_processed_ids(vault_path: str, watcher_name: str, processed_ids: set) -> None:
    """
    Save processed IDs to a state file.
    
    Args:
        vault_path: Path to the Obsidian vault
        watcher_name: Name of the watcher
        processed_ids: Set of processed item IDs
    """
    state_file = Path(vault_path) / 'Logs' / f'{watcher_name}_state.txt'
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text('\n'.join(processed_ids))


if __name__ == '__main__':
    # Example usage (for testing)
    print("BaseWatcher is an abstract class. Subclass it to create a watcher.")
