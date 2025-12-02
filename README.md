<br><br><br>

# Vulnerabilities Present

| Location | Vulnerability |
| - | - |
| `/profile?id=x` | IDOR (A01:2025 - Broken Access Control) |
| `/transfer?from=x&to=y&amount=z` | IDOR (A01:2025 - Broken Access Control) |
| `/transfer?from=x&to=y&amount=z&msg=m` | IDOR (A05:2025 - Injection) |
| `/login` | Authentication Failures (A07:2025) |


# What is access control and IDOR?
++**Access control**++ enforces policy such that users cannot act outside of their intended permissions. Failures typically lead to unauthorized information disclosure, modification or destruction of all data, or performing a business function outside the user's limits

++**IDOR**++ (Insecure Direct Object Reference) occurs when an application lets a user access a resource (an "object") by using an identifier (like a user ID, order ID, or file name) that the user controls, without checking if that user actually has permission to access it




## `/profile` IDOR (A01:2025 - Broken Access Control)

