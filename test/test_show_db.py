import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from show_db import list_tables, load_table


class TestListTables:
    @patch('show_db.get_connection')
    def test_list_tables_success(self, mock_get_connection):
        """Test successful table listing"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [("table1",), ("table2",), ("table3",)]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = list_tables()
        
        assert result == ["table1", "table2", "table3"]
        mock_cur.execute.assert_called_once()
        mock_cur.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('show_db.get_connection')
    def test_list_tables_empty(self, mock_get_connection):
        """Test table listing with no tables"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = []
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = list_tables()
        
        assert result == []
        mock_cur.execute.assert_called_once()

    @patch('show_db.get_connection')
    def test_list_tables_connection_error(self, mock_get_connection):
        """Test table listing with connection error"""
        import psycopg2
        mock_get_connection.side_effect = psycopg2.OperationalError("Connection failed")
        
        with pytest.raises(psycopg2.OperationalError):
            list_tables()


class TestLoadTable:
    @patch('show_db.get_connection')
    @patch('show_db.pd.read_sql')
    def test_load_table_success(self, mock_read_sql, mock_get_connection):
        """Test successful table loading"""
        mock_conn = MagicMock()
        mock_get_connection.return_value = mock_conn
        expected_df = pd.DataFrame({"id": [1, 2], "name": ["a", "b"]})
        mock_read_sql.return_value = expected_df
        
        result = load_table("test_table", limit=100)
        
        mock_read_sql.assert_called_once_with(
            'SELECT * FROM "test_table" LIMIT %s',
            mock_conn,
            params=[100]
        )
        pd.testing.assert_frame_equal(result, expected_df)
        mock_conn.close.assert_called_once()

    @patch('show_db.get_connection')
    @patch('show_db.pd.read_sql')
    def test_load_table_default_limit(self, mock_read_sql, mock_get_connection):
        """Test table loading with default limit"""
        mock_conn = MagicMock()
        mock_get_connection.return_value = mock_conn
        expected_df = pd.DataFrame({"id": [1]})
        mock_read_sql.return_value = expected_df
        
        result = load_table("test_table")
        
        mock_read_sql.assert_called_once_with(
            'SELECT * FROM "test_table" LIMIT %s',
            mock_conn,
            params=[1000]
        )
        pd.testing.assert_frame_equal(result, expected_df)

    @patch('show_db.get_connection')
    @patch('show_db.pd.read_sql')
    def test_load_table_sql_error(self, mock_read_sql, mock_get_connection):
        """Test table loading with SQL error"""
        import psycopg2
        mock_conn = MagicMock()
        mock_get_connection.return_value = mock_conn
        mock_read_sql.side_effect = psycopg2.ProgrammingError("Table does not exist")
        
        with pytest.raises(psycopg2.ProgrammingError):
            load_table("nonexistent_table")
        
        # When an error occurs, close() is not called because exception is raised before
        mock_conn.close.assert_not_called()

