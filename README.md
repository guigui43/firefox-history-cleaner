# Firefox History Cleaner

A Python utility to clean specific website entries from Firefox browser history on Windows.

## Features

- **Dry-run mode**: Preview what would be deleted without actually deleting anything
- **Debug mode**: Detailed logging for troubleshooting
- **Configuration file support**: Easy management of URL patterns to clean
- **Command-line interface**: Flexible options for different use cases
- **Safety checks**: Warns when Firefox is running
- **Desktop notifications**: Notifies when cleaning is complete
- **Database optimization**: Vacuums the database after cleaning

## Requirements

- Python 3.6+
- Required packages:
  ```
  pip install -r src/requirements.txt
  ```

## Usage

### Basic Usage

```bash
# Clean history using default patterns
python src/firefox_history_cleaner.py

# Preview what would be deleted (dry-run)
python src/firefox_history_cleaner.py --dry-run

# Enable debug logging
python src/firefox_history_cleaner.py --debug
```

### Advanced Usage

```bash
# Use custom Firefox profile
python src/firefox_history_cleaner.py --profile "custom-profile"

# Use custom configuration file
python src/firefox_history_cleaner.py --config "custom_patterns.txt"

# Specify custom patterns directly
python src/firefox_history_cleaner.py --patterns "%example.com%" "%test.org%"

# Combine options
python src/firefox_history_cleaner.py --dry-run --debug --config "my_config.txt"
```

### Using the Batch Files

#### `run_cleaner.bat` - Manual Launch
Interactive menu with 4 options:
1. **Dry run**: Preview without deletion
2. **Clean history**: Real cleaning
3. **Debug mode**: Dry run with detailed logs
4. **Exit**: Quit

Simply double-click `run_cleaner.bat` to start the interactive menu.

#### `run_cleaner_scheduled.bat` - Scheduled Task
- Silent execution without logs
- Windows notification only
- Perfect for Task Scheduler

## Scheduled Task Setup

### GUI Method

1. Open Task Scheduler: `Win+R` → `taskschd.msc`
2. "Create Task..."
3. **General**: Name = "Firefox History Cleaner"
4. **Triggers**: New → 
   - For **startup**: Begin the task = "At startup"
   - For **logon**: Begin the task = "At log on"
   - For **scheduled time**: Begin the task = "On a schedule" (choose Daily/Weekly)
5. **Actions**: New → Program = `C:\Src\Github\firefox-history-cleaner\run_cleaner_scheduled.bat`
6. **Conditions**: Uncheck "Start the task only if the computer is on AC power"
7. OK

### Recommendations

✅ Test first with `run_cleaner.bat` in dry-run mode  
✅ Verify that notifications work  
✅ Schedule at windows startup or user logon for regular cleaning
✅ For startup/logon triggers, ensure Firefox isn't set to auto-start  
✅ Backup your Firefox profile regularly  

## Configuration File

The script looks for a `websites_to_clean.txt` file in the same directory as the script. You can also specify a custom configuration file using the `--config` option.

**To get started:**
1. Copy `websites_to_clean.sample.txt` to `websites_to_clean.txt`
2. Edit `websites_to_clean.txt` with your desired URL patterns
3. Run the script (it will automatically use this file)

### Config File Format

```
# Comments start with #
# Use % as wildcard characters for SQL LIKE patterns

# Social media
%facebook.com%
%twitter.com%

# Shopping sites
%amazon.fr%
%ebay.com%
```

### Pattern Examples

- `%example.com%` - Matches any URL containing "example.com"
- `%subdomain.example.com%` - Matches specific subdomain
- `%/specific/path%` - Matches URLs with specific path

## Command Line Options

| Option | Description |
|--------|-------------|
| `--dry-run` | Preview what would be deleted without actually deleting |
| `--debug` | Enable debug logging |
| `--profile SUFFIX` | Firefox profile directory suffix (default: "default-release") |
| `--config PATH` | Path to custom configuration file |
| `--patterns PATTERN...` | Custom URL patterns (overrides config file) |

## Safety Features

1. **Firefox Detection**: Warns if Firefox is running and asks for confirmation
2. **Dry-run Mode**: Test patterns without making changes
3. **Backup Recommendation**: Always backup your Firefox profile before running
4. **Error Handling**: Graceful error handling with informative messages

## How It Works

1. Checks if Firefox is currently running
2. Locates the Firefox profile directory
3. Connects to the `places.sqlite` database
4. Removes entries matching the specified URL patterns
5. Optimizes the database with VACUUM
6. Sends a desktop notification with results

### Debug Mode

Use `--debug` to see detailed information:
- Which patterns are being processed
- How many URLs match each pattern
- Database operations being performed
