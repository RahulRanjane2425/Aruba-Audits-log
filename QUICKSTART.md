# QUICK START GUIDE

## Setup (One-Time Only)

### Option 1: Using PowerShell (Recommended)
```powershell
.\setup.ps1
```

### Option 2: Using Command Prompt
```cmd
setup.bat
```

This will:
- Create a Python virtual environment
- Install all dependencies (Playwright, deep-diff)
- Download and install Playwright browsers

**Time required:** 3-5 minutes (depends on internet speed)

---

## Run the Comparison

### Option 1: Using PowerShell (Recommended)
```powershell
.\run.ps1
```

### Option 2: Using Command Prompt
```cmd
run.bat
```

### Option 3: Manual (if scripts don't work)
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the script
python aruba_live_compare.py
```

**Expected duration:** 2-4 minutes

---

## What You'll See

The tool will:
1. Open both API documentation pages in headless Chrome
2. Extract the 200 response JSON from each
3. Compare them deeply
4. Display results including:
   - ✓ Added fields (new in v2.5.8)
   - ✓ Removed fields (deleted from v2.5.8)
   - ✓ Modified fields (changed values)
   - ✓ Summary statistics

---

## Example Output

```
======================================================================
ARUBA API DOCUMENTATION RESPONSE COMPARISON
======================================================================

Comparing versions:
  v2.5.7: https://developer.arubanetworks.com/central/v2.5.7/reference/apiget_audit_logs
  v2.5.8: https://developer.arubanetworks.com/central/reference/apiget_audit_logs

[STEP 1/3] Extracting v2.5.7 response...
✓ Page loaded successfully
✓ Found Responses section
✓ Found 200 response tab/button
✓ JSON extracted and parsed successfully

[STEP 2/3] Extracting v2.5.8 response...
✓ Page loaded successfully
✓ Found Responses section
✓ Found 200 response tab/button
✓ JSON extracted and parsed successfully

[STEP 3/3] Comparing responses...

======================================================================
COMPARISON REPORT
======================================================================

📌 ADDED FIELDS:
----------------------------------------------------------------------
  + newField
    Value: "some value"

📌 REMOVED FIELDS:
----------------------------------------------------------------------
  - deprecatedField
    Value: "old value"

📌 MODIFIED FIELDS:
----------------------------------------------------------------------
  ~ description
    Old: "Old description"
    New: "New description"

======================================================================
SUMMARY: 3 field(s) changed
  Added: 1
  Removed: 1
  Modified: 1
  Unchanged: 15
======================================================================
```

---

## Troubleshooting

### Problem: "Python is not installed"
- Install Python 3.8+ from https://www.python.org/
- Make sure to check "Add Python to PATH" during installation

### Problem: "Playwright browser not found"
Run manually:
```powershell
playwright install chromium
```

### Problem: The script gets stuck or times out
- Check your internet connection
- Wait a minute and try again (Aruba docs might be slow temporarily)
- Increase timeout values in `aruba_live_compare.py` (around line 75)

### Problem: "Failed to extract JSON"
- Open the URLs manually in a browser to verify they still work
- The Aruba website layout may have changed significantly
- Try reopening the URLs to see if they're accessible

---

## Project Files

```
audit_compare_project/
├── aruba_live_compare.py       ← Main script (fully functional)
├── requirements.txt             ← Python dependencies
├── config.ini                   ← Configuration options
├── README.md                    ← Full documentation
├── QUICKSTART.md                ← This file
├── setup.ps1                    ← Setup script (PowerShell)
├── setup.bat                    ← Setup script (Command Prompt)
├── run.ps1                      ← Run script (PowerShell)
└── run.bat                      ← Run script (Command Prompt)
```

---

## Key Features

✅ **Fully Automated** - No manual steps required after setup  
✅ **Robust** - Multiple fallback strategies for finding JSON  
✅ **Production-Ready** - Comprehensive error handling  
✅ **Fast** - Runs in 2-4 minutes  
✅ **Clean Output** - Well-formatted comparison reports  
✅ **Deep Comparison** - Finds nested object differences  

---

## What the Script Does

1. **Opens Pages** - Uses Playwright to load JavaScript-heavy documentation pages
2. **Waits for Load** - Applies multiple wait strategies (networkidle, scroll, delay)
3. **Finds Responses** - Locates the API response section
4. **Extracts JSON** - Intelligently extracts the 200 response JSON
5. **Validates** - Ensures extracted data is valid and expected format
6. **Compares** - Deep comparison identifying all field changes
7. **Reports** - Formats results for easy reading

---

## Questions?

Check `README.md` for:
- Detailed feature descriptions
- Customization options
- Understanding the comparison logic
- Dependency information

Stuck? Run the script to see detailed error messages that may help diagnose issues.

---

**Version:** 1.0  
**Last Updated:** February 27, 2026  
**Status:** Production Ready ✓
