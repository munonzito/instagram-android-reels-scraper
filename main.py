#!/usr/bin/env python3
"""
Instagram Reels Scraper

Automates scrolling through Instagram Reels on a real Android device via USB,
capturing video links for content research.

Prerequisites:
1. Android device with USB debugging enabled
2. ADB installed on computer (brew install android-platform-tools on macOS)
3. Device connected via USB and authorized
4. Python dependencies installed: pip install -r requirements.txt

Usage:
    python main.py [options]

Options:
    --count N       Number of reels to scroll through (default: 50)
    --min-watch N   Minimum watch time in seconds (default: 2)
    --max-watch N   Maximum watch time in seconds (default: 8)
    --output PATH   Output file path (default: auto-generated with timestamp)
    --quiet         Suppress verbose output
"""

import argparse
import sys
import time
from datetime import datetime

from config import ScraperConfig
from utils import get_connected_device, ensure_instagram_open, save_reels_to_json, log
from scraper import InstagramReelsScraper


def parse_args():
    parser = argparse.ArgumentParser(
        description="Scrape Instagram Reels links from a real Android device"
    )
    parser.add_argument(
        "--count", "-c",
        type=int,
        default=50,
        help="Number of reels to scroll through (default: 50)"
    )
    parser.add_argument(
        "--min-watch",
        type=float,
        default=2.0,
        help="Minimum watch time in seconds (default: 2)"
    )
    parser.add_argument(
        "--max-watch",
        type=float,
        default=8.0,
        help="Maximum watch time in seconds (default: 8)"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Output file path (default: auto-generated with timestamp)"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress verbose output"
    )
    return parser.parse_args()


def main():
    args = parse_args()
    
    # Build configuration
    config = ScraperConfig(
        scroll_count=args.count,
        min_watch_time=args.min_watch,
        max_watch_time=args.max_watch,
        verbose=not args.quiet
    )
    
    if args.output:
        config.output_filename = args.output
    
    log("Instagram Reels Scraper", config.verbose)
    log("=" * 40, config.verbose)
    
    try:
        # Connect to device
        log("Connecting to Android device...", config.verbose)
        device = get_connected_device()
        
        # Ensure Instagram is open
        log("Opening Instagram...", config.verbose)
        ensure_instagram_open(device, config.instagram_package)
        
        # Create scraper and navigate to Reels
        scraper = InstagramReelsScraper(device, config)
        
        log("Navigating to Reels...", config.verbose)
        if not scraper.navigate_to_reels():
            log("Failed to navigate to Reels tab", config.verbose)
            sys.exit(1)
        
        time.sleep(2)
        
        # Run the scraper
        log("Starting to scroll through Reels...", config.verbose)
        log("Press Ctrl+C to stop early and save collected reels", config.verbose)
        log("", config.verbose)
        
        try:
            reels = scraper.run()
        except KeyboardInterrupt:
            log("\nStopping early...", config.verbose)
            reels = scraper.collected_reels
        
        # Save results
        if reels:
            save_reels_to_json(reels, config.output_path, scraper.session_start)
            log(f"\nSuccess! Collected {len(reels)} reel links.", config.verbose)
            log(f"Output saved to: {config.output_path}", config.verbose)
        else:
            log("\nNo reels were collected.", config.verbose)
        
    except ConnectionError as e:
        log(f"Connection error: {e}", True)
        sys.exit(1)
    except Exception as e:
        log(f"Error: {e}", True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
