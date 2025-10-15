"""
Firefox History Cleaner - Simplified version
Cleans specific website entries from Firefox browser history.
"""

import os
import sqlite3
import sys
from pathlib import Path
from typing import List, Optional
import logging
import argparse
import psutil
from win11toast import toast


class FirefoxHistoryCleaner:
    """Firefox browser history cleaner utility."""
    
    def __init__(self, dry_run: bool = False, debug: bool = False, config_file: Optional[str] = None):
        self.dry_run = dry_run
        self.debug = debug
        self.logger = self._setup_logging()
        self.patterns = self._load_patterns(config_file)
    
    def _setup_logging(self) -> logging.Logger:
        """Configure logging."""
        logging.basicConfig(
            level=logging.DEBUG if self.debug else logging.INFO,
            format='%(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)
    
    def _load_patterns(self, config_file: Optional[str]) -> List[str]:
        """Load URL patterns from config file or use defaults."""
        config_path = Path(config_file) if config_file else Path(__file__).parent / "websites_to_clean.txt"
        
        if config_path.exists():
            try:
                patterns = [line.strip() for line in config_path.read_text(encoding='utf-8').splitlines() 
                           if line.strip() and not line.startswith('#')]
                if patterns:
                    self.logger.info(f"Loaded {len(patterns)} patterns from config")
                    return patterns
            except Exception as e:
                self.logger.warning(f"Config file error: {e}")
        
        # Default patterns
        return ["%www.google.com%", "%www.google.fr%", "%photos.google.com%"]
    
    def _is_firefox_running(self) -> bool:
        """Check if Firefox is running."""
        try:
            return any(p.info['name'] == 'firefox.exe' for p in psutil.process_iter(['name']))
        except:
            return False
    
    def _get_db_path(self, profile_suffix: str) -> Path:
        """Get Firefox places.sqlite database path."""
        profiles_dir = Path(os.environ['APPDATA']) / 'Mozilla' / 'Firefox' / 'Profiles'
        
        if not profiles_dir.exists():
            raise FileNotFoundError("Firefox profiles directory not found")
        
        for profile in profiles_dir.iterdir():
            if profile.is_dir() and profile.name.endswith(profile_suffix):
                db_path = profile / 'places.sqlite'
                if db_path.exists():
                    self.logger.info(f"Using profile: {profile.name}")
                    return db_path
        
        raise FileNotFoundError(f"Profile '{profile_suffix}' not found")
    
    def _clean_database(self, db_path: Path, patterns: List[str]) -> int:
        """Clean database entries matching patterns."""
        total_deleted = 0
        
        with sqlite3.connect(str(db_path)) as conn:
            cursor = conn.cursor()
            
            for pattern in patterns:
                # Preview mode
                if self.dry_run or self.debug:
                    cursor.execute("SELECT url FROM moz_places WHERE url LIKE ?", (pattern,))
                    urls = cursor.fetchall()
                    if urls:
                        self.logger.info(f"{pattern}: {len(urls)} entries")
                        if self.debug:
                            for url in urls[:3]:  # Show first 3
                                self.logger.debug(f"  - {url[0]}")
                
                # Delete mode
                if not self.dry_run:
                    cursor.execute("DELETE FROM moz_places WHERE url LIKE ?", (pattern,))
                    deleted = cursor.rowcount
                    total_deleted += deleted
                    if deleted > 0:
                        self.logger.info(f"Deleted {deleted} from {pattern}")
            
            if not self.dry_run and total_deleted > 0:
                conn.commit()
                cursor.execute("VACUUM")
                self.logger.info("Database optimized")
        
        return total_deleted
    
    def run(self, profile_suffix: str = "default-release", patterns: Optional[List[str]] = None) -> None:
        """Run the cleaning process."""
        try:
            # Check Firefox
            if self._is_firefox_running():
                self.logger.warning("Firefox is running!")
                if not self.dry_run:
                    if input("Continue anyway? (y/N): ").lower() != 'y':
                        return
            
            # Get database and clean
            db_path = self._get_db_path(profile_suffix)
            use_patterns = patterns if patterns else self.patterns
            
            mode = "DRY RUN" if self.dry_run else "LIVE"
            self.logger.info(f"Mode: {mode}")
            
            deleted = self._clean_database(db_path, use_patterns)
            
            # Summary
            msg = f"Deleted {deleted} entries"
            if self.dry_run:
                msg += " (dry run)"
            self.logger.info(msg)
            
            # Send notification (suppress toast output)
            try:
                import io
                old_stdout = sys.stdout
                sys.stdout = io.StringIO()
                toast('Firefox History Cleaner', msg)
                sys.stdout = old_stdout
            except:
                sys.stdout = old_stdout
            
        except Exception as e:
            self.logger.error(f"Error: {e}")
            raise


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Clean Firefox history")
    parser.add_argument("--dry-run", action="store_true", help="Preview only")
    parser.add_argument("--debug", action="store_true", help="Debug mode")
    parser.add_argument("--profile", default="default-release", help="Profile suffix")
    parser.add_argument("--config", help="Config file path")
    parser.add_argument("--patterns", nargs="+", help="Custom patterns")
    
    args = parser.parse_args()
    
    cleaner = FirefoxHistoryCleaner(args.dry_run, args.debug, args.config)
    
    try:
        cleaner.run(args.profile, args.patterns)
    except KeyboardInterrupt:
        print("\nCancelled")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
