import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from data_viz_request.metrics_cards import get_metrics_cards


class TestGetMetricsCards:
    @patch('data_viz_request.metrics_cards.get_connection')
    def test_get_metrics_cards_success(self, mock_get_connection):
        """Test successful metrics cards retrieval"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [(
            100,  # nombre_personnes_secourues
            10,   # nombre_personnes_decedees
            150,  # nombre_personnes_impliquees
            20,   # nombre_personnes_blessees
            5,    # nombre_personnes_disparues
            50    # nombre_evenements
        )]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_metrics_cards()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1
        assert result.iloc[0]['nombre_personnes_secourues'] == 100
        assert result.iloc[0]['nombre_personnes_decedees'] == 10
        assert result.iloc[0]['nombre_personnes_impliquees'] == 150
        assert result.iloc[0]['nombre_personnes_blessees'] == 20
        assert result.iloc[0]['nombre_personnes_disparues'] == 5
        assert result.iloc[0]['nombre_evenements'] == 50
        
        mock_cur.execute.assert_called_once()
        mock_cur.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('data_viz_request.metrics_cards.get_connection')
    def test_get_metrics_cards_zero_values(self, mock_get_connection):
        """Test metrics cards with zero values"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [(0, 0, 0, 0, 0, 0)]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_metrics_cards()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 1
        assert result.iloc[0]['nombre_personnes_secourues'] == 0
        assert result.iloc[0]['nombre_evenements'] == 0

    @patch('data_viz_request.metrics_cards.get_connection')
    def test_get_metrics_cards_connection_error(self, mock_get_connection):
        """Test metrics cards with connection error"""
        import psycopg2
        mock_get_connection.side_effect = psycopg2.OperationalError("Connection failed")
        
        with pytest.raises(psycopg2.OperationalError):
            get_metrics_cards()

    @patch('data_viz_request.metrics_cards.get_connection')
    def test_get_metrics_cards_sql_error(self, mock_get_connection):
        """Test metrics cards with SQL error"""
        import psycopg2
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.execute.side_effect = psycopg2.ProgrammingError("SQL error")
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        with pytest.raises(psycopg2.ProgrammingError):
            get_metrics_cards()



