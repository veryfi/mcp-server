import pytest

from server import authorization_header, process_document
from validate_credentials import check_veryfi_credentials

API_URL = "https://api.veryfi.com/api/v8/partner/documents"

# Sample Veryfi API response
MOCK_RESPONSE = {
    "id": 123456,
    "total": 45.67,
    "date": "2025-03-31",
    "vendor": {"name": "Test Store"},
}


@pytest.fixture
def mock_file(tmp_path):
    """Create a temporary PDF file for testing."""
    file_path = tmp_path / "test.pdf"
    file_path.write_bytes(b"%PDF-1.4 fake content")  # Minimal PDF content
    return str(file_path)


@pytest.fixture
def legacy_credentials(monkeypatch):
    monkeypatch.setenv("VERYFI_CLIENT_ID", "test-client-id")
    monkeypatch.setenv("VERYFI_USERNAME", "test-user")
    monkeypatch.setenv("VERYFI_API_KEY", "legacy-api-key")


@pytest.fixture
def client_scoped_credentials(monkeypatch):
    monkeypatch.setenv("VERYFI_CLIENT_ID", "test-client-id")
    monkeypatch.delenv("VERYFI_USERNAME", raising=False)
    monkeypatch.setenv("VERYFI_API_KEY", "vrfk_test-key")


def test_authorization_header_client_scoped_key():
    assert authorization_header(None, "vrfk_abc123") == "Bearer vrfk_abc123"
    # A username is ignored for client-scoped keys.
    assert authorization_header("someone", "vrfk_abc123") == "Bearer vrfk_abc123"


def test_authorization_header_legacy_key():
    assert authorization_header("someone", "abc123") == "apikey someone:abc123"


def test_authorization_header_prefix_is_exact():
    # Only the exact lowercase "vrfk_" prefix selects Bearer auth.
    assert authorization_header("someone", "VRFK_abc") == "apikey someone:VRFK_abc"
    assert authorization_header("someone", "vrfkabc") == "apikey someone:vrfkabc"


def test_credentials_client_scoped_key_without_username(client_scoped_credentials):
    assert check_veryfi_credentials() is None


def test_credentials_legacy_key_requires_username(legacy_credentials, monkeypatch):
    monkeypatch.delenv("VERYFI_USERNAME")
    error = check_veryfi_credentials()
    assert error is not None
    assert "VERYFI_USERNAME" in error


def test_credentials_client_scoped_key_requires_client_id(client_scoped_credentials, monkeypatch):
    monkeypatch.delenv("VERYFI_CLIENT_ID")
    error = check_veryfi_credentials()
    assert error is not None
    assert "VERYFI_CLIENT_ID" in error


async def test_process_document_legacy_key(httpx_mock, mock_file, legacy_credentials):
    """Legacy keys send `apikey <username>:<key>`."""
    httpx_mock.add_response(url=API_URL, method="POST", json=MOCK_RESPONSE, status_code=200)

    result = await process_document(mock_file)

    assert result == MOCK_RESPONSE
    request = httpx_mock.get_request()
    assert request.headers["Authorization"] == "apikey test-user:legacy-api-key"
    assert request.headers["CLIENT-ID"] == "test-client-id"


async def test_process_document_client_scoped_key(httpx_mock, mock_file, client_scoped_credentials):
    """Client-scoped keys send `Bearer <key>` and still send CLIENT-ID."""
    httpx_mock.add_response(url=API_URL, method="POST", json=MOCK_RESPONSE, status_code=200)

    result = await process_document(mock_file)

    assert result == MOCK_RESPONSE
    assert result["vendor"]["name"] == "Test Store"
    request = httpx_mock.get_request()
    assert request.headers["Authorization"] == "Bearer vrfk_test-key"
    assert request.headers["CLIENT-ID"] == "test-client-id"


async def test_process_document_file_not_found(client_scoped_credentials):
    """Test process_document with a non-existent file."""
    with pytest.raises(FileNotFoundError, match="File not found: nonexistent.pdf"):
        await process_document("nonexistent.pdf")
