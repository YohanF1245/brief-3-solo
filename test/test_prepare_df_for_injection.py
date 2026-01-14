import pytest
from unittest.mock import patch, MagicMock, mock_open
import pandas as pd
import os
from prepare_df_for_injection import (
    prepare_df_for_injection,
    normalize_join_col,
    normalize_df_for_join,
    denormalize_after_join,
    MR_PROPRE
)


class TestNormalizeJoinCol:
    def test_normalize_join_col_numeric(self):
        """Test normalization of numeric column"""
        s = pd.Series([1, 2, None, 4])
        result = normalize_join_col(s)
        assert result.iloc[0] == 1
        assert result.iloc[1] == 2
        assert result.iloc[2] == MR_PROPRE
        assert result.iloc[3] == 4

    def test_normalize_join_col_bool(self):
        """Test normalization of boolean column"""
        # Series with None is detected as object, not bool
        s = pd.Series([True, False, None])
        result = normalize_join_col(s)
        assert result.iloc[0] == True
        assert result.iloc[1] == False
        # When None is present, pandas detects as object, so uses MR_PROPRE
        assert result.iloc[2] == MR_PROPRE
    
    def test_normalize_join_col_bool_pure(self):
        """Test normalization of pure boolean column without None"""
        s = pd.Series([True, False, True], dtype=bool)
        result = normalize_join_col(s)
        assert result.iloc[0] == True
        assert result.iloc[1] == False
        assert result.iloc[2] == True

    def test_normalize_join_col_string(self):
        """Test normalization of string column"""
        s = pd.Series(['a', 'b', None, 'c'])
        result = normalize_join_col(s)
        expected = pd.Series(['a', 'b', MR_PROPRE, 'c'])
        pd.testing.assert_series_equal(result, expected)

    def test_normalize_join_col_no_nulls(self):
        """Test normalization with no null values"""
        s = pd.Series([1, 2, 3])
        result = normalize_join_col(s)
        pd.testing.assert_series_equal(result, s)


class TestNormalizeDfForJoin:
    def test_normalize_df_for_join(self):
        """Test dataframe normalization for join"""
        df = pd.DataFrame({
            'col1': [1, 2, None],
            'col2': ['a', None, 'c'],
            'col3': [True, False, None]  # With None, detected as object
        })
        result = normalize_df_for_join(df, ['col1', 'col2', 'col3'])
        
        assert result['col1'].iloc[2] == MR_PROPRE
        assert result['col2'].iloc[1] == MR_PROPRE
        # col3 with None is detected as object, so uses MR_PROPRE
        assert result['col3'].iloc[2] == MR_PROPRE

    def test_normalize_df_for_join_subset_cols(self):
        """Test normalization with subset of columns"""
        df = pd.DataFrame({
            'col1': [1, None, 3],
            'col2': ['a', 'b', 'c']
        })
        result = normalize_df_for_join(df, ['col1'])
        
        assert result['col1'].iloc[1] == MR_PROPRE
        assert 'col2' not in result.columns


class TestDenormalizeAfterJoin:
    def test_denormalize_after_join(self):
        """Test denormalization after join"""
        df = pd.DataFrame({
            'col1': [1, 2, MR_PROPRE, 4],
            'col2': ['a', MR_PROPRE, 'c', 'd']
        })
        result = denormalize_after_join(df)
        
        assert pd.isna(result['col1'].iloc[2])
        assert pd.isna(result['col2'].iloc[1])
        assert result['col1'].iloc[0] == 1
        assert result['col2'].iloc[0] == 'a'


class TestPrepareDfForInjection:
    @patch('prepare_df_for_injection.get_schema')
    @patch('prepare_df_for_injection.load_csv')
    @patch('prepare_df_for_injection.os.listdir')
    def test_prepare_df_for_injection_basic(self, mock_listdir, mock_load_csv, mock_get_schema):
        """Test basic dataframe preparation"""
        # Mock CSV files
        mock_listdir.return_value = ['data_1.csv', 'data_2.csv', 'data_3.csv', 'data_4.csv']
        
        # Mock dataframes
        df1 = pd.DataFrame({
            'operation_id': [1, 2, 3],
            'jour': ['2023-01-01', '2023-01-02', '2023-01-03'],
            'cross': ['CROSS1', 'CROSS2', 'CROSS1']
        })
        df2 = pd.DataFrame({
            'operation_id': [1, 2, 3],
            'departement': ['13', '75', '13']
        })
        df3 = pd.DataFrame({
            'operation_id': [1, 2, 3],
            'vent_force': [5, 6, 7]
        })
        df4 = pd.DataFrame({
            'operation_id': [1, 2, 3],
            'type_operation': ['OP1', 'OP2', 'OP1']
        })
        
        mock_load_csv.side_effect = [df1, df2, df3, df4]
        
        # Mock schema
        tables = ['dim_temps', 'dim_lieu', 'dim_meteo', 'dim_evenement', 'fact_operation']
        columns = [
            ('dim_temps', 'temps_id'), ('dim_temps', 'date_jour'), ('dim_temps', 'jour'),
            ('dim_lieu', 'lieu_id'), ('dim_lieu', 'departement'),
            ('dim_meteo', 'meteo_id'), ('dim_meteo', 'vent_force'),
            ('dim_evenement', 'evenement_id'), ('dim_evenement', 'type_operation'),
            ('fact_operation', 'operation_id'), ('fact_operation', 'temps_id'),
            ('fact_operation', 'lieu_id'), ('fact_operation', 'meteo_id'),
            ('fact_operation', 'evenement_id')
        ]
        pks = [
            ('dim_temps', 'temps_id'), ('dim_lieu', 'lieu_id'),
            ('dim_meteo', 'meteo_id'), ('dim_evenement', 'evenement_id'),
            ('fact_operation', 'operation_id')
        ]
        fks = []
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        result = prepare_df_for_injection()
        
        assert 'dim_temps' in result
        assert 'dim_lieu' in result
        assert 'dim_meteo' in result
        assert 'dim_evenement' in result
        assert 'fact_operation' in result
        assert len(result['fact_operation']) == 3

    @patch('prepare_df_for_injection.get_schema')
    @patch('prepare_df_for_injection.load_csv')
    @patch('prepare_df_for_injection.os.listdir')
    def test_prepare_df_for_injection_with_duplicates(self, mock_listdir, mock_load_csv, mock_get_schema):
        """Test preparation with duplicate dimension values"""
        mock_listdir.return_value = ['data_1.csv', 'data_2.csv']
        
        df1 = pd.DataFrame({
            'operation_id': [1, 2, 3],
            'jour': ['2023-01-01', '2023-01-01', '2023-01-02'],
            'cross': ['CROSS1', 'CROSS1', 'CROSS2']
        })
        df2 = pd.DataFrame({
            'operation_id': [1, 2, 3],
            'departement': ['13', '13', '75']
        })
        
        mock_load_csv.side_effect = [df1, df2]
        
        tables = ['dim_temps', 'dim_lieu', 'fact_operation']
        columns = [
            ('dim_temps', 'temps_id'), ('dim_temps', 'date_jour'),
            ('dim_lieu', 'lieu_id'), ('dim_lieu', 'departement'),
            ('fact_operation', 'operation_id'), ('fact_operation', 'temps_id'),
            ('fact_operation', 'lieu_id')
        ]
        pks = [
            ('dim_temps', 'temps_id'), ('dim_lieu', 'lieu_id'),
            ('fact_operation', 'operation_id')
        ]
        fks = []
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        result = prepare_df_for_injection()
        
        # Should have unique dimension values
        assert len(result['dim_temps']) == 2  # Two unique dates
        assert len(result['dim_lieu']) == 2  # Two unique departments
        assert len(result['fact_operation']) == 3

    @patch('prepare_df_for_injection.get_schema')
    @patch('prepare_df_for_injection.load_csv')
    @patch('prepare_df_for_injection.os.listdir')
    def test_prepare_df_for_injection_dim_temps_typing(self, mock_listdir, mock_load_csv, mock_get_schema):
        """Test dim_temps datetime conversion"""
        mock_listdir.return_value = ['data_1.csv']
        
        df1 = pd.DataFrame({
            'operation_id': [1, 2],
            'jour': ['2023-01-01', '2023-01-02'],
            'cross': ['CROSS1', 'CROSS2']
        })
        
        mock_load_csv.return_value = df1
        
        tables = ['dim_temps', 'fact_operation']
        columns = [
            ('dim_temps', 'temps_id'), ('dim_temps', 'date_jour'),
            ('dim_temps', 'jour'), ('dim_temps', 'est_weekend'),
            ('fact_operation', 'operation_id'), ('fact_operation', 'temps_id')
        ]
        pks = [('dim_temps', 'temps_id'), ('fact_operation', 'operation_id')]
        fks = []
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        result = prepare_df_for_injection()
        
        # Check that date_jour is datetime
        assert pd.api.types.is_datetime64_any_dtype(result['dim_temps']['date_jour'])
        # Check that jour is extracted (can be int32, int64, etc.)
        if 'jour' in result['dim_temps'].columns:
            assert pd.api.types.is_integer_dtype(result['dim_temps']['jour'])

    @patch('prepare_df_for_injection.get_schema')
    @patch('prepare_df_for_injection.load_csv')
    @patch('prepare_df_for_injection.os.listdir')
    def test_prepare_df_for_injection_empty_dim_cols(self, mock_listdir, mock_load_csv, mock_get_schema):
        """Test preparation with dimension table having no matching columns"""
        mock_listdir.return_value = ['data_1.csv']
        
        df1 = pd.DataFrame({
            'operation_id': [1, 2],
            'jour': ['2023-01-01', '2023-01-02']
        })
        
        mock_load_csv.return_value = df1
        
        tables = ['dim_temps', 'dim_lieu', 'fact_operation']
        columns = [
            ('dim_temps', 'temps_id'), ('dim_temps', 'date_jour'),
            ('dim_lieu', 'lieu_id'), ('dim_lieu', 'departement'),  # departement not in df
            ('fact_operation', 'operation_id')
        ]
        pks = [
            ('dim_temps', 'temps_id'), ('dim_lieu', 'lieu_id'),
            ('fact_operation', 'operation_id')
        ]
        fks = []
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        result = prepare_df_for_injection()
        
        # dim_lieu should be skipped if no columns match
        assert 'dim_temps' in result
        assert 'fact_operation' in result

    @patch('prepare_df_for_injection.get_schema')
    @patch('prepare_df_for_injection.load_csv')
    @patch('prepare_df_for_injection.os.listdir')
    def test_prepare_df_for_injection_foreign_keys(self, mock_listdir, mock_load_csv, mock_get_schema):
        """Test that foreign keys are properly injected"""
        mock_listdir.return_value = ['data_1.csv', 'data_2.csv']
        
        df1 = pd.DataFrame({
            'operation_id': [1, 2],
            'jour': ['2023-01-01', '2023-01-02'],
            'cross': ['CROSS1', 'CROSS2']
        })
        df2 = pd.DataFrame({
            'operation_id': [1, 2],
            'departement': ['13', '75']
        })
        
        mock_load_csv.side_effect = [df1, df2]
        
        tables = ['dim_temps', 'dim_lieu', 'fact_operation']
        columns = [
            ('dim_temps', 'temps_id'), ('dim_temps', 'date_jour'),
            ('dim_lieu', 'lieu_id'), ('dim_lieu', 'departement'),
            ('fact_operation', 'operation_id'), ('fact_operation', 'temps_id'),
            ('fact_operation', 'lieu_id')
        ]
        pks = [
            ('dim_temps', 'temps_id'), ('dim_lieu', 'lieu_id'),
            ('fact_operation', 'operation_id')
        ]
        fks = []
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        result = prepare_df_for_injection()
        
        # Check that foreign keys are in fact_operation
        assert 'temps_id' in result['fact_operation'].columns
        assert 'lieu_id' in result['fact_operation'].columns
        # Check that IDs are valid (greater than 0)
        assert all(result['fact_operation']['temps_id'] > 0)
        assert all(result['fact_operation']['lieu_id'] > 0)

    @patch('prepare_df_for_injection.get_schema')
    @patch('prepare_df_for_injection.load_csv')
    @patch('prepare_df_for_injection.os.listdir')
    def test_prepare_df_for_injection_denormalize(self, mock_listdir, mock_load_csv, mock_get_schema):
        """Test that denormalization is applied at the end"""
        mock_listdir.return_value = ['data_1.csv']
        
        df1 = pd.DataFrame({
            'operation_id': [1],
            'jour': ['2023-01-01'],
            'cross': ['CROSS1']
        })
        
        mock_load_csv.return_value = df1
        
        tables = ['dim_temps', 'fact_operation']
        columns = [
            ('dim_temps', 'temps_id'), ('dim_temps', 'date_jour'),
            ('fact_operation', 'operation_id'), ('fact_operation', 'temps_id')
        ]
        pks = [('dim_temps', 'temps_id'), ('fact_operation', 'operation_id')]
        fks = []
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        result = prepare_df_for_injection()
        
        # Check that MR_PROPRE is not in the result (should be denormalized)
        for table_name, df in result.items():
            for col in df.columns:
                if df[col].dtype in ['object', 'string']:
                    assert not (df[col] == MR_PROPRE).any(), f"MR_PROPRE found in {table_name}.{col}"

