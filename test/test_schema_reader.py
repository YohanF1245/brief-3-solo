import pytest
from unittest.mock import patch, MagicMock
from schema_reader import get_schema


class TestGetSchema:
    @patch('schema_reader.get_connection')
    def test_get_schema_success(self, mock_get_connection):
        """Test successful schema retrieval"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value = mock_cur
        
        # Mock table names
        mock_cur.fetchall.side_effect = [
            [("table1",), ("table2",)],  # tables
            [("table1", "col1"), ("table1", "col2"), ("table2", "col1")],  # columns
            [("table1", "id")],  # primary keys
            [("table2", "table1_id", "table1", "id")]  # foreign keys
        ]
        mock_get_connection.return_value = mock_conn
        
        tables, columns, pks, fks = get_schema()
        
        assert tables == ["table1", "table2"]
        assert len(columns) == 3
        assert pks == [("table1", "id")]
        assert fks == [("table2", "table1_id", "table1", "id")]
        assert mock_cur.execute.call_count == 4
        mock_cur.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('schema_reader.get_connection')
    def test_get_schema_empty_database(self, mock_get_connection):
        """Test schema retrieval with empty database"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value = mock_cur
        
        mock_cur.fetchall.side_effect = [
            [],  # no tables
            [],  # no columns
            [],  # no primary keys
            []   # no foreign keys
        ]
        mock_get_connection.return_value = mock_conn
        
        tables, columns, pks, fks = get_schema()
        
        assert tables == []
        assert columns == []
        assert pks == []
        assert fks == []

    @patch('schema_reader.get_connection')
    def test_get_schema_connection_error(self, mock_get_connection):
        """Test schema retrieval with connection error"""
        import psycopg2
        mock_get_connection.side_effect = psycopg2.OperationalError("Connection failed")
        
        with pytest.raises(psycopg2.OperationalError):
            get_schema()

    @patch('schema_reader.get_connection')
    def test_get_schema_multiple_primary_keys(self, mock_get_connection):
        """Test schema retrieval with composite primary keys"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value = mock_cur
        
        mock_cur.fetchall.side_effect = [
            [("table1",)],
            [("table1", "col1"), ("table1", "col2")],
            [("table1", "col1"), ("table1", "col2")],  # composite PK
            []
        ]
        mock_get_connection.return_value = mock_conn
        
        tables, columns, pks, fks = get_schema()
        
        assert len(pks) == 2
        assert ("table1", "col1") in pks
        assert ("table1", "col2") in pks

