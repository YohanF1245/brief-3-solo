import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from data_viz_request.operation_map import get_operations_coordinates


class TestGetOperationsCoordinates:
    @patch('data_viz_request.operation_map.get_connection')
    def test_get_operations_coordinates_success(self, mock_get_connection):
        """Test successful operations coordinates retrieval"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (-4.5, 48.0),
            (-5.0, 47.5),
            (-3.0, 46.0)
        ]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_operations_coordinates()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3
        assert 'longitude' in result.columns
        assert 'latitude' in result.columns
        
        assert result.iloc[0]['longitude'] == -4.5
        assert result.iloc[0]['latitude'] == 48.0
        
        mock_cur.execute.assert_called_once()
        mock_cur.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('data_viz_request.operation_map.get_connection')
    def test_get_operations_coordinates_with_nulls(self, mock_get_connection):
        """Test operations coordinates with null values that get dropped"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (-4.5, 48.0),
            (None, None),  # This should be dropped
            (-3.0, 46.0)
        ]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_operations_coordinates()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2  # Null row should be dropped
        assert result.index.tolist() == [0, 1]  # Index should be reset

    @patch('data_viz_request.operation_map.get_connection')
    def test_get_operations_coordinates_empty(self, mock_get_connection):
        """Test operations coordinates with empty results"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = []
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_operations_coordinates()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
        assert 'longitude' in result.columns
        assert 'latitude' in result.columns

    @patch('data_viz_request.operation_map.get_connection')
    def test_get_operations_coordinates_connection_error(self, mock_get_connection):
        """Test operations coordinates with connection error"""
        import psycopg2
        mock_get_connection.side_effect = psycopg2.OperationalError("Connection failed")
        
        with pytest.raises(psycopg2.OperationalError):
            get_operations_coordinates()



