import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from data_viz_request.meteo_death_influence import get_meteo_death_influence


class TestGetMeteoDeathInfluence:
    @patch('data_viz_request.meteo_death_influence.get_connection')
    def test_get_meteo_death_influence_success(self, mock_get_connection):
        """Test successful meteo death influence retrieval"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (1, 3, 2),
            (2, 5, 1),
            (3, 4, 0)
        ]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_meteo_death_influence()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3
        assert 'operation_id' in result.columns
        assert 'vent_force' in result.columns
        assert 'nombre_personnes_decedees' in result.columns
        
        assert result.iloc[0]['operation_id'] == 1
        assert result.iloc[0]['vent_force'] == 3
        assert result.iloc[0]['nombre_personnes_decedees'] == 2
        
        mock_cur.execute.assert_called_once()
        mock_cur.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('data_viz_request.meteo_death_influence.get_connection')
    def test_get_meteo_death_influence_with_nulls(self, mock_get_connection):
        """Test meteo death influence with null values that get dropped"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = [
            (1, 3, 2),
            (None, None, None),  # This should be dropped
            (3, 4, 0)
        ]
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_meteo_death_influence()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2  # Null row should be dropped

    @patch('data_viz_request.meteo_death_influence.get_connection')
    def test_get_meteo_death_influence_empty(self, mock_get_connection):
        """Test meteo death influence with empty results"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_cur.fetchall.return_value = []
        mock_conn.cursor.return_value = mock_cur
        mock_get_connection.return_value = mock_conn
        
        result = get_meteo_death_influence()
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0

    @patch('data_viz_request.meteo_death_influence.get_connection')
    def test_get_meteo_death_influence_connection_error(self, mock_get_connection):
        """Test meteo death influence with connection error"""
        import psycopg2
        mock_get_connection.side_effect = psycopg2.OperationalError("Connection failed")
        
        with pytest.raises(psycopg2.OperationalError):
            get_meteo_death_influence()



