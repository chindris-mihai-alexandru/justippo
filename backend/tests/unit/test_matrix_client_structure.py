# SPDX-License-Identifier: AGPL-3.0-or-later
"""Matrix Client Structure Tests - No External Dependencies."""

import pytest
from unittest.mock import patch
from app.integrations.matrix.client import MatrixClient, MatrixClientError


def test_matrix_client_imports_without_nio():
    """Test that client module imports successfully without matrix-nio."""
    # This test verifies the lazy import pattern works
    from app.integrations.matrix import client
    assert hasattr(client, 'MatrixClient')
    assert hasattr(client, 'MatrixClientError')
    assert hasattr(client, 'logger')


def test_matrix_client_initialization_no_nio():
    """Test client initialization without matrix-nio installed."""
    with patch('app.integrations.matrix.client.settings') as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "test-device"
        
        # Client should initialize without importing nio
        client = MatrixClient()
        
        # Client should be in "unconnected" state
        assert client._client is None


def test_matrix_client_error_handling():
    """Test MatrixClientError exception handling."""
    with pytest.raises(MatrixClientError) as exc_info:
        raise MatrixClientError("Test error")
    
    assert str(exc_info.value) == "Test error"
    assert isinstance(exc_info.value, Exception)


def test_matrix_client_close_no_client():
    """Test closing non-existent client is safe."""
    with patch('app.integrations.matrix.client.settings') as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "test-device"
        
        client = MatrixClient()
        
        # Close should be safe even when no client exists
        result = client.close()
        assert result is None


@pytest.mark.asyncio
async def test_matrix_client_close_async():
    """Test async close method."""
    with patch('app.integrations.matrix.client.settings') as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "test-device"
        
        client = MatrixClient()
        
        # Async close should also be safe
        await client.close()


def test_matrix_user_id_regex():
    """Test user ID validation regex pattern."""
    # Import the regex directly from the module
    import re
    from app.api.v1.endpoints.exchange import _MATRIX_USER_ID_RE
    
    # Valid user IDs
    valid_ids = [
        "@alice:matrix.org",
        "@bob.example:matrix.org", 
        "@user_with.underscores:matrix.org",
        "@user-with-dashes:matrix.org",
        "@user123:matrix.org"
    ]
    
    for user_id in valid_ids:
        assert _MATRIX_USER_ID_RE.match(user_id), f"Should match: {user_id}"
    
    # Invalid user IDs
    invalid_ids = [
        "alice:matrix.org",  # Missing @
        "@alice",  # Missing domain
        "@alice:localhost",  # Invalid TLD
        "@alice:matrix",  # Missing TLD
        "@alice:matrix.",  # Incomplete TLD
        "@alice:matrix.org:",  # Trailing colon
        "",  # Empty
        "@@alice:matrix.org",  # Double @
        "@alice@@matrix.org"  # Double @
    ]
    
    for user_id in invalid_ids:
        assert not _MATRIX_USER_ID_RE.match(user_id), f"Should not match: {user_id}"


def test_validate_matrix_user_ids():
    """Test user ID validation function."""
    from app.api.v1.endpoints.exchange import _validate_matrix_user_ids
    
    # Valid participant list
    _validate_matrix_user_ids(["@alice:matrix.org", "@bob:matrix.org"])
    
    # Empty list should raise 422
    with pytest.raises(Exception) as exc_info:
        _validate_matrix_user_ids([])
    assert "must not be empty" in str(exc_info.value)
    
    # Invalid user ID should raise 422
    with pytest.raises(Exception) as exc_info:
        _validate_matrix_user_ids(["invalid-user-id"])
    assert "Invalid Matrix user ID format" in str(exc_info.value)


def test_matrix_client_settings_validation():
    """Test that client validates settings."""
    with patch('app.integrations.matrix.client.settings') as mock_settings:
        # Missing homeserver should still allow initialization
        # (actual validation happens at runtime)
        mock_settings.MATRIX_HOMESERVER_URL = ""
        mock_settings.MATRIX_ACCESS_TOKEN = ""
        mock_settings.MATRIX_DEVICE_ID = ""
        
        client = MatrixClient()
        assert client._client is None


def test_matrix_client_logging():
    """Test that client has proper logging configured."""
    from app.integrations.matrix.client import logger
    assert logger.name == "app.integrations.matrix.client"
    assert logger.level > 0


def test_matrix_client_documentation():
    """Test that client has proper docstrings."""
    from app.integrations.matrix.client import MatrixClient
    
    assert MatrixClient.__doc__ is not None
    assert "Matrix Protocol Client" in MatrixClient.__doc__
    
    assert MatrixClient.create_secure_room.__doc__ is not None
    assert "Create encrypted Matrix room" in MatrixClient.create_secure_room.__doc__
    
    assert MatrixClient.send_document.__doc__ is not None
    assert "Upload document to Matrix room" in MatrixClient.send_document.__doc__
    
    assert MatrixClient.get_room_events.__doc__ is not None
    assert "Retrieve room events" in MatrixClient.get_room_events.__doc__


def test_matrix_client_error_documentation():
    """Test that custom error has proper documentation."""
    from app.integrations.matrix.client import MatrixClientError
    
    assert MatrixClientError.__doc__ is not None
    assert "Matrix operation fails" in MatrixClientError.__doc__


def test_matrix_client_feature_flag_compatibility():
    """Test that client works with feature flags."""
    with patch('app.integrations.matrix.client.settings') as mock_settings:
        # Test with feature disabled
        mock_settings.ENABLE_MATRIX_EXCHANGE = False
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "test-device"
        
        # Client should still initialize (feature flag checked at runtime)
        client = MatrixClient()
        assert client._client is None


def test_matrix_client_gdpr_compliance():
    """Test GDPR-related aspects of client."""
    from app.integrations.matrix.client import MatrixClient
    
    # Check that sensitive methods have GDPR notes
    doc = MatrixClient.send_document.__doc__
    assert "GDPR" in doc or "NEVER log" in doc or "doc_bytes" in doc
    
    # Client should not store sensitive data
    client = MatrixClient()
    assert not hasattr(client, '_documents')
    assert not hasattr(client, '_file_cache')
