import pytest
from unittest.mock import patch, MagicMock, mock_open
from create_db import run_sql_file


class TestRunSqlFile:
    @patch('create_db.get_connection')
    @patch('builtins.open', new_callable=mock_open, read_data="CREATE TABLE test (id INT);")
    def test_run_sql_file_success(self, mock_file, mock_get_connection):
        """Test successful SQL file execution"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        run_sql_file("schema.sql")
        
        mock_file.assert_called_once_with("schema.sql", "r", encoding="utf-8")
        mock_get_connection.assert_called_once()
        assert mock_conn.autocommit is True
        mock_cur.execute.assert_called_once_with("CREATE TABLE test (id INT);")
        mock_cur.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('create_db.get_connection')
    @patch('builtins.open', side_effect=FileNotFoundError("File not found"))
    def test_run_sql_file_file_not_found(self, mock_file, mock_get_connection):
        """Test SQL file execution with file not found"""
        with pytest.raises(FileNotFoundError):
            run_sql_file("nonexistent.sql")
        
        mock_file.assert_called_once()
        mock_get_connection.assert_not_called()

    @patch('create_db.get_connection')
    @patch('builtins.open', new_callable=mock_open, read_data="INVALID SQL;")
    def test_run_sql_file_sql_error(self, mock_file, mock_get_connection):
        """Test SQL file execution with SQL error"""
        import psycopg2
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.execute.side_effect = psycopg2.ProgrammingError("SQL syntax error")
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        with pytest.raises(psycopg2.ProgrammingError):
            run_sql_file("schema.sql")
        
        mock_cur.execute.assert_called_once()
        # When an error occurs, close() is not called because exception is raised before
        mock_cur.close.assert_not_called()
        mock_conn.close.assert_not_called()

