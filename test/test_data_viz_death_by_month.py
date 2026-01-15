import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from datetime import date
from data_viz_request.death_by_month import get_death_by_month


class TestGetDeathByMonth:
    @patch('data_viz_request.death_by_month.get_connection')
    def test_get_death_by_month_success(self, mock_get_connection):
        """Test successful death by month retrieval"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (5, date(2023, 1, 1)),
            (3, date(2023, 2, 1)),
            (7, date(2023, 3, 1))
        ]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_death_by_month()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3
        assert 'nombre_personnes_decedees' in result.columns
        assert 'month' in result.columns
        
        assert result.iloc[0]['nombre_personnes_decedees'] == 5
        assert result.iloc[0]['month'] == date(2023, 1, 1)
        
        mock_cur.execute.assert_called_once()
        mock_cur.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('data_viz_request.death_by_month.get_connection')
    def test_get_death_by_month_with_nulls(self, mock_get_connection):
        """Test death by month with null values that get dropped"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (5, date(2023, 1, 1)),
            (None, None),  # This should be dropped
            (7, date(2023, 3, 1))
        ]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_death_by_month()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2  # Null row should be dropped
        assert result.iloc[0]['nombre_personnes_decedees'] == 5
        assert result.iloc[1]['nombre_personnes_decedees'] == 7

    @patch('data_viz_request.death_by_month.get_connection')
    def test_get_death_by_month_empty(self, mock_get_connection):
        """Test death by month with empty results"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = []
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_death_by_month()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0

    @patch('data_viz_request.death_by_month.get_connection')
    def test_get_death_by_month_connection_error(self, mock_get_connection):
        """Test death by month with connection error"""
        import psycopg2
        mock_get_connection.side_effect = psycopg2.OperationalError("Connection failed")
        
        with pytest.raises(psycopg2.OperationalError):
            get_death_by_month()



