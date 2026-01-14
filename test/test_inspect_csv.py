import pytest
import pandas as pd
from inspect_csv import inspect_csv


class TestInspectCsv:
    def test_inspect_csv_basic(self):
        """Test basic CSV inspection"""
        df = pd.DataFrame({
            'col1': [1, 2, 3, 4, 5],
            'col2': ['a', 'b', 'c', 'd', 'e'],
            'col3': [1.1, 2.2, 3.3, 4.4, 5.5]
        })
        
        result = inspect_csv(df)
        
        assert isinstance(result, pd.DataFrame)
        assert 'dtype' in result.columns
        assert 'null_%' in result.columns
        assert 'null_count' in result.columns
        assert 'unique' in result.columns
        assert len(result) == 3
        assert all(result['null_%'] == 0.0)
        assert all(result['null_count'] == 0)

    def test_inspect_csv_with_nulls(self):
        """Test CSV inspection with null values"""
        df = pd.DataFrame({
            'col1': [1, None, 3, None, 5],
            'col2': ['a', 'b', None, None, None],
            'col3': [1.1, 2.2, 3.3, 4.4, 5.5]
        })
        
        result = inspect_csv(df)
        
        assert isinstance(result, pd.DataFrame)
        # Check that results are sorted by null_% descending
        assert result['null_%'].is_monotonic_decreasing
        # col2 should have highest null percentage (60%)
        assert result.index[0] == 'col2'
        assert result.loc['col2', 'null_%'] == 60.0
        assert result.loc['col2', 'null_count'] == 3
        # col1 should have 40% nulls
        assert result.loc['col1', 'null_%'] == 40.0
        assert result.loc['col1', 'null_count'] == 2
        # col3 should have 0% nulls
        assert result.loc['col3', 'null_%'] == 0.0

    def test_inspect_csv_empty_dataframe(self):
        """Test inspection of empty DataFrame"""
        df = pd.DataFrame()
        
        result = inspect_csv(df)
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
        assert 'dtype' in result.columns
        assert 'null_%' in result.columns
        assert 'null_count' in result.columns
        assert 'unique' in result.columns

    def test_inspect_csv_all_nulls(self):
        """Test CSV inspection with all null values"""
        df = pd.DataFrame({
            'col1': [None, None, None],
            'col2': [None, None, None]
        })
        
        result = inspect_csv(df)
        
        assert all(result['null_%'] == 100.0)
        assert all(result['null_count'] == 3)
        assert all(result['unique'] == 0)

    def test_inspect_csv_unique_values(self):
        """Test CSV inspection unique value counting"""
        df = pd.DataFrame({
            'col1': [1, 1, 1, 1, 1],  # 1 unique
            'col2': [1, 2, 3, 4, 5],  # 5 unique
            'col3': [1, 2, 2, 3, 3]   # 3 unique
        })
        
        result = inspect_csv(df)
        
        assert result.loc['col1', 'unique'] == 1
        assert result.loc['col2', 'unique'] == 5
        assert result.loc['col3', 'unique'] == 3

    def test_inspect_csv_dtypes(self):
        """Test CSV inspection dtype detection"""
        df = pd.DataFrame({
            'int_col': [1, 2, 3],
            'float_col': [1.1, 2.2, 3.3],
            'str_col': ['a', 'b', 'c'],
            'bool_col': [True, False, True]
        })
        
        result = inspect_csv(df)
        
        assert 'int' in str(result.loc['int_col', 'dtype']).lower()
        assert 'float' in str(result.loc['float_col', 'dtype']).lower()
        assert 'object' in str(result.loc['str_col', 'dtype']).lower() or 'string' in str(result.loc['str_col', 'dtype']).lower()
        assert 'bool' in str(result.loc['bool_col', 'dtype']).lower()

    def test_inspect_csv_sorting(self):
        """Test that results are sorted by null_% descending"""
        df = pd.DataFrame({
            'col1': [1, 2, 3, 4, 5],  # 0% nulls
            'col2': [1, None, None, None, None],  # 80% nulls
            'col3': [1, 2, None, None, 5],  # 40% nulls
            'col4': [1, None, 3, None, 5]   # 40% nulls
        })
        
        result = inspect_csv(df)
        
        # Verify sorting by null_% descending
        assert result['null_%'].is_monotonic_decreasing
        # col2 should be first (80%)
        assert result.index[0] == 'col2'
        # col3 and col4 should be next (40% each)
        assert result.loc['col3', 'null_%'] == 40.0
        assert result.loc['col4', 'null_%'] == 40.0
        # col1 should be last (0%)
        assert result.index[-1] == 'col1'

    def test_inspect_csv_null_percentage_rounding(self):
        """Test that null percentages are rounded to 2 decimal places"""
        df = pd.DataFrame({
            'col1': [1, 2, 3, 4, 5, 6, 7]  # 7 values, 0 nulls = 0.00%
        })
        # Add 1 null to get 12.5% which should round to 12.5
        df.loc[7, 'col1'] = None
        
        result = inspect_csv(df)
        
        # Check that null_% is rounded to 2 decimal places
        assert result.loc['col1', 'null_%'] == 12.5
        assert isinstance(result.loc['col1', 'null_%'], (int, float))

