# Aruba API Documentation Response Comparison Tool

A fully automated Python tool that compares 200 response JSON between two versions of Aruba API documentation using Playwright for dynamic page rendering.

## Features

✅ **Automated Web Scraping** - Uses Playwright to handle dynamic content loading
✅ **Robust JSON Extraction** - Multiple extraction strategies to find the 200 response JSON
✅ **Deep Comparison** - Identifies added, removed, and modified fields  
✅ **Production-Ready** - Comprehensive error handling, timeouts, logging
✅ **Clean Output** - Formatted comparison reports with detailed breakdowns

## Prerequisites

- Python 3.8 or higher
- Windows/macOS/Linux

## Installation

### 1. Set Up Virtual Environment (Recommended)

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Install Playwright Browsers

```powershell
playwright install chromium
```

## Usage

### Run the Comparison

```powershell
python aruba_live_compare.py
```

### Expected Output

The script will:
1. Extract the 200 response JSON from v2.5.7
2. Extract the 200 response JSON from v2.5.8
3. Compare both responses
4. Display a detailed report showing:
   - **Added fields** (new in v2.5.8)
   - **Removed fields** (no longer in v2.5.8)
   - **Modified fields** (values changed)
   - **Summary statistics**

Example output:
```
======================================================================
ARUBA API DOCUMENTATION RESPONSE COMPARISON
======================================================================

Comparing versions:
  v2.5.7: https://developer.arubanetworks.com/central/v2.5.7/reference/apiget_audit_logs
  v2.5.8: https://developer.arubanetworks.com/central/reference/apiget_audit_logs

[STEP 1/3] Extracting v2.5.7 response...
...
[STEP 2/3] Extracting v2.5.8 response...
...
[STEP 3/3] Comparing responses...

======================================================================
COMPARISON REPORT
======================================================================

✓ No changes detected between versions.

======================================================================
```

## How It Works

### 1. Page Loading
- Opens the Aruba API documentation page in Playwright
- Waits for network to be idle (`networkidle` strategy)
- Scrolls to load any lazy-loaded content
- Applies a 2-second additional wait for dynamic rendering

### 2. JSON Extraction
Uses multiple strategies to locate and extract the 200 response:
- Searches for "Responses" section heading
- Attempts to click the 200 status code button
- Scans all `<pre>` and `<code>` blocks for valid JSON
- Validates that JSON matches audit log response structure
- Falls back to page text parsing if needed

### 3. Validation
Before returning extracted JSON, the tool verifies:
- Valid JSON syntax
- Expected audit log fields (status, count, total, etc.)
- Proper structure with data arrays/objects

### 4. Comparison
Deep comparison that:
- Identifies top-level field differences
- Recursively compares nested objects
- Tracks field value changes
- Maintains unchanged fields for reference

## Project Structure

```
audit_compare_project/
├── aruba_live_compare.py      # Main script
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── venv/                       # Virtual environment (created during setup)
```

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `playwright` | 1.40.0 | Dynamic page rendering and automation |
| `deep-diff` | 6.1.1 | Deep JSON comparison (optional utility) |

Note: The main comparison logic is built-in; `deep-diff` is imported but the custom deep comparison functions are the primary comparison mechanism.

## Error Handling

The tool gracefully handles:
- **Page Load Timeouts** - Waits up to 120 seconds, then reports failure
- **Missing Elements** - Uses fallback strategies to find JSON
- **Invalid JSON** - Validates parsed JSON structure
- **Network Issues** - Applies `networkidle` wait strategy
- **Dynamic Content** - Scrolling and additional wait times

## Timeouts

- **Page Load**: 120 seconds (2 minutes)
- **Element Wait**: 60 seconds default
- **Extra Wait**: 2 seconds after scroll for rendering

Adjust these in the code if needed based on your network conditions.

## Troubleshooting

### Issue: "Failed to extract JSON"

**Solution:** The website layout may have changed. The code uses multiple fallback strategies, but you may need to:
1. Open the page manually to verify the response JSON is visible
2. Check if Aruba moved the Responses section
3. Increase wait times in the code

### Issue: Timeout while loading

**Solution:** 
- Check your internet connection
- The Aruba documentation site may be slow; try running again
- Increase timeout values in `extract_200_json()` function

### Issue: Playwright browser won't install

**Solution:**
```powershell
# In PowerShell, run with Administrator privileges, then:
playwright install chromium
```

### Issue: "NetworkError" or SSL errors

**Solution:** The Aruba documentation uses HTTPS. If you have corporate firewall issues:
- Try running from a different network
- Check corporate proxy settings
- Ensure Python can reach the internet

## Customization

To modify the script for different APIs:

1. **Change URLs:**
   ```python
   url_v257 = "your-api-url-v1"
   url_v258 = "your-api-url-v2"
   ```

2. **Adjust JSON Validation:**
   Modify `is_audit_log_json()` to match your API response structure

3. **Change Wait Strategy:**
   Modify the `wait_until` parameter in `page.goto()`:
   - `"load"` - Wait for page load event
   - `"domcontentloaded"` - Wait for DOMContentLoaded
   - `"networkidle"` - Wait for network to settle (recommended)

## Performance

Expected runtime: **2-4 minutes** (depends on internet speed and site responsiveness)

## License

Created for API documentation comparison and testing.

## Support

For issues:
1. Check the Troubleshooting section above
2. Verify your Python version: `python --version`
3. Verify Playwright installation: `playwright install chromium`
4. Run with verbose output to see what's happening

---

**Created**: February 2026  
**Last Updated**: February 27, 2026
