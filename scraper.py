import random
import time
from datetime import datetime
from typing import Optional

import uiautomator2 as u2

from config import ScraperConfig, DEFAULT_CONFIG
from utils import log, get_clipboard_content


class InstagramReelsScraper:
    def __init__(self, device: u2.Device, config: Optional[ScraperConfig] = None):
        self.device = device
        self.config = config or DEFAULT_CONFIG
        self.collected_reels: list = []
        self.session_start = datetime.now()
    
    def navigate_to_reels(self) -> bool:
        """Navigate to the Reels tab in Instagram."""
        log("Navigating to Reels tab...", self.config.verbose)
        
        # Try to find and click the Reels tab by resource ID
        reels_tab = self.device(resourceId="com.instagram.android:id/clips_tab")
        if reels_tab.exists(timeout=5):
            reels_tab.click()
            time.sleep(2)
            log("Clicked Reels tab", self.config.verbose)
            return True
        
        # Alternative: Try finding by description
        reels_tab = self.device(description="Reels")
        if reels_tab.exists(timeout=3):
            reels_tab.click()
            time.sleep(2)
            log("Clicked Reels tab (by description)", self.config.verbose)
            return True
        
        # Alternative: Try clicking the Reels icon in bottom nav (usually 2nd or middle icon)
        # Get screen dimensions for coordinate-based tap as fallback
        width, height = self.device.window_size()
        
        # Try tapping the approximate location of Reels tab (middle-ish of bottom nav)
        reels_x = int(width * 0.5)  # Center horizontally
        reels_y = int(height * 0.95)  # Bottom of screen
        
        log(f"Trying coordinate tap at ({reels_x}, {reels_y})", self.config.verbose)
        self.device.click(reels_x, reels_y)
        time.sleep(2)
        
        return True
    
    def scroll_to_next_reel(self) -> None:
        """Perform a human-like swipe to scroll to the next reel."""
        duration = random.uniform(
            self.config.min_swipe_duration,
            self.config.max_swipe_duration
        )
        
        # Use swipe_ext for more natural scrolling
        self.device.swipe_ext("up", scale=0.8, duration=duration)
    
    def wait_human_like(self) -> float:
        """Wait for a random duration to simulate watching the reel."""
        wait_time = random.uniform(
            self.config.min_watch_time,
            self.config.max_watch_time
        )
        time.sleep(wait_time)
        return wait_time
    
    def is_ad(self) -> bool:
        """Check if the current reel is an ad/sponsored content."""
        # Check for "Publicidad" text
        if self.device(text="Publicidad").exists(timeout=0.5):
            return True
        # Check for "patrocinado" in description
        if self.device(descriptionContains="patrocinado").exists(timeout=0.5):
            return True
        # Check for "Sponsored" (English)
        if self.device(text="Sponsored").exists(timeout=0.5):
            return True
        return False
    
    def extract_reel_link_via_share(self) -> Optional[str]:
        """Extract the current reel's link using the share dialog."""
        try:
            # Wait a moment for UI to stabilize after scroll
            time.sleep(0.5)
            
            # Skip ads
            if self.is_ad():
                log("Skipping ad", self.config.verbose)
                return None
            
            # Find and click the share button - try multiple selectors
            share_btn = self.device(resourceId="com.instagram.android:id/direct_share_button")
            if not share_btn.exists(timeout=3):
                share_btn = self.device(description="Compartir")
            if not share_btn.exists(timeout=2):
                share_btn = self.device(descriptionContains="Compartir")
            
            if not share_btn.exists(timeout=2):
                log("Share button not found", self.config.verbose)
                return None
            
            share_btn.click()
            time.sleep(1.5)
            
            # Click "Compartir" to open the share link dialog (not "Copiar enlace")
            compartir_btn = self.device(text="Compartir")
            if not compartir_btn.exists(timeout=2):
                compartir_btn = self.device(text="Share")
            
            if compartir_btn.exists(timeout=2):
                compartir_btn.click()
                time.sleep(1.5)
                
                # Read the link directly from the share dialog UI
                link_elem = self.device(resourceId="android:id/content_preview_text")
                if link_elem.exists(timeout=2):
                    link = link_elem.get_text()
                    
                    # Close share dialog by swiping down
                    width, height = self.device.window_size()
                    self.device.swipe(width/2, height/2, width/2, height - 100, duration=0.3)
                    time.sleep(0.5)
                    
                    if link and "instagram.com" in link:
                        return link
                else:
                    log("Link preview element not found", self.config.verbose)
                    # Try to close by swiping down
                    width, height = self.device.window_size()
                    self.device.swipe(width/2, height/2, width/2, height - 100, duration=0.3)
                    time.sleep(0.5)
            else:
                # Close share sheet by swiping down
                width, height = self.device.window_size()
                self.device.swipe(width/2, height/2, width/2, height - 100, duration=0.3)
                time.sleep(0.5)
                log("Compartir button not found in share sheet", self.config.verbose)
            
            return None
            
        except Exception as e:
            log(f"Error extracting link: {e}", self.config.verbose)
            # Try to close any open dialogs by swiping down
            try:
                width, height = self.device.window_size()
                self.device.swipe(width/2, height/2, width/2, height - 100, duration=0.3)
                time.sleep(0.3)
            except:
                pass
            return None
    
    def extract_reel_link_via_menu(self) -> Optional[str]:
        """Extract the current reel's link using the three-dot menu."""
        try:
            # Find the more options menu (three dots)
            more_btn = self.device(resourceId="com.instagram.android:id/overflow_icon")
            if not more_btn.exists(timeout=2):
                more_btn = self.device(description="More options")
            
            if not more_btn.exists(timeout=2):
                return None
            
            more_btn.click()
            time.sleep(1)
            
            # Look for "Copy Link" or "Link" option
            copy_link = self.device(textContains="Link")
            if copy_link.exists(timeout=2):
                copy_link.click()
                time.sleep(0.5)
                
                link = get_clipboard_content(self.device)
                
                # Close menu
                self.device.press("back")
                time.sleep(0.5)
                
                if link and "instagram.com" in link:
                    return link
            else:
                self.device.press("back")
                time.sleep(0.5)
            
            return None
            
        except Exception as e:
            log(f"Error extracting link via menu: {e}", self.config.verbose)
            self.device.press("back")
            time.sleep(0.5)
            return None
    
    def extract_current_reel_link(self) -> Optional[str]:
        """Try multiple methods to extract the current reel's link."""
        # Try share button method first
        link = self.extract_reel_link_via_share()
        if link:
            return link
        
        # Fallback to menu method
        link = self.extract_reel_link_via_menu()
        if link:
            return link
        
        return None
    
    def run(self) -> list:
        """Run the scraper for the configured number of scrolls."""
        log(f"Starting scraper session - will scroll through {self.config.scroll_count} reels", self.config.verbose)
        log(f"Watch time range: {self.config.min_watch_time}-{self.config.max_watch_time} seconds", self.config.verbose)
        
        for i in range(self.config.scroll_count):
            log(f"Processing reel {i + 1}/{self.config.scroll_count}", self.config.verbose)
            
            # Watch the reel for a bit first (human behavior)
            watch_time = self.wait_human_like()
            log(f"  Watched for {watch_time:.1f}s", self.config.verbose)
            
            # Try to extract the link
            link = self.extract_current_reel_link()
            
            if link:
                # Check for duplicates
                existing_urls = [r["url"] for r in self.collected_reels]
                if link not in existing_urls:
                    reel_data = {
                        "url": link,
                        "timestamp": datetime.now().isoformat(),
                        "index": i + 1
                    }
                    self.collected_reels.append(reel_data)
                    log(f"  Captured: {link}", self.config.verbose)
                else:
                    log(f"  Duplicate, skipping", self.config.verbose)
            else:
                log(f"  Could not extract link", self.config.verbose)
            
            # Scroll to next reel (unless it's the last one)
            if i < self.config.scroll_count - 1:
                self.scroll_to_next_reel()
                time.sleep(1.5)  # Wait for next reel to load
        
        log(f"Session complete. Collected {len(self.collected_reels)} unique reels.", self.config.verbose)
        return self.collected_reels
