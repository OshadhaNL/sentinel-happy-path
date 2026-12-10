from config.tenant_loader import tenant_text, tenant_data
from pathlib import Path
from uuid import uuid4


PROJECT_ROOT = Path(__file__).resolve().parents[3]

TEST_DATA = PROJECT_ROOT / "test_data"

QA_ORIGIN = tenant_text("https://sentinel-austrac-qa.northlark.com")

ALLOW_INVITATION_WRITES = tenant_data("HEADER_ALLOW_INVITATION_WRITES", "1") == "1"

# Enable only when an approved test camera setup is available.
ALLOW_CAMERA_TESTS = tenant_data("HEADER_ALLOW_CAMERA", "1") == "1"

INDIVIDUAL_FRONT = TEST_DATA / "doc-front.jpg"
INDIVIDUAL_BACK = TEST_DATA / "doc-back.jpg"

ASIC_DOCUMENT = TEST_DATA / "asic - extract L Draw 1.pdf"

CLIENT_TYPES = ["Individual", "Entity"]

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

LANGUAGES = [
    "English",
    "Chinese (中文)",
]

VALID_EMAILS = [
    "automation@example.test",
    "automation.qa@example.test",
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

VALIDATION_EMAIL_ERROR = "Please enter a valid email address."

DUPLICATE_INVITATION_ERROR = (
    "This invited user already exists. "
    "Use reset login to send a new invite."
)

REGISTERED_EMAIL_ERROR = "Email already registered"

PAYMENT_CASES = [
    "successful",
    "declined",
    "fraudulent",
    "3ds_required",
]


def generate_client():
    unique_id = uuid4().hex[:16]

    return {
        "name": f"Automation{unique_id}",
        "email": f"sentinelqa{unique_id}@mailinator.com",
    }
