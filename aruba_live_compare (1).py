"""
Aruba API Documentation Response Comparison Tool

Compares 200 response JSON between two versions of Aruba API documentation.
Uses Playwright for dynamic page rendering and robust extraction.
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import json
import time
import sys
import re
from typing import Optional, Dict, Any, List, Tuple


# ============================================================================
# CORE EXTRACTION LOGIC
# ============================================================================

def extract_200_json(url: str, verbose: bool = True, debug: bool = True) -> Optional[Dict[str, Any]]:
    """
    Extract the 200 response JSON from an Aruba API documentation page.
    
    Args:
        url: The full URL of the API documentation page
        verbose: Whether to print progress messages
        debug: Whether to print debug information and save screenshots
        
    Returns:
        Parsed JSON dictionary or None if extraction fails
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_default_timeout(180000)  # 3 minutes default timeout
        
        try:
            if verbose:
                print(f"\n{'='*70}")
                print(f"Opening: {url}")
                print('='*70)
            
            # Navigate to the page with extended timeout
            if verbose:
                print("Waiting for page to load (this may take a moment)...")
            page.goto(url, wait_until="load", timeout=180000)
            
            if verbose:
                print("[OK] Page loaded successfully")
            
            # Wait for the page to be fully rendered
            time.sleep(3)
            
            # Scroll down to ensure all dynamic content loads
            if verbose:
                print("Scrolling to load dynamic content...")
            
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(3)
            
            # Additional scroll to trigger any lazy loading
            page.evaluate("window.scrollTo(0, 0)")
            time.sleep(1)
            page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
            time.sleep(2)
            
            # Build robust selector for Responses section
            # First, try to find any heading containing "Responses"
            responses_heading = page.locator(
                "//h2[contains(text(), 'Responses')] | "
                "//h3[contains(text(), 'Responses')] | "
                "//h4[contains(text(), 'Responses')] | "
                "//div[contains(text(), 'Responses')]"
            ).first
            
            if responses_heading.count() > 0:
                if verbose:
                    print("[OK] Found Responses section")
                # Scroll to it
                responses_heading.scroll_into_view_if_needed()
                time.sleep(1.5)
            else:
                if verbose:
                    print("[WARN] Could not locate explicit Responses heading")
            
            # Look for status code 200 button/tab
            status_200_button = find_status_code_button(page, "200")
            
            if status_200_button:
                if verbose:
                    print("[OK] Found 200 response tab/button")
                
                try:
                    # Click it to expand if needed
                    status_200_button.click()
                    time.sleep(2)
                except Exception as e:
                    if debug:
                        print(f"  ℹ Could not click 200 button: {e}")
            else:
                if verbose:
                    print("[WARN] Could not find 200 button, searching for JSON...")
            
            # Extract JSON from code blocks
            json_text = extract_json_from_page(page, verbose, debug)
            
            if json_text:
                try:
                    parsed_json = json.loads(json_text)
                    if verbose:
                        print("[OK] JSON extracted and parsed successfully")
                    return parsed_json
                except json.JSONDecodeError as e:
                    if verbose:
                        print(f"[ERROR] Failed to parse JSON: {e}")
                    if debug:
                        print(f"  Extracted text (first 200 chars): {json_text[:200]}")
                    return None
            else:
                if verbose:
                    print("[ERROR] Could not extract JSON from page")
                if debug:
                    print_debug_info(page)
                return None
                
        except PlaywrightTimeoutError:
            print(f"[ERROR] Timeout while loading {url}")
            return None
        except Exception as e:
            print(f"[ERROR] Error extracting from {url}: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            browser.close()


def clean_json_text(text: str) -> str:
    """
    Clean JSON text by removing line numbers and extra formatting.
    
    Args:
        text: Raw extracted text that may contain line numbers
        
    Returns:
        Cleaned JSON string
    """
    # Robust cleaning to remove numbered lines and numeric prefixes used in the
    # rendered documentation (e.g. lines like "1", "2", or "1 {\n  \"total\": ...").
    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        # Skip lines that contain only a line number
        if re.match(r'^\s*\d+\s*$', line):
            continue

        # Remove common numeric prefixes like "1 ", "1.", "1)" at start of line
        line = re.sub(r'^\s*\d+[\.)]?\s*', '', line)

        cleaned_lines.append(line)

    cleaned = '\n'.join(cleaned_lines)

    # Normalize repeated blank lines
    cleaned = re.sub(r'(?m)\n{2,}', '\n', cleaned)
    return cleaned


def extract_json_from_text(text: str) -> Optional[str]:
    """Extract the first balanced JSON object from a block of text.

    Scans for the first '{' and finds the matching '}' taking nested braces
    into account. Returns the JSON substring or None.
    """
    if not text or '{' not in text:
        return None

    start = text.find('{')
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_string:
            if escape:
                escape = False
            elif ch == '\\':
                escape = True
            elif ch == '"':
                in_string = False
            continue
        else:
            if ch == '"':
                in_string = True
                continue
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    candidate = text[start:i+1].strip()
                    return candidate

    return None


def find_status_code_button(page, code: str) -> Optional[Any]:
    """
    Find a button or tab containing a specific HTTP status code.
    
    Args:
        page: Playwright page object
        code: HTTP status code as string (e.g., "200")
        
    Returns:
        Locator object or None
    """
    selectors = [
        f"//button[contains(text(), '{code}')]",
        f"//div[contains(text(), '{code}')] [role='tab']",
        f"//span[contains(text(), '{code}')]",
        f"//button//span[contains(text(), '{code}')]",
        f"//div[contains(@class, 'response') and contains(text(), '{code}')]",
    ]
    
    for selector in selectors:
        try:
            element = page.locator(selector).first
            if element.is_visible():
                return element
        except Exception:
            continue
    
    return None


def extract_json_from_page(page, verbose: bool = False, debug: bool = False) -> Optional[str]:
    """
    Extract JSON from code blocks on the page.
    Looks for pre/code blocks containing valid JSON that matches audit log structure.
    Uses multiple aggressive strategies.
    
    Args:
        page: Playwright page object
        verbose: Whether to print debug info
        debug: Whether to print detailed debug info
        
    Returns:
        JSON string or None
    """
    if debug:
        print("  [DEBUG] Starting JSON extraction with aggressive strategies...")
    
    # Strategy 1: Direct pre/code blocks
    selectors = [
        "pre",
        "code",
        "[class*='code']",
        "[class*='json']",
        "[class*='response']",
        "pre code",
        "[class*='example']",
        "[class*='schema']"
    ]
    
    for selector in selectors:
        if debug:
            print(f"  [DEBUG] Trying selector: {selector}")
        try:
            elements = page.locator(selector).all()
            
            if debug:
                print(f"    Found {len(elements)} elements")
            
            for i, element in enumerate(elements):
                try:
                    text = element.inner_text().strip()
                    
                    if debug and text:
                        preview = text[:80].replace('\n', ' ')
                        print(f"    Element {i}: {preview}...")
                    
                    if not text:
                        continue
                    
                    # Always try extracting balanced JSON first (handles "1 { 2 ..." format)
                    json_candidate = extract_json_from_text(text)
                    if json_candidate:
                        try:
                            parsed = json.loads(json_candidate)
                            if is_audit_log_json(parsed):
                                if verbose:
                                    print(f"  Found valid JSON (extracted) in <{selector}> tag")
                                return json_candidate
                        except json.JSONDecodeError:
                            pass
                    
                    # Try raw parse if text looks complete
                    if text.startswith('{') and text.endswith('}'):
                        try:
                            parsed = json.loads(text)
                            if is_audit_log_json(parsed):
                                if verbose:
                                    print(f"  Found valid JSON in <{selector}> tag")
                                return text
                        except json.JSONDecodeError:
                            pass
                    
                    # Try cleaning numeric line numbers and extracting
                    cleaned_text = clean_json_text(text)
                    if cleaned_text != text:  # Only try if cleaning made a difference
                        json_candidate = extract_json_from_text(cleaned_text)
                        if json_candidate:
                            try:
                                parsed = json.loads(json_candidate)
                                if is_audit_log_json(parsed):
                                    if verbose:
                                        print(f"  Found valid JSON (cleaned+extracted) in <{selector}> tag")
                                    return json_candidate
                            except json.JSONDecodeError:
                                pass
                    
                except Exception as e:
                    if debug:
                        print(f"    Error reading element: {e}")
                    continue
                    
        except Exception as e:
            if debug:
                print(f"  [DEBUG] Error with selector {selector}: {e}")
            continue
    
    # Strategy 2: Search all divs with code or JSON classes
    if debug:
        print("  [DEBUG] Strategy 2: Searching divs with code/json content...")
    try:
        divs = page.locator("div").all()
        
        if debug:
            print(f"    Found {len(divs)} divs")
        
        for div in divs:
            try:
                text = div.inner_text().strip()
                if text.startswith('{') and text.endswith('}') and len(text) > 50:
                    try:
                        parsed = json.loads(text)
                        if is_audit_log_json(parsed):
                            if verbose:
                                print("  Found valid JSON in div element")
                            return text
                    except json.JSONDecodeError:
                        continue
            except Exception:
                continue
    except Exception as e:
        if debug:
            print(f"  [DEBUG] Error in div search: {e}")
    
    # Strategy 3: Extract from page HTML directly
    if debug:
        print("  [DEBUG] Strategy 3: Extracting from page HTML...")
    try:
        html = page.content()
        
        # Look for JSON objects in the HTML
        json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        matches = re.findall(json_pattern, html)
        
        if debug:
            print(f"    Found {len(matches)} potential JSON objects in HTML")
        
        for match in matches:
            try:
                # Clean up the match
                cleaned = match.strip()
                if len(cleaned) > 100:  # Likely candidate
                    parsed = json.loads(cleaned)
                    if is_audit_log_json(parsed):
                        if verbose:
                            print("  Found valid JSON in HTML content")
                        return cleaned
            except (json.JSONDecodeError, Exception):
                continue
    except Exception as e:
        if debug:
            print(f"  [DEBUG] Error in HTML extraction: {e}")
    
    # Strategy 4: Extract all text and look for JSON pattern
    if debug:
        print("  [DEBUG] Strategy 4: Extracting from page text...")
    try:
        # Use evaluate to get text content properly
        page_text = page.evaluate("document.body.innerText")
        
        # Find JSON-like patterns
        json_start = page_text.find('{')
        json_end = page_text.rfind('}')
        
        if json_start != -1 and json_end != -1 and json_end > json_start:
            potential_json = page_text[json_start:json_end+1]
            try:
                parsed = json.loads(potential_json)
                if is_audit_log_json(parsed):
                    if verbose:
                        print("  Found JSON from page text fallback")
                    return potential_json
            except json.JSONDecodeError:
                if debug:
                    print(f"    Failed to parse text-based JSON (raw preview): {potential_json[:200]}")
                # Try cleaning numeric line prefixes and re-parse
                try:
                    cleaned_potential = clean_json_text(potential_json)
                    if debug:
                        print(f"    Trying cleaned text preview: {cleaned_potential[:200]}")
                    parsed = json.loads(cleaned_potential)
                    if is_audit_log_json(parsed):
                        if verbose:
                            print("  Found JSON from page text fallback (cleaned)")
                        return cleaned_potential
                except json.JSONDecodeError:
                    if debug:
                        print("    Cleaned text still failed to parse as JSON")
                except Exception as e:
                    if debug:
                        print(f"    Error while trying cleaned parse: {e}")
                pass
    except Exception as e:
        if debug:
            print(f"  [DEBUG] Error in text extraction: {e}")
    
    if debug:
        print("  [DEBUG] No valid JSON found with any strategy!")
    
    return None


def is_audit_log_json(obj: Any) -> bool:
    """
    Validate that a parsed JSON object looks like an audit log response.
    
    Args:
        obj: Parsed JSON object to validate
        
    Returns:
        True if it looks like an audit log response
    """
    if not isinstance(obj, dict):
        return False
    
    # Check for common audit log response fields
    expected_fields = ['status', 'count', 'total', 'code']
    has_expected = any(field in obj for field in expected_fields)
    
    # Or check for data/logs array
    has_data_array = 'data' in obj or 'logs' in obj or 'results' in obj
    
    # Or just any dict with at least some keys (more lenient)
    has_keys = len(obj) > 0
    
    return has_expected or has_data_array or has_keys


def print_debug_info(page) -> None:
    """
    Print debug information about the page content.
    
    Args:
        page: Playwright page object
    """
    print("\n" + "="*70)
    print("DEBUG INFORMATION")
    print("="*70)
    
    try:
        # Find all code blocks
        print("\n[Code Blocks Found]")
        code_blocks = page.locator("code, pre").all()
        print(f"Total code/pre blocks: {len(code_blocks)}")
        
        for i, block in enumerate(code_blocks[:5]):  # Show first 5
            try:
                text = block.inner_text().strip()
                preview = text[:150].replace('\n', ' ')
                print(f"  Block {i+1}: {preview}...")
            except Exception as e:
                print(f"  Block {i+1}: Error reading - {e}")
        
        # Find all sections
        print("\n[Page Sections]")
        h2s = page.locator("h2").all()
        print(f"H2 headings found: {len(h2s)}")
        for h2 in h2s[:10]:
            try:
                text = h2.inner_text()
                print(f"  - {text}")
            except Exception:
                pass
        
        h3s = page.locator("h3").all()
        print(f"H3 headings found: {len(h3s)}")
        for h3 in h3s[:10]:
            try:
                text = h3.inner_text()
                print(f"  - {text}")
            except Exception:
                pass
        
        # Find all buttons
        print("\n[Buttons Found]")
        buttons = page.locator("button").all()
        print(f"Total buttons: {len(buttons)}")
        
        for i, btn in enumerate(buttons[:10]):
            try:
                text = btn.inner_text().strip()
                if text:
                    print(f"  - {text}")
            except Exception:
                pass
        
        # Check page title and URL
        print("\n[Page Info]")
        print(f"Title: {page.title()}")
        print(f"URL: {page.url}")
        
    except Exception as e:
        print(f"Error printing debug info: {e}")
    
    print("="*70 + "\n")


# ============================================================================
# COMPARISON LOGIC
# ============================================================================

def compare_json_objects(json1: Dict[str, Any], json2: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deeply compare two JSON objects and identify differences.
    
    Args:
        json1: First JSON object (base/old version)
        json2: Second JSON object (new version)
        
    Returns:
        Dictionary with added, removed, and modified fields
    """
    results = {
        'added': {},
        'removed': {},
        'modified': {},
        'unchanged': {}
    }
    
    # Get all keys from both objects
    all_keys = set(json1.keys()) | set(json2.keys())
    
    for key in sorted(all_keys):
        in_json1 = key in json1
        in_json2 = key in json2
        
        if not in_json1 and in_json2:
            # Field was added
            results['added'][key] = json2[key]
        elif in_json1 and not in_json2:
            # Field was removed
            results['removed'][key] = json1[key]
        elif in_json1 and in_json2:
            # Field exists in both, check if modified
            if json1[key] == json2[key]:
                results['unchanged'][key] = json1[key]
            else:
                results['modified'][key] = {
                    'old': json1[key],
                    'new': json2[key]
                }
    
    return results


def deep_compare_objects(obj1: Any, obj2: Any, path: str = "root") -> List[str]:
    """
    Recursively compare nested objects and return all differences.
    
    Args:
        obj1: First object
        obj2: Second object
        path: Current path in the object hierarchy
        
    Returns:
        List of difference descriptions
    """
    differences = []
    
    # Different types
    if type(obj1) != type(obj2):
        differences.append(f"{path}: type changed from {type(obj1).__name__} to {type(obj2).__name__}")
        return differences
    
    # Both are dicts
    if isinstance(obj1, dict):
        all_keys = set(obj1.keys()) | set(obj2.keys())
        
        for key in sorted(all_keys):
            new_path = f"{path}.{key}"
            
            if key not in obj1:
                differences.append(f"{new_path}: ADDED")
            elif key not in obj2:
                differences.append(f"{new_path}: REMOVED")
            else:
                differences.extend(
                    deep_compare_objects(obj1[key], obj2[key], new_path)
                )
    
    # Both are lists
    elif isinstance(obj1, list):
        if len(obj1) != len(obj2):
            differences.append(f"{path}: length changed from {len(obj1)} to {len(obj2)}")
        
        for i, (item1, item2) in enumerate(zip(obj1, obj2)):
            differences.extend(
                deep_compare_objects(item1, item2, f"{path}[{i}]")
            )
    
    # Primitives
    else:
        if obj1 != obj2:
            differences.append(f"{path}: {obj1} → {obj2}")
    
    return differences


# ============================================================================
# REPORTING
# ============================================================================

def print_comparison_report(json1: Dict[str, Any], json2: Dict[str, Any], 
                           comparison: Dict[str, Any]):
    """
    Print a formatted comparison report.
    
    Args:
        json1: First JSON object
        json2: Second JSON object
        comparison: Comparison results
    """
    print(f"\n{'='*70}")
    print("COMPARISON REPORT")
    print('='*70)
    
    # Check if there are any differences
    has_differences = bool(
        comparison['added'] or 
        comparison['removed'] or 
        comparison['modified']
    )
    
    if not has_differences:
        print("\n[OK] No changes detected between versions.\n")
        return
    
    # Added fields
    if comparison['added']:
        print("\n[+] ADDED FIELDS:")
        print("-" * 70)
        for key, value in comparison['added'].items():
            print(f"  + {key}")
            print(f"    Value: {json.dumps(value, indent=6)}")
    
    # Removed fields
    if comparison['removed']:
        print("\n[-] REMOVED FIELDS:")
        print("-" * 70)
        for key, value in comparison['removed'].items():
            print(f"  - {key}")
            print(f"    Value: {json.dumps(value, indent=6)}")
    
    # Modified fields
    if comparison['modified']:
        print("\n[~] MODIFIED FIELDS:")
        print("-" * 70)
        for key, changes in comparison['modified'].items():
            print(f"  ~ {key}")
            print(f"    Old: {json.dumps(changes['old'], indent=6)}")
            print(f"    New: {json.dumps(changes['new'], indent=6)}")
    
    # Summary
    total_changes = (
        len(comparison['added']) + 
        len(comparison['removed']) + 
        len(comparison['modified'])
    )
    
    print(f"\n{'='*70}")
    print(f"SUMMARY: {total_changes} field(s) changed")
    print(f"  Added: {len(comparison['added'])}")
    print(f"  Removed: {len(comparison['removed'])}")
    print(f"  Modified: {len(comparison['modified'])}")
    print(f"  Unchanged: {len(comparison['unchanged'])}")
    print('='*70 + "\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main entry point for the comparison tool."""
    
    # API documentation URLs
    url_v257 = "https://developer.arubanetworks.com/central/v2.5.7/reference/apiget_audit_logs"
    url_v258 = "https://developer.arubanetworks.com/central/reference/apiget_audit_logs"
    
    # Enable debug mode to see what's happening (set to False for clean output)
    debug_mode = False
    
    print("\n" + "="*70)
    print("ARUBA API DOCUMENTATION RESPONSE COMPARISON")
    print("="*70)
    print(f"\nComparing versions:")
    print(f"  v2.5.7: {url_v257}")
    print(f"  v2.5.8: {url_v258}")
    
    if debug_mode:
        print("\n[DEBUG MODE] Showing detailed extraction information\n")
    
    # Extract JSON from both versions
    print("\n[STEP 1/3] Extracting v2.5.7 response...")
    json_v257 = extract_200_json(url_v257, verbose=True, debug=debug_mode)
    
    if not json_v257:
        print("\n[ERROR] Failed to extract v2.5.7 response. Aborting.")
        return 1
    
    print("\n[STEP 2/3] Extracting v2.5.8 response...")
    json_v258 = extract_200_json(url_v258, verbose=True, debug=debug_mode)
    
    if not json_v258:
        print("\n[ERROR] Failed to extract v2.5.8 response. Aborting.")
        return 1
    
    # Compare
    print("\n[STEP 3/3] Comparing responses...")
    comparison = compare_json_objects(json_v257, json_v258)
    
    # Print report
    print_comparison_report(json_v257, json_v258, comparison)
    
    # Also perform deep comparison
    print("\nDEEP COMPARISON DETAILS:")
    print("-" * 70)
    deep_differences = deep_compare_objects(json_v257, json_v258)
    
    if deep_differences:
        for diff in deep_differences:
            print(f"  {diff}")
    else:
        print("  No deep differences detected.")
    
    print("\n" + "="*70)
    print("Comparison complete!")
    print("="*70 + "\n")
    
    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n[WARN] Process interrupted by user.")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n[ERROR] Unexpected error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


