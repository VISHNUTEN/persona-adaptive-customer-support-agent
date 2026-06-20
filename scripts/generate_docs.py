#!/usr/bin/env python3
"""Generate support knowledge base PDF documents."""

from pathlib import Path

from fpdf import FPDF

DOCS_DIR = Path(__file__).resolve().parents[1] / "docs"

DOCUMENTS = {
    "password_reset.pdf": """Password Reset Guide

Overview
This guide explains how users can reset their account password securely through the self-service portal or with administrator assistance.

Self-Service Password Reset
1. Navigate to https://app.example.com/forgot-password
2. Enter your registered email address
3. Click "Send Reset Link"
4. Check your inbox for an email titled "Password Reset Request"
5. Click the secure link within 30 minutes (link expires after 30 minutes)
6. Enter a new password meeting these requirements:
   - Minimum 12 characters
   - At least one uppercase letter, one lowercase letter, one number, and one special character
   - Cannot match your last 5 passwords
7. Confirm the new password and click "Reset Password"

Common Errors
- ERR_PWD_001: Email not found in system. Verify the email is registered.
- ERR_PWD_002: Reset link expired. Request a new link.
- ERR_PWD_003: Password does not meet complexity requirements.
- ERR_PWD_004: Account is locked due to too many failed attempts. See Account Lockout Guide.

Administrator-Assisted Reset
If self-service fails, contact your organization admin. Admins can reset passwords via Admin Console > Users > Select User > Reset Password. Admin resets require MFA verification.

Security Notes
- Never share reset links
- Reset links are single-use
- After 5 failed reset attempts, account is locked for 30 minutes
- All password resets are logged in the audit trail""",

    "api_authentication.pdf": """API Authentication Guide

Overview
All API requests to the Example Platform require authentication via API keys or OAuth 2.0 bearer tokens.

API Key Authentication
1. Generate an API key in Settings > Developer > API Keys
2. Include the key in the Authorization header:
   Authorization: Bearer YOUR_API_KEY
3. Keys are scoped to read, write, or admin permissions

OAuth 2.0 Flow
1. Register your application in the Developer Portal
2. Obtain client_id and client_secret
3. Request authorization code via /oauth/authorize
4. Exchange code for access token at /oauth/token
5. Use access token in Authorization header

Common Authentication Failures
- HTTP 401 Unauthorized: Invalid or expired token. Regenerate API key or refresh OAuth token.
- HTTP 403 Forbidden: Valid credentials but insufficient permissions. Check key scope.
- ERR_AUTH_001: Malformed Authorization header. Ensure "Bearer " prefix is present.
- ERR_AUTH_002: Token expired. OAuth tokens expire after 3600 seconds. Use refresh token.
- ERR_AUTH_003: IP address not whitelisted. Add IP in Settings > Security > IP Allowlist.
- ERR_AUTH_004: Rate limit exceeded. Maximum 1000 requests per minute per key.

Root Cause Analysis
Authentication failures typically occur due to: expired tokens (60%), incorrect header format (20%), insufficient permissions (12%), or IP restrictions (8%).

Troubleshooting Steps
1. Verify token is not expired using jwt.io decoder
2. Test with curl: curl -H "Authorization: Bearer TOKEN" https://api.example.com/v1/health
3. Check API key status in Developer Portal
4. Review audit logs for failed auth attempts
5. Regenerate key if compromised""",

    "account_lockout.pdf": """Account Lockout Guide

Overview
Accounts are automatically locked after repeated failed login or password reset attempts to protect against brute-force attacks.

Lockout Triggers
- 5 consecutive failed login attempts within 15 minutes
- 5 failed password reset attempts within 30 minutes
- 3 failed MFA verification attempts
- Suspicious activity detected by security system

Lockout Duration
- First offense: 30 minutes automatic unlock
- Second offense within 24 hours: 2 hours
- Third offense within 7 days: 24 hours, requires admin unlock

Unlock Procedures
Automatic Unlock: Wait for the lockout period to expire, then retry login.

Self-Service Unlock: If MFA is enabled, use "Unlock via MFA" on the login page.

Admin Unlock: Organization admins can unlock via Admin Console > Users > Locked Accounts > Unlock.

Verification Required: After unlock, user must verify identity via email OTP.

Prevention
- Use password manager to avoid typos
- Enable MFA for additional security layer
- Do not share credentials""",

    "billing_policy.pdf": """Billing Policy

Overview
This document outlines billing practices, payment methods, and dispute resolution for Example Platform subscriptions.

Billing Cycle
- Monthly plans: Charged on the same day each month
- Annual plans: Charged once per year on subscription anniversary
- Pro-rated charges apply when upgrading mid-cycle

Payment Methods
Accepted: Credit/debit cards (Visa, MasterCard, Amex), ACH bank transfer (Enterprise plans), Invoice billing (Enterprise, Net-30 terms).

Failed Payments
- Day 1: Payment retry automatically
- Day 3: Email notification sent
- Day 7: Second retry attempt
- Day 14: Account downgraded to free tier
- Day 30: Account suspended

Duplicate Charges
If charged twice for the same billing period, contact billing support within 60 days. Refunds are processed within 5-10 business days. Provide transaction IDs for both charges.

Payment Disputes
Submit disputes via Settings > Billing > Dispute Charge. Include transaction ID, date, and reason. Billing team responds within 3 business days. For legal or compliance-related billing matters, escalation to the billing department is required.

Refunds
- Full refund within 14 days of initial purchase (annual plans)
- No refund for partial months on monthly plans
- Service credits issued for verified platform outages exceeding 4 hours""",

    "subscription_management.pdf": """Subscription Management Guide

Overview
Manage your subscription plan, add-ons, and renewal settings through the Billing portal.

Available Plans
- Free: Up to 5 users, 1GB storage, community support
- Professional: Up to 50 users, 100GB storage, email support, $29/user/month
- Business: Up to 500 users, 1TB storage, priority support, $49/user/month
- Enterprise: Unlimited users, custom storage, dedicated support, custom pricing

Upgrade/Downgrade
- Upgrades take effect immediately with pro-rated billing
- Downgrades take effect at next billing cycle
- Navigate to Settings > Billing > Change Plan

Cancellation
- Cancel anytime via Settings > Billing > Cancel Subscription
- Access continues until end of current billing period
- Data retained for 90 days after cancellation
- Export data before cancellation using Settings > Data Export

Renewal
- Auto-renewal enabled by default
- Disable auto-renewal in Billing settings
- Renewal reminders sent 7 days before charge

Add-ons
- Advanced Analytics: $10/user/month
- SSO Integration: $5/user/month (Business+ only)
- Additional Storage: $0.10/GB/month""",

    "user_roles.pdf": """User Role Management Guide

Overview
Example Platform uses role-based access control (RBAC) to manage user permissions across your organization.

Default Roles
- Owner: Full access including billing and deletion. One per organization.
- Admin: User management, settings, integrations. Cannot modify billing.
- Member: Standard access to assigned projects and resources.
- Viewer: Read-only access to assigned resources.
- Guest: Limited access to specific shared items only.

Custom Roles (Enterprise)
Enterprise plans support custom roles with granular permissions across 50+ permission categories.

Role Assignment
1. Admin Console > Users > Select User
2. Click "Change Role"
3. Select role and confirm
4. Changes take effect immediately

Permission Inheritance
- Project-level roles override organization defaults
- Team roles inherit from organization role unless explicitly set

Best Practices
- Follow principle of least privilege
- Review role assignments quarterly
- Use Viewer role for external collaborators
- Audit role changes via Admin Console > Audit Log""",

    "email_notifications.pdf": """Email Notification Setup Guide

Overview
Configure email notifications for account activity, security alerts, and product updates.

Notification Categories
- Security Alerts: Login from new device, password changes, MFA changes (always enabled)
- Account Activity: Subscription changes, billing receipts, user invitations
- Product Updates: Feature announcements, maintenance windows, release notes
- Digest: Weekly summary of activity (optional)

Configuration Steps
1. Go to Settings > Notifications > Email Preferences
2. Toggle categories on/off
3. Set frequency: Immediate, Daily Digest, or Weekly Digest
4. Add additional notification recipients (Admin/Owner only)
5. Save preferences

SMTP Configuration (Enterprise)
Enterprise customers can configure custom SMTP:
- Settings > Integrations > Email > Custom SMTP
- Required fields: Host, Port, Username, Password, From Address
- Test connection before saving
- Supports TLS 1.2+

Troubleshooting Email Delivery
- Check spam/junk folder
- Verify email address in profile settings
- Whitelist notifications@example.com
- Review email logs in Admin Console > Email Delivery Log
- Common error: ERR_EMAIL_001 domain not verified for custom SMTP""",

    "sso_setup.pdf": """SSO Configuration Guide

Overview
Single Sign-On (SSO) allows users to authenticate through your identity provider (IdP) using SAML 2.0 or OpenID Connect.

Supported Identity Providers
- Okta
- Azure Active Directory
- Google Workspace
- OneLogin
- Generic SAML 2.0 and OIDC providers

SAML 2.0 Setup
1. Admin Console > Security > SSO > Enable SAML
2. Copy SP Entity ID and ACS URL to your IdP
3. Upload IdP metadata XML or enter SSO URL and certificate
4. Map IdP attributes: email (required), firstName, lastName, groups
5. Enable "Require SSO" to disable password login (optional)
6. Test SSO connection with a test user

OIDC Setup
1. Admin Console > Security > SSO > Enable OIDC
2. Enter Client ID, Client Secret, Discovery URL
3. Configure redirect URI: https://app.example.com/auth/oidc/callback
4. Map claims to user profile fields
5. Test and enable

Troubleshooting SSO
- ERR_SSO_001: Certificate expired. Update IdP certificate in settings.
- ERR_SSO_002: Attribute mapping failed. Verify email attribute is mapped.
- ERR_SSO_003: User not provisioned. Enable JIT provisioning or pre-create user.
- Clock skew errors: Ensure IdP and SP clocks are synchronized within 5 minutes.""",

    "security_policy.pdf": """Security Policy

Overview
Example Platform security policies govern data protection, access controls, and incident response.

Data Protection
- All data encrypted at rest (AES-256) and in transit (TLS 1.3)
- Data centers: SOC 2 Type II certified, ISO 27001 compliant
- Data residency options: US, EU, APAC (Enterprise)

Access Controls
- MFA required for Admin and Owner roles
- Session timeout: 8 hours (configurable for Enterprise)
- IP allowlisting available on Business+ plans
- API keys rotatable with zero-downtime rotation

Password Policy
- Minimum 12 characters with complexity requirements
- Password history: last 5 passwords cannot be reused
- Breach detection via HaveIBeenPwned integration

Account Suspension
Accounts may be suspended for:
- Terms of Service violations
- Suspected fraudulent activity
- Extended payment failure (30+ days)
- Legal or compliance hold requests
Suspension appeals: contact compliance@example.com

Incident Response
- Security incidents reported within 24 hours to affected customers
- Status page: status.example.com
- Bug bounty program: security.example.com/bounty

Compliance
- GDPR, CCPA, HIPAA (Enterprise BAA available)
- Annual penetration testing
- Employee background checks for support staff with data access""",

    "troubleshooting_guide.pdf": """Troubleshooting Guide

Overview
Common issues and resolution steps for Example Platform users.

Login Issues
Symptom: Cannot log in
Steps:
1. Verify email and password (check caps lock)
2. Clear browser cache and cookies
3. Try incognito/private browsing mode
4. Check account lockout status
5. Reset password if needed
6. Verify SSO configuration if using SSO

Performance Issues
Symptom: Slow loading or timeouts
Steps:
1. Check status.example.com for outages
2. Test internet connection speed
3. Disable browser extensions
4. Try different browser (Chrome, Firefox, Safari supported)
5. Check if issue is region-specific via status page

Integration Failures
Symptom: Third-party integration not syncing
Steps:
1. Verify API credentials are valid and not expired
2. Check integration logs in Settings > Integrations > Logs
3. Confirm webhook URLs are reachable
4. Review rate limit usage
5. Re-authorize OAuth connections

Data Sync Issues
Symptom: Data not appearing or out of date
Steps:
1. Force refresh (Ctrl+Shift+R)
2. Check last sync timestamp in Settings > Sync Status
3. Verify user has correct permissions
4. Trigger manual sync via Settings > Sync > Sync Now
5. Contact support if sync lag exceeds 15 minutes

Error Code Reference
- ERR_GEN_001: Internal server error. Retry in 5 minutes.
- ERR_GEN_002: Maintenance mode active. Check status page.
- ERR_GEN_003: Feature not available on current plan. Upgrade required.
- ERR_NET_001: Network timeout. Check connectivity.

When to Escalate
Contact human support if:
- Issue persists after all troubleshooting steps
- Data loss suspected
- Security incident suspected
- Billing or legal matters involved""",
}


class SupportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "Example Platform - Support Documentation", ln=True)
        self.ln(5)

    def add_body(self, text: str):
        self.set_font("Helvetica", "", 11)
        for line in text.split("\n"):
            self.multi_cell(0, 6, line)
            self.ln(1)


def generate_pdfs():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, content in DOCUMENTS.items():
        pdf = SupportPDF()
        pdf.add_page()
        pdf.add_body(content)
        pdf.output(str(DOCS_DIR / filename))
        print(f"Created {filename}")


if __name__ == "__main__":
    generate_pdfs()
