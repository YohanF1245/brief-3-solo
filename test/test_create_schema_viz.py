import pytest
from unittest.mock import patch, MagicMock
from create_schema_viz import build_mcd_from_db


class TestBuildMcdFromDb:
    @patch('create_schema_viz.get_schema')
    @patch('create_schema_viz.graphviz.Digraph')
    def test_build_mcd_from_db_success(self, mock_digraph, mock_get_schema):
        """Test successful MCD building"""
        # Mock schema data
        tables = ["table1", "table2"]
        columns = [("table1", "id"), ("table1", "name"), ("table2", "id"), ("table2", "table1_id")]
        pks = [("table1", "id"), ("table2", "id")]
        fks = [("table2", "table1_id", "table1", "id")]
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        mock_dot = MagicMock()
        mock_digraph.return_value = mock_dot
        
        result = build_mcd_from_db()
        
        mock_get_schema.assert_called_once()
        mock_digraph.assert_called_once_with(engine="dot")
        assert result == mock_dot
        assert mock_dot.attr.call_count >= 1  # rankdir and possibly others
        assert mock_dot.node.call_count == 2  # Two tables
        assert mock_dot.edge.call_count == 1  # One foreign key

    @patch('create_schema_viz.get_schema')
    @patch('create_schema_viz.graphviz.Digraph')
    def test_build_mcd_from_db_empty(self, mock_digraph, mock_get_schema):
        """Test MCD building with empty database"""
        mock_get_schema.return_value = ([], [], [], [])
        
        mock_dot = MagicMock()
        mock_digraph.return_value = mock_dot
        
        result = build_mcd_from_db()
        
        assert result == mock_dot
        mock_dot.node.assert_not_called()
        mock_dot.edge.assert_not_called()

    @patch('create_schema_viz.get_schema')
    @patch('create_schema_viz.graphviz.Digraph')
    def test_build_mcd_from_db_no_foreign_keys(self, mock_digraph, mock_get_schema):
        """Test MCD building without foreign keys"""
        tables = ["table1"]
        columns = [("table1", "id"), ("table1", "name")]
        pks = [("table1", "id")]
        fks = []
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        mock_dot = MagicMock()
        mock_digraph.return_value = mock_dot
        
        result = build_mcd_from_db()
        
        assert result == mock_dot
        assert mock_dot.node.call_count == 1
        mock_dot.edge.assert_not_called()

    @patch('create_schema_viz.get_schema')
    @patch('create_schema_viz.graphviz.Digraph')
    def test_build_mcd_from_db_multiple_foreign_keys(self, mock_digraph, mock_get_schema):
        """Test MCD building with multiple foreign keys"""
        tables = ["table1", "table2", "table3"]
        columns = [
            ("table1", "id"), ("table2", "id"), ("table2", "table1_id"),
            ("table3", "id"), ("table3", "table1_id")
        ]
        pks = [("table1", "id"), ("table2", "id"), ("table3", "id")]
        fks = [
            ("table2", "table1_id", "table1", "id"),
            ("table3", "table1_id", "table1", "id")
        ]
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        mock_dot = MagicMock()
        mock_digraph.return_value = mock_dot
        
        result = build_mcd_from_db()
        
        assert result == mock_dot
        assert mock_dot.node.call_count == 3
        assert mock_dot.edge.call_count == 2

    @patch('create_schema_viz.get_schema')
    @patch('create_schema_viz.graphviz.Digraph')
    def test_build_mcd_from_db_node_labels(self, mock_digraph, mock_get_schema):
        """Test MCD building with correct node labels"""
        tables = ["table1"]
        columns = [("table1", "id"), ("table1", "name")]
        pks = [("table1", "id")]
        fks = []
        
        mock_get_schema.return_value = (tables, columns, pks, fks)
        
        mock_dot = MagicMock()
        mock_digraph.return_value = mock_dot
        
        build_mcd_from_db()
        
        # Verify node was called with correct parameters
        mock_dot.node.assert_called_once()
        call_args = mock_dot.node.call_args
        assert call_args[0][0] == "table1"
        assert "PK id" in call_args[0][1]  # Primary key in label
        assert "name" in call_args[0][1]  # Column in label

