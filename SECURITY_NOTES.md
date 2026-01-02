# Security Notes & Vulnerability Guide

This document lists the intentional vulnerabilities in BlackForest and where to find them.

## 1. SQL Injection
- **Location**: Login (`/login`) and Product Search (`/search`).
- **Description**: User input is concatenated directly into SQL queries.
- **Hint**: Try `' OR '1'='1` in the login username field or search bar.
- **File**: `blackforest/blueprints/auth/views.py`, `blackforest/blueprints/main/views.py`

## 2. Cross-Site Scripting (XSS)
- **Reflected**: Search results page (`/search`). Input is echoed back without escaping.
- **Stored**: Product reviews (not implemented in detail, but Product Description in Admin is vulnerable) and User Bio (`/profile`).
- **DOM**: User Profile page (`/profile`). A script reads `location.hash` and sets `innerHTML`.
- **File**: `blackforest/blueprints/main/views.py`, `blackforest/blueprints/auth/views.py`, `blackforest/templates/auth/profile.html`

## 3. Command Injection
- **Location**: Admin Diagnostics (`/admin/diagnostics`).
- **Description**: The "Ping Host" feature passes input to `os.popen`.
- **Hint**: Try `google.com; ls -la`.
- **File**: `blackforest/blueprints/admin/views.py`

## 4. Path Traversal
- **Location**: Invoice Download (`/invoice?file=...`).
- **Description**: No validation on the filename parameter.
- **Hint**: Try `../../../../etc/passwd` (or `../../app.py` since it's in Docker).
- **File**: `blackforest/blueprints/orders/views.py`

## 5. Insecure File Upload
- **Location**: Profile Picture Upload (`/profile`).
- **Description**: No validation on file type or content.
- **Hint**: Upload a PHP shell (if it were PHP) or an HTML file with XSS.
- **File**: `blackforest/blueprints/auth/views.py`

## 6. Broken Authentication
- **Weak Hashing**: Passwords stored as MD5.
- **Backdoor**: Hardcoded check for `admin` / `backdoor123`.
- **File**: `blackforest/blueprints/auth/views.py`

## 7. Session Management Flaws
- **Insecure Cookies**: `HttpOnly` and `Secure` flags are False.
- **Session Fixation**: Session ID is not regenerated after login.
- **File**: `config.py`, `blackforest/blueprints/auth/views.py`

## 8. IDOR (Insecure Direct Object Reference)
- **Location**: Order Detail (`/orders/<id>`).
- **Description**: Users can view any order by changing the ID in the URL.
- **File**: `blackforest/blueprints/orders/views.py`

## 9. CSRF (Cross-Site Request Forgery)
- **Location**: Add to Cart, Checkout, Profile Update.
- **Description**: No CSRF tokens are checked.
- **File**: `blackforest/blueprints/cart/views.py`

## 10. SSRF (Server-Side Request Forgery)
- **Location**: Admin URL Preview (`/admin/preview_url`).
- **Description**: Server fetches arbitrary URLs provided by user.
- **Hint**: Try `http://localhost:5000/admin/secret` (if it existed) or cloud metadata IPs.
- **File**: `blackforest/blueprints/admin/views.py`

## 11. XXE (XML External Entity)
- **Location**: Import Order (`/import_xml`).
- **Description**: XML parser is configured to resolve external entities.
- **Hint**: Upload an XML file defining a SYSTEM entity pointing to a local file.
- **File**: `blackforest/blueprints/orders/views.py`

## 12. Insecure Deserialization
- **Location**: Save Cart (`/cart`).
- **Description**: Accepts base64 encoded pickle data.
- **Hint**: Generate a malicious pickle payload.
- **File**: `blackforest/blueprints/cart/views.py`

## 13. JWT Vulnerabilities
- **Location**: API Login (`/api/login`) and Data (`/api/data`).
- **Description**: Weak secret key ("secret") and potential 'none' algorithm acceptance.
- **File**: `blackforest/blueprints/api/views.py`

## 14. CORS Misconfiguration
- **Location**: API endpoints.
- **Description**: `Access-Control-Allow-Origin: *` with credentials allowed.
- **File**: `blackforest/blueprints/api/views.py`

## 15. Rate-Limit / Brute Force Weaknesses
- **Location**: Login page.
- **Description**: No rate limiting implemented.
- **File**: `blackforest/blueprints/auth/views.py`
