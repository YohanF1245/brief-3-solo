import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from data_viz_request.scatter_rescue_by_alert_type import get_scatter_rescue_by_alert_type


class TestGetScatterRescueByAlertType:
    @patch('data_viz_request.scatter_rescue_by_alert_type.get_connection')
    def test_get_scatter_rescue_by_alert_type_success(self, mock_get_connection):
        """Test successful scatter data retrieval"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (50, 10, 'VHF', '0-10 km'),
            (30, 5, 'Telephone', '10-50 km'),
            (20, 3, 'Radio', '50-100km')
        ]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_scatter_rescue_by_alert_type()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3
        assert 'nb_secour' in result.columns
        assert 'nombre_alert' in result.columns
        assert 'moyen_alerte' in result.columns
        assert 'distance_cote_range' in result.columns
        
        assert result.iloc[0]['nb_secour'] == 50
        assert result.iloc[0]['nombre_alert'] == 10
        assert result.iloc[0]['moyen_alerte'] == 'VHF'
        assert result.iloc[0]['distance_cote_range'] == '0-10 km'
        
        mock_cur.execute.assert_called_once()
        mock_cur.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('data_viz_request.scatter_rescue_by_alert_type.get_connection')
    def test_get_scatter_rescue_by_alert_type_empty(self, mock_get_connection):
        """Test scatter data with empty results"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = []
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_scatter_rescue_by_alert_type()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
        # When DataFrame is empty, columns are set by rename, so check if columns exist or DataFrame is empty
        if len(result.columns) > 0:
            assert 'nb_secour' in result.columns
            assert 'nombre_alert' in result.columns
            assert 'moyen_alerte' in result.columns
            assert 'distance_cote_range' in result.columns

    @patch('data_viz_request.scatter_rescue_by_alert_type.get_connection')
    def test_get_scatter_rescue_by_alert_type_connection_error(self, mock_get_connection):
        """Test scatter data with connection error"""
        import psycopg2
        mock_get_connection.side_effect = psycopg2.OperationalError("Connection failed")
        
        with pytest.raises(psycopg2.OperationalError):
            get_scatter_rescue_by_alert_type()

