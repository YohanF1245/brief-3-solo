import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
import pandera as pa
import importlib.util
import sys
import os

# Import validate_table from pages/06_VALIDATE_DF.py
spec = importlib.util.spec_from_file_location(
    "validate_df_module",
    os.path.join(os.path.dirname(__file__), '..', 'pages', '06_VALIDATE_DF.py')
)
validate_df_module = importlib.util.module_from_spec(spec)
sys.modules['validate_df_module'] = validate_df_module
spec.loader.exec_module(validate_df_module)
validate_table = validate_df_module.validate_table


class TestValidateTable:
    @patch('validate_df_module.st')
    def test_validate_table_success(self, mock_st):
        """Test successful validation"""
        mock_schema = MagicMock()
        mock_schema.schema.validate.return_value = None
        
        df = pd.DataFrame({'col1': [1, 2, 3], 'col2': ['a', 'b', 'c']})
        
        validate_table("test_table", df, mock_schema)
        
        mock_st.subheader.assert_called_once_with("test_table")
        mock_st.success.assert_called_once_with("Données valides")
        mock_st.write.assert_called_once()
        mock_st.error.assert_not_called()

    @patch('validate_df_module.st')
    def test_validate_table_with_schema_errors(self, mock_st):
        """Test validation with schema errors"""
        mock_schema = MagicMock()
        
        # Create a mock SchemaErrors exception with failure_cases attribute
        mock_failure = pd.DataFrame({
            'index': [0, 1],
            'column': ['col1', 'col2'],
            'error': ['error1', 'error2']
        })
        # Create a mock exception that has failure_cases attribute
        mock_schema_errors = MagicMock(spec=pa.errors.SchemaErrors)
        mock_schema_errors.failure_cases = mock_failure
        mock_schema.schema.validate.side_effect = mock_schema_errors
        
        df = pd.DataFrame({'col1': [1, 2], 'col2': ['a', 'b']})
        
        validate_table("test_table", df, mock_schema)
        
        mock_st.subheader.assert_called()
        mock_st.error.assert_called_once_with("Erreurs détectées")
        mock_st.dataframe.assert_called()
        mock_st.success.assert_not_called()

    @patch('validate_df_module.st')
    def test_validate_table_with_invalid_indices(self, mock_st):
        """Test validation with invalid row indices"""
        mock_schema = MagicMock()
        
        mock_failure = pd.DataFrame({
            'index': [0, 1, 2],
            'column': ['col1', 'col2', 'col1'],
            'error': ['error1', 'error2', 'error3']
        })
        mock_schema_errors = MagicMock(spec=pa.errors.SchemaErrors)
        mock_schema_errors.failure_cases = mock_failure
        mock_schema.schema.validate.side_effect = mock_schema_errors
        
        df = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': ['a', 'b', 'c']
        })
        
        validate_table("test_table", df, mock_schema)
        
        mock_st.subheader.assert_called()
        mock_st.error.assert_called_once()
        # Should show bad rows
        assert mock_st.dataframe.call_count >= 1

    @patch('validate_df_module.st')
    def test_validate_table_with_non_int_indices(self, mock_st):
        """Test validation with non-integer indices"""
        mock_schema = MagicMock()
        
        mock_failure = pd.DataFrame({
            'index': ['a', 'b'],  # Non-integer indices
            'column': ['col1', 'col2'],
            'error': ['error1', 'error2']
        })
        mock_schema_errors = MagicMock(spec=pa.errors.SchemaErrors)
        mock_schema_errors.failure_cases = mock_failure
        mock_schema.schema.validate.side_effect = mock_schema_errors
        
        df = pd.DataFrame({
            'col1': [1, 2],
            'col2': ['a', 'b']
        })
        
        validate_table("test_table", df, mock_schema)
        
        mock_st.subheader.assert_called()
        mock_st.error.assert_called_once()

    @patch('validate_df_module.st')
    def test_validate_table_no_specific_rows(self, mock_st):
        """Test validation with schema-level errors (no specific rows)"""
        mock_schema = MagicMock()
        
        mock_failure = pd.DataFrame({
            'index': [None, None],  # No specific indices
            'column': ['col1', 'col2'],
            'error': ['error1', 'error2']
        })
        mock_schema_errors = MagicMock(spec=pa.errors.SchemaErrors)
        mock_schema_errors.failure_cases = mock_failure
        mock_schema.schema.validate.side_effect = mock_schema_errors
        
        df = pd.DataFrame({'col1': [1], 'col2': ['a']})
        
        validate_table("test_table", df, mock_schema)
        
        mock_st.subheader.assert_called()
        mock_st.error.assert_called_once()
        mock_st.info.assert_called_once_with(
            "Aucune ligne spécifique identifiée (erreurs au niveau du schéma)"
        )

