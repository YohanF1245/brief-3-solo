import pytest
from unittest.mock import patch, MagicMock
import psycopg2
from db_connect import get_connection


class TestGetConnection:
    @patch('db_connect.psycopg2.connect')
    def test_get_connection_success(self, mock_connect):
        """Test successful database connection"""
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn
        
        result = get_connection()
        
        mock_connect.assert_called_once_with(
            host="postgres",
            port=5432,
            user="postgres",
            password="postgres",
            dbname="postgres"
        )
        assert result == mock_conn

    @patch('db_connect.psycopg2.connect')
    def test_get_connection_failure(self, mock_connect):
        """Test database connection failure"""
        mock_connect.side_effect = psycopg2.OperationalError("Connection failed")
        
        with pytest.raises(psycopg2.OperationalError):
            get_connection()
        
        mock_connect.assert_called_once()

