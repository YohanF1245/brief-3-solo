import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from csv_load import load_csv


class TestLoadCsv:
    @patch('csv_load.pd.read_csv')
    @patch('builtins.print')
    def test_load_csv_success(self, mock_print, mock_read_csv):
        """Test successful CSV loading"""
        mock_df = pd.DataFrame({'col1': [1, 2, 3], 'col2': ['a', 'b', 'c']})
        mock_read_csv.return_value = mock_df
        
        result = load_csv("data/test.csv")
        
        mock_read_csv.assert_called_once_with("data/test.csv")
        mock_print.assert_called_once()
        pd.testing.assert_frame_equal(result, mock_df)

    @patch('csv_load.pd.read_csv')
    @patch('builtins.print')
    def test_load_csv_empty_file(self, mock_print, mock_read_csv):
        """Test loading empty CSV file"""
        mock_df = pd.DataFrame()
        mock_read_csv.return_value = mock_df
        
        result = load_csv("data/empty.csv")
        
        mock_read_csv.assert_called_once_with("data/empty.csv")
        assert result.empty
        mock_print.assert_called_once()

    @patch('csv_load.pd.read_csv')
    @patch('builtins.print')
    def test_load_csv_with_nulls(self, mock_print, mock_read_csv):
        """Test loading CSV with null values"""
        mock_df = pd.DataFrame({
            'col1': [1, None, 3],
            'col2': ['a', 'b', None]
        })
        mock_read_csv.return_value = mock_df
        
        result = load_csv("data/with_nulls.csv")
        
        mock_read_csv.assert_called_once_with("data/with_nulls.csv")
        pd.testing.assert_frame_equal(result, mock_df)
        mock_print.assert_called_once()

    @patch('csv_load.pd.read_csv')
    def test_load_csv_file_not_found(self, mock_read_csv):
        """Test loading CSV with file not found"""
        mock_read_csv.side_effect = FileNotFoundError("File not found")
        
        with pytest.raises(FileNotFoundError):
            load_csv("data/nonexistent.csv")
        
        mock_read_csv.assert_called_once_with("data/nonexistent.csv")

    @patch('csv_load.pd.read_csv')
    def test_load_csv_permission_error(self, mock_read_csv):
        """Test loading CSV with permission error"""
        mock_read_csv.side_effect = PermissionError("Permission denied")
        
        with pytest.raises(PermissionError):
            load_csv("data/restricted.csv")
        
        mock_read_csv.assert_called_once_with("data/restricted.csv")

    @patch('csv_load.pd.read_csv')
    @patch('builtins.print')
    def test_load_csv_large_file(self, mock_print, mock_read_csv):
        """Test loading large CSV file"""
        mock_df = pd.DataFrame({
            'col1': range(10000),
            'col2': [f'value_{i}' for i in range(10000)]
        })
        mock_read_csv.return_value = mock_df
        
        result = load_csv("data/large.csv")
        
        mock_read_csv.assert_called_once_with("data/large.csv")
        assert len(result) == 10000
        mock_print.assert_called_once()

