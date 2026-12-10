from config.tenant_loader import tenant_text, tenant_data
from uuid import uuid4
import pytest

# ==============================================
# PAGE INFORMATION
# ==============================================

ACCESS_CONTROL_TITLE = "Access Control"

ACCESS_CONTROL_DESCRIPTION = (
    "Manages user permissions and system access levels."
)

ACCESS_CONTROL_ROUTE = tenant_text("/nolimit/app/access-control")


# ==============================================
# TABLE HEADERS
# ==============================================

USER_MANAGEMENT_HEADERS = [
    "Name",
    "Username",
    "Email Address",
    "Status",
    "Access Type",
]

INVITE_CLIENT_HEADERS = [
    "Name",
    "Client Type",
    "Email Address",
    "Status",
    "Invite Expires",
    "Invitation",
    "Action",
]


# ==============================================
# AVAILABLE USER ROLES
# ==============================================

USER_ROLES = [
    "Admin",
    "Analyst",
    "MLRO",
    "Compliance Officer",
    "Client",
]


# ==============================================
# TEST USER DATA
# ==============================================

TEST_FIRST_NAME = "Automation"

TEST_LAST_NAME = "Tester"

TEST_EDIT_FIRST_NAME = "Unsent"

TEST_EDIT_LAST_NAME = "AutomationDraft"

TEST_EMAIL = "automation.qa@example.test"

TEST_ROLE = "Analyst"


def generate_test_email():

    return (
        f"automation-{uuid4().hex[:10]}"
        "@example.test"
    )


# ==============================================
# VALID EMAIL INPUTS
# ==============================================

VALID_EMAILS = [
    "automation@example.test",
    "automation.qa@example.test",

    pytest.param(
        "automation+test@example.test",
        marks=pytest.mark.xfail(
            reason=(
                "Known issue: Email validation rejects "
                "valid email addresses containing '+'"
            ),
            strict=True,
        ),
    ),

    "automation123@example.test",
    "AUTOMATION@example.test",
    "automation@sub.example.test",
]


# ==============================================
# INVALID EMAIL INPUTS
# ==============================================

INVALID_EMAILS = [
    "plainaddress",
    "automation@",
    "@example.test",
    "automation@@example.test",
    "automation user@example.test",
    "automation@example..test",
]


# ==============================================
# NAME INPUT DATA
# ==============================================

VALID_NAMES = [
    "Automation",
    "John",
    "Anne-Marie",
    "O'Connor",
    "Mary Jane",
    "José",
]

PLAIN_TEXT_INPUTS = [
    "<qa-review-not-html>",
    "<b>Automation</b>",
    "Automation & Testing",
    "日本語",
]


# ==============================================
# REQUIRED FIELDS
# ==============================================

REQUIRED_USER_FIELDS = [
    "firstName",
    "lastName",
    "email",
]


# ==============================================
# INVITATION DATA
# ==============================================

INVITATION_DATE_FORMAT = "%d %b %Y, %I:%M %p"

KNOWN_INVITATION_STATES = [
    "Active",
    "Expired",
]

OBSERVED_CLIENT_TYPES = [
    "Individual",
]


# ==============================================
# WRITE OPERATION SAFETY
# ==============================================

# This suite does not perform permanent account
# creation, deletion, password resets, or role changes.
#
# These operations require dedicated disposable users
# and separately verified confirmation workflows.

ALLOW_ACCESS_CONTROL_WRITES = False