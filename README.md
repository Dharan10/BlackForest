# BlackForest

**BlackForest** is a vulnerable e-commerce application designed for security training. It mimics a real online store but contains intentional security flaws for educational purposes.

**⚠️ WARNING: This application is INTENTIONALLY VULNERABLE. Do not deploy it to a public server or production environment. Run it only in a local, isolated lab environment.**

## Quick Start

1.  **Build and Run**:
    ```bash
    docker compose up --build
    ```

2.  **Access the App**:
    Open [http://localhost:8000](http://localhost:8000) in your browser.

3.  **Login Credentials**:
    - **Admin**: `admin` / `admin123` (or try the backdoor!)
    - **User**: `alice` / `password`

## Features

- User Registration & Login
- Product Catalog & Search
- Shopping Cart & Checkout
- Order History & Invoices
- Admin Dashboard with Diagnostics

## Vulnerabilities

This application contains at least 15 vulnerabilities, including:
- SQL Injection
- Cross-Site Scripting (XSS)
- Command Injection
- Path Traversal
- Broken Authentication
- IDOR
- CSRF
- SSRF
- XXE
- Insecure Deserialization
- And more...

See `SECURITY_NOTES.md` for a detailed list and hints (spoilers!).
