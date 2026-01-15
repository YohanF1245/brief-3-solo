import streamlit as st
import subprocess
import re
import os
import xml.etree.ElementTree as ET
from pathlib import Path
import pandas as pd

st.title("Test Results & Coverage")

# Configuration
test_dir = "test"
coverage_xml = "coverage.xml"
coverage_html = "htmlcov/index.html"

# Tabs for different views
tab1, tab2, tab3 = st.tabs(["Run Tests", "Coverage Report", "Test Details"])

with tab1:
    st.subheader("Execute Tests")
    
    col1, col2 = st.columns(2)
    with col1:
        run_tests = st.button("Run All Tests", type="primary")
    with col2:
        run_with_coverage = st.button("Run Tests with Coverage")
    
    if run_tests or run_with_coverage:
        with st.spinner("Running tests..."):
            try:
                if run_with_coverage:
                    cmd = ["python", "-m", "pytest", test_dir, "-v", "--cov=.", 
                           "--cov-report=xml", "--cov-report=term-missing"]
                else:
                    cmd = ["python", "-m", "pytest", test_dir, "-v"]
                
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                # Display output
                st.subheader("Test Output")
                st.code(result.stdout + result.stderr, language="text")
                
                # Parse results
                if result.returncode == 0:
                    st.success("All tests passed!")
                    
                    # Extract test count
                    passed_match = re.search(r'(\d+) passed', result.stdout)
                    if passed_match:
                        st.metric("Tests Passed", passed_match.group(1))
                else:
                    st.error(f"Tests failed (exit code: {result.returncode})")
                    
                    # Extract failure count
                    failed_match = re.search(r'(\d+) failed', result.stdout)
                    if failed_match:
                        st.metric("Tests Failed", failed_match.group(1))
                
                # Show coverage if available
                if run_with_coverage:
                    # Wait a bit for file to be written
                    import time
                    time.sleep(0.5)
                    
                    if os.path.exists(coverage_xml):
                        try:
                            tree = ET.parse(coverage_xml)
                            root = tree.getroot()
                            
                            coverage_rate = float(root.get("line-rate", 0)) * 100
                            lines_covered = int(root.get("lines-covered", 0))
                            lines_valid = int(root.get("lines-valid", 0))
                            
                            col1, col2, col3 = st.columns(3)
                            col1.metric("Coverage", f"{coverage_rate:.1f}%")
                            col2.metric("Lines Covered", lines_covered)
                            col3.metric("Total Lines", lines_valid)
                            
                            # Progress bar
                            st.progress(coverage_rate / 100)
                            
                        except Exception as e:
                            st.warning(f"Could not parse coverage XML: {e}")
                    else:
                        st.info("Coverage XML file not found yet. Check the Coverage Report tab.")
                        
            except subprocess.TimeoutExpired:
                st.error("Tests timed out after 5 minutes")
            except FileNotFoundError:
                st.error("pytest not found. Please install pytest: pip install pytest pytest-cov")
            except Exception as e:
                st.error(f"Error running tests: {e}")

with tab2:
    st.subheader("Code Coverage Report")
    
    if os.path.exists(coverage_xml):
        try:
            tree = ET.parse(coverage_xml)
            root = tree.getroot()
            
            # Overall coverage
            coverage_rate = float(root.get("line-rate", 0)) * 100
            lines_covered = int(root.get("lines-covered", 0))
            lines_valid = int(root.get("lines-valid", 0))
            branches_covered = int(root.get("branches-covered", 0))
            branches_valid = int(root.get("branches-valid", 0))
            
            # Metrics
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Line Coverage", f"{coverage_rate:.1f}%", 
                       delta=f"{lines_covered}/{lines_valid}")
            branch_rate = (branches_covered / branches_valid * 100) if branches_valid > 0 else 0
            col2.metric("Branch Coverage", f"{branch_rate:.1f}%",
                       delta=f"{branches_covered}/{branches_valid}")
            col3.metric("Lines Covered", lines_covered)
            col4.metric("Total Lines", lines_valid)
            
            # Progress bars
            st.subheader("Coverage Progress")
            st.progress(coverage_rate / 100)
            st.caption(f"Line Coverage: {coverage_rate:.2f}%")
            
            # Per-file coverage
            st.subheader("Coverage by File")
            file_data = []
            
            for package in root.findall(".//package"):
                for class_elem in package.findall(".//class"):
                    filename = class_elem.get("filename", "")
                    line_rate = float(class_elem.get("line-rate", 0)) * 100
                    lines_covered_file = int(class_elem.get("lines-covered", 0))
                    lines_valid_file = int(class_elem.get("lines-valid", 0))
                    
                    file_data.append({
                        "File": filename,
                        "Coverage %": f"{line_rate:.1f}",
                        "Lines Covered": lines_covered_file,
                        "Total Lines": lines_valid_file,
                        "Status": "OK" if line_rate >= 80 else "WARNING" if line_rate >= 50 else "LOW"
                    })
            
            if file_data:
                df = pd.DataFrame(file_data)
                df = df.sort_values("Coverage %", ascending=False)
                st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Link to HTML report
            if os.path.exists(coverage_html):
                st.subheader("Detailed HTML Report")
                st.info("Open the HTML coverage report for detailed line-by-line coverage")
                html_path = os.path.abspath(coverage_html)
                st.code(html_path)
                
        except Exception as e:
            st.error(f"Error parsing coverage XML: {e}")
            st.code(str(e))
    else:
        st.info("No coverage report found. Run tests with coverage to generate a report.")
        if st.button("Generate Coverage Report"):
            st.info("Click 'Run Tests with Coverage' in the 'Run Tests' tab first.")

with tab3:
    st.subheader("Test Details")
    
    # List all test files
    test_files = []
    if os.path.exists(test_dir):
        for file in os.listdir(test_dir):
            if file.startswith("test_") and file.endswith(".py"):
                test_files.append(file)
    
    if test_files:
        st.write(f"Found {len(test_files)} test files:")
        
        selected_test = st.selectbox("Select a test file to view", sorted(test_files))
        
        if selected_test:
            test_path = os.path.join(test_dir, selected_test)
            
            # Show test file content
            with st.expander("View Test File"):
                try:
                    with open(test_path, 'r') as f:
                        st.code(f.read(), language="python")
                except Exception as e:
                    st.error(f"Error reading file: {e}")
            
            # Run specific test file
            if st.button(f"Run {selected_test}"):
                with st.spinner(f"Running {selected_test}..."):
                    try:
                        result = subprocess.run(
                            ["python", "-m", "pytest", test_path, "-v"],
                            capture_output=True,
                            text=True,
                            timeout=60
                        )
                        
                        st.subheader("Results")
                        st.code(result.stdout + result.stderr, language="text")
                        
                        if result.returncode == 0:
                            st.success("All tests in this file passed!")
                        else:
                            st.error("Some tests failed")
                            
                    except Exception as e:
                        st.error(f"Error running test: {e}")
    else:
        st.warning("No test files found in the test directory")



