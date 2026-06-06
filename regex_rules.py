"""
Regex Rules Module for URL Classification and Content Analysis Tool.

This module contains regular expression patterns and helper functions to:
  1. Classify URLs into categories (Blog, Product, Category, Login, Search, Other)
  2. Detect low-value URLs based on various quality rules
  3. Score and rate URL quality

Author: URL Analysis Team
"""

import re
from typing import Tuple, List


# ============================================================================
# 1. CATEGORY CLASSIFICATION RULES
# ============================================================================

def classify_url(url: str) -> str:
    """
    Classify a URL into one of the predefined categories using regex patterns.

    Parameters:
        url (str): The full URL string to classify.

    Returns:
        str: One of 'Blog Page', 'Product Page', 'Category Page',
             'Login Page', 'Search Page', or 'Other'.
    """
    url_lower = url.lower().strip()

    # --- Blog Page Patterns ---
    # Matches paths containing /blog/, /news/, /article/, /post/, /journal/, /insights/
    blog_patterns = [
        r'/blog/', r'/news/', r'/article/', r'/post/', r'/journal/',
        r'/insights/', r'/articles/', r'/blog\b', r'/weblog/'
    ]
    for pattern in blog_patterns:
        if re.search(pattern, url_lower):
            return "Blog Page"

    # --- Product Page Patterns ---
    # Matches common e-commerce product patterns
    product_patterns = [
        r'/product/', r'/item/', r'/p/', r'/dp/',          # /p/12345, /dp/B001ABC
        r'/products/', r'/shop/', r'/buy/',                 # Generic product
        r'/product-detail/', r'/productdetail/',
        r'/\d{5,}/',                                        # Numeric product IDs (5+ digits)
        r'/pd\d+',                                          # /pd12345
        r'[?&]product_id=', r'[?&]pid=',                     # Query param indicators
    ]
    for pattern in product_patterns:
        if re.search(pattern, url_lower):
            return "Product Page"

    # --- Search Page Patterns ---
    # Must come before Category check so '/search?category=X' is classified as search
    search_patterns = [
        r'/search', r'/find/', r'/results/', r'/query/',
        r'[?&]q=', r'[?&]query=', r'[?&]search=',
        r'[?&]s=', r'[?&]keyword=', r'[?&]kw=',
    ]
    for pattern in search_patterns:
        if re.search(pattern, url_lower):
            return "Search Page"

    # --- Category Page Patterns ---
    # Matches taxonomy / collection / category URLs
    category_patterns = [
        r'/category/', r'/categories/', r'/collection/',
        r'/collections/', r'/department/', r'/dept/',
        r'/browse/', r'/c/',                                 # /c/electronics
        r'/type/', r'/brand/', r'/brands/',
        r'[?&]category=', r'[?&]cat=',
    ]
    for pattern in category_patterns:
        if re.search(pattern, url_lower):
            return "Category Page"

    # --- Login Page Patterns ---
    login_patterns = [
        r'/login', r'/signin', r'/sign-in', r'/sign_in',
        r'/auth/', r'/authenticate', r'/log-in', r'/log_in',
        r'/account/login', r'/user/login',
    ]
    for pattern in login_patterns:
        if re.search(pattern, url_lower):
            return "Login Page"

    # Default fallback
    return "Other"


# ============================================================================
# 2. LOW-VALUE URL DETECTION RULES
# ============================================================================

TRACKING_PARAMS = [
    'utm_source', 'utm_medium', 'utm_campaign', 'utm_term',
    'utm_content', 'fbclid', 'gclid', 'ref', 'source',
    'mc_cid', 'mc_eid', 'yclid', 'igshid',
]


def has_excessive_query_params(url: str, threshold: int = 4) -> Tuple[bool, str]:
    """
    Check if a URL has more query parameters than the threshold.

    Returns:
        Tuple[bool, str]: (is_low_value, reason)
    """
    match = re.search(r'\?(.+)$', url)
    if match:
        params = match.group(1).split('&')
        if len(params) >= threshold:
            return True, f"Excessive query parameters ({len(params)} params)"
    return False, ""


def is_search_url(url: str) -> Tuple[bool, str]:
    """Detect if URL is a search results page."""
    if re.search(r'(?:search|query|results|find)', url.lower()):
        return True, "Search-result URL detected"
    return False, ""


def is_very_long_url(url: str, max_length: int = 150) -> Tuple[bool, str]:
    """Flag URLs exceeding a reasonable length."""
    if len(url) > max_length:
        return True, f"Very long URL ({len(url)} characters)"
    return False, ""


def has_repeated_segments(url: str) -> Tuple[bool, str]:
    """Detect repeated path segments like /a/b/a/ or /cat/cat/."""
    path = re.search(r'https?://[^/]+(/.*)', url)
    if path:
        segments = [s for s in path.group(1).split('/') if s]
        # Check if any segment appears more than once
        seen = set()
        repeated = False
        for seg in segments:
            if seg in seen:
                repeated = True
                break
            seen.add(seg)
        if repeated:
            return True, "Repeated path segments detected"
    return False, ""


def has_tracking_params(url: str) -> Tuple[bool, str]:
    """Flag URLs containing tracking / analytics query parameters."""
    for param in TRACKING_PARAMS:
        pattern = rf'[?&]{param}='
        if re.search(pattern, url.lower()):
            return True, f"Tracking parameter detected: {param}"
    return False, ""


def is_non_www_preferred(url: str) -> Tuple[bool, str]:
    """
    Check for common low-quality signals like unnecessary subdomains
    or duplicate hostnames.
    """
    match = re.match(r'https?://([^/]+)', url)
    if match:
        host = match.group(1)
        if host.startswith('www.') and len(host) > 20:
            return True, "Long www-subdomain hostname"
    return False, ""


# ============================================================================
# 3. URL QUALITY SCORING
# ============================================================================

def score_url(
    url: str,
    category: str,
    is_duplicate: bool,
) -> Tuple[int, str, str]:
    """
    Compute a quality score (1-10) and rating for a given URL.

    Scoring factors (each contributing to a base score of 10 and deducting):
      - URL length           : shorter = better
      - Readability          : presence of meaningful keywords
      - Query params count   : fewer = better
      - Duplicate status     : duplicates penalized
      - Category signal      : 'Other' penalized

    Parameters:
        url         (str)  : The URL to evaluate.
        category    (str)  : The classified category of the URL.
        is_duplicate (bool): Whether this URL is a duplicate.

    Returns:
        Tuple[int, str, str]: (score, rating, reason)
    """
    score = 10
    reasons = []

    # --- Length penalty ---
    url_len = len(url)
    if url_len > 200:
        score -= 3
        reasons.append("Very long URL")
    elif url_len > 150:
        score -= 2
        reasons.append("Long URL")
    elif url_len > 100:
        score -= 1
        reasons.append("Moderately long URL")

    # --- Query parameter penalty ---
    qs_match = re.search(r'\?', url)
    if qs_match:
        params_str = url[qs_match.end():]
        param_count = len(params_str.split('&')) if params_str else 0
        if param_count >= 5:
            score -= 2
            reasons.append(f"Many query parameters ({param_count})")
        elif param_count >= 3:
            score -= 1
            reasons.append(f"Multiple query parameters ({param_count})")

    # --- Tracking parameter penalty ---
    has_tracking, track_reason = has_tracking_params(url)
    if has_tracking:
        score -= 2
        reasons.append(track_reason)

    # --- Readability bonus ---
    # Bonus if the path contains clear, keyword-like segments
    path_match = re.search(r'https?://[^/]+(/.*)', url)
    if path_match:
        path = path_match.group(1)
        # Count meaningful segments (alphabetic with length > 2)
        segments = re.findall(r'[a-zA-Z]{3,}', path)
        if len(segments) >= 3:
            score += 1
            reasons.append("Readable path with meaningful keywords")
        elif len(segments) >= 1:
            score += 0  # neutral
        else:
            score -= 1
            reasons.append("No meaningful keywords in path")
    else:
        score -= 1
        reasons.append("Root URL only")

    # --- Duplicate penalty ---
    if is_duplicate:
        score -= 2
        reasons.append("Duplicate URL")

    # --- Category signal ---
    if category == "Other":
        score -= 1
        reasons.append("Uncategorized/unclear purpose")
    elif category in ("Blog Page", "Product Page"):
        score += 1
        reasons.append(f"Well-defined category: {category}")

    # Clamp score to 1-10 range
    score = max(1, min(10, int(round(score))))

    # --- Quality rating ---
    if score >= 7:
        rating = "Good"
    elif score >= 4:
        rating = "Average"
    else:
        rating = "Low Value"

    reason_str = "; ".join(reasons) if reasons else "No issues detected"
    return score, rating, reason_str


# ============================================================================
# 4. HELPER: RUN ALL LOW-VALUE CHECKS
# ============================================================================

def check_low_value(url: str) -> Tuple[bool, str]:
    """
    Run all low-value checks and return the first violation found.

    Parameters:
        url (str): The URL to check.

    Returns:
        Tuple[bool, str]: (is_low_value, reason). If no violation, reason is empty.
    """
    checks = [
        has_excessive_query_params,
        is_search_url,
        is_very_long_url,
        has_repeated_segments,
        has_tracking_params,
        is_non_www_preferred,
    ]
    for check in checks:
        is_low, reason = check(url)
        if is_low:
            return True, reason
    return False, ""


# ============================================================================
# 5. DUPLICATE DETECTION
# ============================================================================

def find_duplicates(urls: List[str]) -> set:
    """
    Identify duplicate URLs in a list. A URL is considered duplicate
    if it appears more than once (case-insensitive comparison).

    Parameters:
        urls (List[str]): List of URL strings.

    Returns:
        set: Set of duplicated URLs (lowercased).
    """
    seen = {}
    duplicates = set()
    for url in urls:
        key = url.lower().strip()
        if key in seen:
            duplicates.add(key)
        else:
            seen[key] = url
    return duplicates
