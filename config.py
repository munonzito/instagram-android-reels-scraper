from dataclasses import dataclass, field
from datetime import datetime
import os


@dataclass
class ScraperConfig:
    # Number of reels to scroll through
    scroll_count: int = 50
    
    # Human-like delay range (seconds) - time to "watch" each reel
    min_watch_time: float = 2.0
    max_watch_time: float = 8.0
    
    # Swipe duration range (seconds) - how fast to scroll
    min_swipe_duration: float = 0.3
    max_swipe_duration: float = 0.6
    
    # Output file path (relative to script directory or absolute)
    output_dir: str = field(default_factory=lambda: os.path.dirname(os.path.abspath(__file__)))
    output_filename: str = field(default_factory=lambda: f"reels_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    
    # Instagram package name
    instagram_package: str = "com.instagram.android"
    
    # Timeout for waiting for elements (seconds)
    element_timeout: float = 10.0
    
    # Whether to print verbose logs
    verbose: bool = True
    
    @property
    def output_path(self) -> str:
        return os.path.join(self.output_dir, self.output_filename)


# Default configuration
DEFAULT_CONFIG = ScraperConfig()
