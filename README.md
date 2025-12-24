# Instagram Android Reels Scraper

Automates scrolling through Instagram Reels on a real Android device via USB, capturing video links for content research and analysis.

## Features

- Connects to Android device via USB using ADB
- Scrolls through Instagram Reels with human-like behavior
- Extracts reel URLs via share dialog
- Skips ads/sponsored content automatically
- Configurable watch time to simulate natural viewing
- Outputs collected links to JSON

## Prerequisites

1. **Android device** with USB debugging enabled
2. **ADB** installed on your computer
3. **Instagram app** installed and logged in on the device

### Installing ADB

```bash
# macOS
brew install android-platform-tools

# Ubuntu/Debian
sudo apt install adb

# Windows
# Download from https://developer.android.com/studio/releases/platform-tools
```

### Enabling USB Debugging

1. Go to Settings > About phone
2. Tap "Build number" 7 times to enable Developer options
3. Go to Settings > Developer options
4. Enable "USB debugging"
5. Connect your device via USB and accept the debugging authorization prompt

## Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/instagram-android-reels-scraper.git
cd instagram-android-reels-scraper

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Basic usage - scroll through 50 reels
python main.py

# Custom count
python main.py --count 100

# Adjust watch time (to look more human)
python main.py --min-watch 3 --max-watch 10

# Specify output file
python main.py --output my_reels.json

# Quiet mode (less output)
python main.py --quiet
```

## Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--count` | `-c` | 50 | Number of reels to scroll through |
| `--min-watch` | | 2.0 | Minimum watch time in seconds |
| `--max-watch` | | 8.0 | Maximum watch time in seconds |
| `--output` | `-o` | auto | Output file path (auto-generates with timestamp) |
| `--quiet` | `-q` | | Suppress verbose output |

## Output Format

Results are saved as JSON:

```json
{
  "session": "2025-12-23T10:30:00",
  "total_count": 45,
  "reels": [
    {
      "url": "https://www.instagram.com/reel/ABC123/",
      "timestamp": "2025-12-23T10:30:15",
      "index": 1
    }
  ]
}
```

## How It Works

1. Connects to your Android device via USB using `uiautomator2`
2. Opens Instagram and navigates to the Reels tab
3. For each reel:
   - Watches for a random duration (simulates human behavior)
   - Opens share dialog to extract the reel URL
   - Skips ads/sponsored content
   - Scrolls to the next reel
4. Saves all collected links to a JSON file

## Project Structure

```
instagram-android-reels-scraper/
├── main.py           # CLI entry point
├── scraper.py        # Core scraping logic
├── config.py         # Configuration settings
├── utils.py          # Utility functions
├── requirements.txt  # Python dependencies
└── README.md
```

## Troubleshooting

### Device not found

```bash
# Check if device is connected
adb devices

# If not listed, try restarting ADB
adb kill-server && adb start-server
```

- Ensure USB debugging is enabled
- Accept the debugging authorization prompt on your phone
- Try a different USB cable/port

### Instagram elements not found

- Make sure you're on the main Instagram screen (not in DMs, settings, etc.)
- Try manually navigating to Reels before running the script
- Instagram UI resource IDs may change with app updates

### Links not being captured

- Some reels may not expose links easily
- The script will skip reels where it can't extract links
- Check if share dialog is working manually

## Disclaimer

This tool is for educational and research purposes only. Use responsibly and in accordance with Instagram's Terms of Service. The author is not responsible for any misuse or account restrictions that may result from using this tool.

## License

MIT
