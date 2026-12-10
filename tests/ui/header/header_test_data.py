from config.tenant_loader import tenant_text, tenant_data
from uuid import uuid4
import os


# ==================================================
# EXECUTION CONFIGURATION
# ==================================================

# Enable only in an approved QA environment.
ALLOW_INVITATION_WRITES = os.getenv("HEADER_ALLOW_INVITATION_WRITES") == "1"

# Enable after verifying Mailinator and client portal locators.
ENABLE_MAILINATOR_E2E = os.getenv("HEADER_ALLOW_MAILINATOR_E2E") == "1"

# Enable after confirming theme persistence requirements.
VERIFY_THEME_PERSISTENCE = False

MAILINATOR_TIMEOUT = 120000

DEFAULT_INVITATION_LANGUAGE = "English"

INVITATION_SUCCESS_MESSAGE = "Invite email sent successfully"

DUPLICATE_EMAIL_MESSAGE = "Email already registered"

INVALID_EMAIL_MESSAGE = "Please enter a valid email address."


# ==================================================
# CLIENT TYPES AND ROLES
# ==================================================

CLIENT_TYPES = [
    "Individual",
    "Entity",
]

CLIENT_ROLES = [
    "Seller",
    "Buyer",
    "Lessor",
    "Lessee",
    "Director",
    "Trustee",
    "Beneficial Owner",
    "Solicitor / Power of Attorney",
]

INVITATION_LANGUAGES = [
    "English",
    "Chinese",
]


# ==================================================
# TEST CLIENT INFORMATION
# ==================================================

TEST_FIRST_NAME = "Automation"

TEST_LAST_NAME = "Tester"

TEST_COMPANY_NAME = "Automation Test Company"

TEST_CLIENT_ROLE = "Buyer"

TEST_DRAFT_EMAIL = "automation@example.test"


# ==================================================
# INPUT VALIDATION DATA
# ==================================================

VALID_EMAILS = [
    "automation@example.test",
    "automation.test@example.test",
    "automation123@example.test",
    "AUTOMATION@example.test",
    "automation@sub.example.test",
]

INVALID_EMAILS = [
    "plainaddress",
    "automation@",
    "@example.test",
    "automation@@example.test",
    "automation user@example.test",
    "automation@example..test",
]

VALID_NAMES = [
    "Automation",
    "John",
    "Anne-Marie",
    "O'Connor",
    "Mary Jane",
    "José",
]

VALID_COMPANY_NAMES = [
    "Automation Company",
    "Automation Pty Ltd",
    "Automation & Partners",
    "Automation-123",
    "Automation Holdings (Pvt) Ltd",
]

PLAIN_TEXT_INPUTS = [
    "<qa-test>",
    "<b>Automation</b>",
    "Automation & Testing",
    "日本語",
]


# ==================================================
# REQUIRED FIELDS
# ==================================================

INDIVIDUAL_REQUIRED_FIELDS = [
    "firstName",
    "lastName",
    "email",
    "individualType",
    "endUserLanguage",
]

ENTITY_REQUIRED_FIELDS = [
    "companyName",
    "email",
    "customerRole",
    "endUserLanguage",
]


# ==================================================
# HEADER ROUTES
# ==================================================

HEADER_ROUTES = [
    tenant_text("/nolimit/app/home"),
    tenant_text("/nolimit/app/dashboard"),
    tenant_text("/nolimit/app/onboarding"),
    tenant_text("/nolimit/app/profiles"),
    tenant_text("/nolimit/app/property-agent-forms"),
    tenant_text("/nolimit/app/transaction-activities"),
    tenant_text("/nolimit/app/screening"),
    tenant_text("/nolimit/app/activity-logs"),
    tenant_text("/nolimit/app/access-control"),
    tenant_text("/nolimit/app/profile-settings"),
    tenant_text("/nolimit/app/config"),
]


# ==================================================
# MAILINATOR CONFIGURATION
# ==================================================

MAILINATOR_BASE_URL = "https://www.mailinator.com"

MAILINATOR_DOMAIN = "mailinator.com"

# Confirm these values against the actual invitation email.
INVITATION_EMAIL_SUBJECT_PATTERN = (
    r"(?i)(invite|invitation|onboarding|verification)"
)

EMAIL_UPLOAD_BUTTON_PATTERN = r"(?i)^upload(?:\s+.*)?$"

PORTAL_UPLOAD_DOCS_PATTERN = r"(?i)^upload\s+docs$"

# Restrict invitation navigation to approved QA hosts.
# Restrict invitation navigation to approved QA hosts.
ALLOWED_CLIENT_PORTAL_HOSTS = [
    tenant_text("sentinel-austrac-qa.northlark.com"),
]

# Set after inspecting the actual document upload screen.
DOCUMENT_UPLOAD_SCREEN_SELECTOR = None


def generate_mailinator_email(client_type="individual"):

    unique_id = uuid4().hex[:16]

    return (
        f"sentinel-qa-{client_type.lower()}-"
        f"{unique_id}@{MAILINATOR_DOMAIN}"
    )