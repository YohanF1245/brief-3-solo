import pytest
from unittest.mock import patch, MagicMock
import os
from file_browser import show_directory


class TestShowDirectory:
    @patch('file_browser.st')
    @patch('file_browser.os.listdir')
    @patch('file_browser.os.path.isdir')
    @patch('file_browser.os.path.join')
    def test_show_directory_success(self, mock_join, mock_isdir, mock_listdir, mock_st):
        """Test successful directory listing"""
        mock_listdir.return_value = ["file1.txt", "file2.txt", "dir1"]
        mock_isdir.side_effect = lambda x: x.endswith("dir1")
        mock_join.side_effect = lambda *args: "/".join(args)
        mock_st.subheader = MagicMock()
        mock_st.button = MagicMock(return_value=False)
        mock_st.write = MagicMock()
        
        show_directory("/app/data")
        
        mock_st.subheader.assert_called_once_with("file brower /app/data")
        mock_listdir.assert_called_once_with("/app/data")
        assert mock_st.write.call_count == 2  # Two files
        assert mock_st.button.call_count == 1  # One directory

    @patch('file_browser.st')
    @patch('file_browser.os.listdir')
    def test_show_directory_not_found(self, mock_listdir, mock_st):
        """Test directory listing with directory not found"""
        mock_listdir.side_effect = FileNotFoundError("Directory not found")
        mock_st.subheader = MagicMock()
        mock_st.error = MagicMock()
        
        show_directory("/nonexistent")
        
        mock_st.subheader.assert_called_once()
        mock_st.error.assert_called_once_with("Directory not found")

    @patch('file_browser.st')
    @patch('file_browser.os.listdir')
    def test_show_directory_permission_error(self, mock_listdir, mock_st):
        """Test directory listing with permission error"""
        mock_listdir.side_effect = PermissionError("Permission denied")
        mock_st.subheader = MagicMock()
        mock_st.error = MagicMock()
        
        show_directory("/restricted")
        
        mock_st.subheader.assert_called_once()
        mock_st.error.assert_called_once_with("Permission denied")

    @patch('file_browser.st')
    @patch('file_browser.os.listdir')
    @patch('file_browser.os.path.isdir')
    @patch('file_browser.os.path.join')
    def test_show_directory_with_button_click(self, mock_join, mock_isdir, mock_listdir, mock_st):
        """Test directory listing with button click"""
        mock_listdir.return_value = ["dir1"]
        mock_isdir.return_value = True
        mock_join.side_effect = lambda *args: "/".join(args)
        mock_st.subheader = MagicMock()
        mock_st.session_state = {}
        mock_st.button = MagicMock(return_value=True)
        mock_st.write = MagicMock()
        
        show_directory("/app/data")
        
        assert mock_st.session_state["cwd"] == "/app/data/dir1"
        mock_st.button.assert_called_once()

