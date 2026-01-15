import pytest
from unittest.mock import patch, MagicMock, call
import pandas as pd
from db_insertion import insert_df, load_to_db, PKEYS, INSERT_ORDER


class TestInsertDf:
    @patch('db_insertion.execute_values')
    def test_insert_df_success(self, mock_execute_values):
        """Test successful DataFrame insertion"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cur
        
        df = pd.DataFrame({
            'temps_id': [1, 2, 3],
            'date_jour': ['2023-01-01', '2023-01-02', '2023-01-03'],
            'annee': [2023, 2023, 2023]
        })
        
        result = insert_df(mock_conn, 'dim_temps', df)
        
        assert result == 3
        mock_cur.execute.assert_not_called()  # execute_values is used instead
        mock_execute_values.assert_called_once()
        mock_conn.commit.assert_called_once()
        
        # Check SQL structure
        call_args = mock_execute_values.call_args
        sql = call_args[0][1]
        assert 'INSERT INTO dim_temps' in sql
        assert 'temps_id' in sql
        assert 'ON CONFLICT (temps_id) DO NOTHING' in sql

    def test_insert_df_empty(self):
        """Test insertion with empty DataFrame"""
        mock_conn = MagicMock()
        df = pd.DataFrame()
        
        result = insert_df(mock_conn, 'dim_temps', df)
        
        assert result == 0
        mock_conn.cursor.assert_not_called()
        mock_conn.commit.assert_not_called()

    @patch('db_insertion.execute_values')
    def test_insert_df_with_nulls(self, mock_execute_values):
        """Test insertion with null values"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cur
        
        df = pd.DataFrame({
            'lieu_id': [1, 2, 3],
            'departement': ['A', None, 'C'],
            'latitude': [45.0, None, 46.0]
        })
        
        result = insert_df(mock_conn, 'dim_lieu', df)
        
        assert result == 3
        mock_execute_values.assert_called_once()
        
        # Check that None values are passed correctly
        values = mock_execute_values.call_args[0][2]
        assert len(values) == 3
        assert values[0][1] == 'A'
        assert values[1][1] is None  # NaN converted to None
        assert values[2][1] == 'C'

    @patch('db_insertion.execute_values')
    def test_insert_df_all_tables(self, mock_execute_values):
        """Test insertion for all table types"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cur
        
        for table in PKEYS.keys():
            df = pd.DataFrame({PKEYS[table]: [1, 2]})
            result = insert_df(mock_conn, table, df)
            assert result == 2
            
            # Check that correct primary key is used
            call_args = mock_execute_values.call_args
            sql = call_args[0][1]
            assert f'ON CONFLICT ({PKEYS[table]}) DO NOTHING' in sql

    @patch('db_insertion.execute_values')
    def test_insert_df_page_size(self, mock_execute_values):
        """Test that page_size is set correctly"""
        mock_conn = MagicMock()
        mock_cur = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cur
        
        df = pd.DataFrame({'temps_id': list(range(2500))})
        
        insert_df(mock_conn, 'dim_temps', df)
        
        call_args = mock_execute_values.call_args
        assert call_args[1]['page_size'] == 1000


class TestLoadToDb:
    @patch('db_insertion.get_connection')
    @patch('db_insertion.insert_df')
    def test_load_to_db_success(self, mock_insert_df, mock_get_connection):
        """Test successful loading to database"""
        mock_conn = MagicMock()
        mock_get_connection.return_value = mock_conn
        
        normalized = {
            'dim_temps': pd.DataFrame({'temps_id': [1, 2]}),
            'dim_lieu': pd.DataFrame({'lieu_id': [1]}),
            'dim_meteo': pd.DataFrame({'meteo_id': [1]}),
            'dim_evenement': pd.DataFrame({'evenement_id': [1]}),
            'dim_contexte': pd.DataFrame({'contexte_id': [1]}),
            'dim_flotteur': pd.DataFrame({'flotteur_id': [1]}),
            'fact_operation': pd.DataFrame({'operation_id': [1]})
        }
        
        mock_insert_df.side_effect = [2, 1, 1, 1, 1, 1, 1]
        
        result = load_to_db(normalized)
        
        assert len(result) == len(INSERT_ORDER)
        assert mock_insert_df.call_count == len(INSERT_ORDER)
        mock_conn.close.assert_called_once()
        
        # Check that tables are inserted in correct order
        call_order = [call[0][1] for call in mock_insert_df.call_args_list]
        assert call_order == INSERT_ORDER

    @patch('db_insertion.get_connection')
    @patch('db_insertion.insert_df')
    def test_load_to_db_with_progress(self, mock_insert_df, mock_get_connection):
        """Test loading with progress callback"""
        mock_conn = MagicMock()
        mock_get_connection.return_value = mock_conn
        mock_progress = MagicMock()
        
        normalized = {
            table: pd.DataFrame({PKEYS[table]: [1]})
            for table in INSERT_ORDER
        }
        
        mock_insert_df.side_effect = [1] * len(INSERT_ORDER)
        
        result = load_to_db(normalized, mock_progress)
        
        assert mock_progress.progress.call_count == len(INSERT_ORDER)
        
        # Check progress calls
        for i, table in enumerate(INSERT_ORDER):
            call_args = mock_progress.progress.call_args_list[i]
            assert call_args[0][0] == (i + 1) / len(INSERT_ORDER)
            assert table in call_args[0][1]

    @patch('db_insertion.get_connection')
    @patch('db_insertion.insert_df')
    def test_load_to_db_empty_tables(self, mock_insert_df, mock_get_connection):
        """Test loading with some empty tables"""
        mock_conn = MagicMock()
        mock_get_connection.return_value = mock_conn
        
        normalized = {
            'dim_temps': pd.DataFrame({'temps_id': [1]}),
            'dim_lieu': pd.DataFrame(),
            'dim_meteo': pd.DataFrame({'meteo_id': [1]}),
            'dim_evenement': pd.DataFrame(),
            'dim_contexte': pd.DataFrame({'contexte_id': [1]}),
            'dim_flotteur': pd.DataFrame(),
            'fact_operation': pd.DataFrame({'operation_id': [1]})
        }
        
        mock_insert_df.side_effect = [1, 0, 1, 0, 1, 0, 1]
        
        result = load_to_db(normalized)
        
        assert result['dim_temps'] == 1
        assert result['dim_lieu'] == 0
        assert result['dim_meteo'] == 1
        assert result['dim_evenement'] == 0
        assert result['dim_contexte'] == 1
        assert result['dim_flotteur'] == 0
        assert result['fact_operation'] == 1

    @patch('db_insertion.get_connection')
    @patch('db_insertion.insert_df')
    def test_load_to_db_connection_error(self, mock_insert_df, mock_get_connection):
        """Test loading with connection error"""
        import psycopg2
        mock_get_connection.side_effect = psycopg2.OperationalError("Connection failed")
        
        normalized = {
            table: pd.DataFrame({PKEYS[table]: [1]})
            for table in INSERT_ORDER
        }
        
        with pytest.raises(psycopg2.OperationalError):
            load_to_db(normalized)



