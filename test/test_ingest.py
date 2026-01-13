import pytest
from unittest.mock import patch, MagicMock, mock_open
import os
import requests
from ingest import download_multiple_csvs, dl_csv


@pytest.fixture
def mock_csv_content():
    """Fixture for mock CSV content"""
    return b"csv,content\n1,2\n3,4"


@pytest.fixture
def mock_response_success(mock_csv_content):
    """Fixture for successful HTTP response"""
    response = MagicMock()
    response.content = mock_csv_content
    response.raise_for_status = MagicMock()
    return response


class TestDownloadMultipleCsvs:
    @patch('ingest.requests.get')
    @patch('ingest.os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_download_multiple_csvs_success(self, mock_file, mock_makedirs, mock_get, mock_response_success):
        """Test successful CSV downloads"""
        mock_get.return_value = mock_response_success
        
        urls = [
            "https://example.com/data1.csv",
            "https://example.com/data2.csv"
        ]
        
        result = download_multiple_csvs(urls, output_dir="data")
        
        assert len(result) == 2
        assert "data1.csv" in result[0] or "data_1.csv" in result[0]
        mock_makedirs.assert_called_once_with("data", exist_ok=True)
        assert mock_get.call_count == 2
        assert mock_file.call_count == 2

    @patch('ingest.requests.get')
    @patch('ingest.os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_download_multiple_csvs_with_errors(self, mock_file, mock_makedirs, mock_get, mock_response_success):
        """Test CSV downloads with some failures"""
        def side_effect(*args, **kwargs):
            if "error" in args[0]:
                raise requests.exceptions.RequestException("Connection error")
            return mock_response_success
        
        mock_get.side_effect = side_effect
        
        urls = [
            "https://example.com/data1.csv",
            "https://example.com/error.csv"
        ]
        
        result = download_multiple_csvs(urls, output_dir="data")
        
        assert len(result) == 1  # Only one successful download
        mock_makedirs.assert_called_once_with("data", exist_ok=True)
        assert mock_get.call_count == 2
        # Only one file should be written (the successful one)
        assert mock_file.call_count == 1

    @patch('ingest.requests.get')
    @patch('ingest.os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_download_multiple_csvs_timeout(self, mock_file, mock_makedirs, mock_get):
        """Test CSV downloads with timeout"""
        mock_get.side_effect = requests.exceptions.Timeout("Request timeout")
        
        urls = ["https://example.com/data1.csv"]
        
        result = download_multiple_csvs(urls, output_dir="data")
        
        assert len(result) == 0
        mock_get.assert_called_once_with(urls[0], timeout=30)
        mock_makedirs.assert_called_once_with("data", exist_ok=True)
        # No file should be written when request fails
        mock_file.assert_not_called()

    @patch('ingest.requests.get')
    @patch('ingest.os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_download_multiple_csvs_no_extension(self, mock_file, mock_makedirs, mock_get, mock_response_success):
        """Test CSV downloads with URLs without .csv extension"""
        mock_get.return_value = mock_response_success
        
        urls = ["https://example.com/data"]
        
        result = download_multiple_csvs(urls, output_dir="data")
        
        assert len(result) == 1
        assert "data_1.csv" in result[0]
        mock_makedirs.assert_called_once_with("data", exist_ok=True)
        mock_file.assert_called_once()


class TestDlCsv:
    @patch('ingest.download_multiple_csvs')
    def test_dl_csv_success(self, mock_download):
        """Test successful CSV download function"""
        mock_download.return_value = ["data/file1.csv", "data/file2.csv"]
        
        dl_csv()
        
        mock_download.assert_called_once()
        call_args = mock_download.call_args
        assert call_args[1]["output_dir"] == "data"
        assert len(call_args[0][0]) == 4  # 4 URLs in the function

    @patch('ingest.download_multiple_csvs')
    def test_dl_csv_with_urls(self, mock_download):
        """Test dl_csv with correct URLs"""
        mock_download.return_value = []
        
        dl_csv()
        
        call_args = mock_download.call_args
        urls = call_args[0][0]
        assert all("data.gouv.fr" in url for url in urls)
        assert len(urls) == 4

