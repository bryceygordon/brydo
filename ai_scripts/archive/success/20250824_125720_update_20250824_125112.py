#!/usr/bin/env python3
"""
Run Full Test Suite to Check Our Progress
Let's see how many of the originally failing tests we've fixed
"""

import subprocess
import re

def run_specific_failing_tests():
    """Run the original 8 failing tests to see our progress"""
    
    original_failing_tests = [
        "tests/test_composer.py::test_compose_line",
        "tests/test_project_management.py::TestCascadeCompletion::test_parent_completion_cascades_to_children", 
        "tests/test_segregation_archiving.py::TestArchiveProcessor::test_completed_tasks_move_to_done_file",
        "tests/test_segregation_archiving.py::TestArchiveProcessor::test_archive_preserves_task_hierarchy",
        "tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_move_to_no_section",
        "tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_delete_associated_ghosts",
        "tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_maintain_numbers", 
        "tests/test_segregation_archiving.py::TestSectionManagement::test_missing_sections_created_automatically"
    ]
    
    print("🧪 Running the originally failing tests...")
    print("=" * 50)
    
    passed = 0
    failed = 0
    
    for test in original_failing_tests:
        test_name = test.split("::")[-1]
        print(f"\n📋 Running: {test_name}")
        
        result = subprocess.run(["pytest", test, "-x"], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ PASSED")
            passed += 1
        else:
            print(f"❌ FAILED")
            failed += 1
            
            # Extract the key error message
            lines = result.stdout.split('\n')
            for line in lines:
                if 'AssertionError:' in line:
                    print(f"   Error: {line.strip()}")
                    break
    
    print(f"\n📊 RESULTS: {passed} passed, {failed} failed out of 8 originally failing tests")
    
    if failed > 0:
        print(f"\n🔧 Still need to fix {failed} tests")
    else:
        print(f"\n🎉 All originally failing tests are now passing!")
    
    return passed, failed

def run_segregation_tests():
    """Run all segregation archiving tests to see overall status"""
    print("\n🗂️ Running all segregation archiving tests...")
    
    result = subprocess.run([
        "pytest", 
        "tests/test_segregation_archiving.py", 
        "-v"
    ], capture_output=True, text=True)
    
    # Parse results
    lines = result.stdout.split('\n')
    
    passed_tests = []
    failed_tests = []
    
    for line in lines:
        if '::' in line and ('PASSED' in line or 'FAILED' in line):
            test_name = line.split('::')[-1].split()[0]
            if 'PASSED' in line:
                passed_tests.append(test_name)
            elif 'FAILED' in line:
                failed_tests.append(test_name)
    
    print(f"✅ Passed ({len(passed_tests)}): {', '.join(passed_tests)}")
    if failed_tests:
        print(f"❌ Failed ({len(failed_tests)}): {', '.join(failed_tests)}")
    
    return len(passed_tests), len(failed_tests)

def run_full_test_suite():
    """Run the complete test suite to see overall project health"""
    print("\n🏥 Running full test suite for project health check...")
    
    result = subprocess.run(["pytest", "--tb=line"], capture_output=True, text=True)
    
    # Extract summary line
    summary_line = ""
    lines = result.stdout.split('\n')
    for line in lines:
        if 'failed' in line and 'passed' in line and '=' in line:
            summary_line = line.strip()
            break
        elif 'passed' in line and '=' in line and 'failed' not in line:
            summary_line = line.strip() 
            break
    
    if summary_line:
        print(f"📊 {summary_line}")
    
    if result.returncode == 0:
        print("🎉 All tests passing!")
        return True
    else:
        print("⚠️  Some tests still failing")
        return False

def main():
    print("📈 Checking Our Progress on Feature 7.3")
    print("=" * 40)
    
    # Check the originally failing tests
    passed_original, failed_original = run_specific_failing_tests()
    
    # Check segregation tests specifically  
    passed_seg, failed_seg = run_segregation_tests()
    
    # Overall project health
    all_passed = run_full_test_suite()
    
    print("\n" + "=" * 50)
    print("📋 SUMMARY")
    print("=" * 50)
    
    print(f"Original failing tests: {passed_original}/8 now passing")
    print(f"Segregation/Archiving tests: {passed_seg}/{passed_seg + failed_seg} passing")
    
    if all_passed:
        print("🎉 FEATURE 7.3 COMPLETE - All tests passing!")
        print("\nNext steps:")
        print("1. Update ROADMAP.md to mark Feature 7.3 complete")
        print("2. Update WORKING_SET.md for next feature")
        print("3. Commit changes")
        print("4. Move to Feature 7.4 or next priority")
    else:
        print("🔧 More work needed on remaining failing tests")
        print("Run individual failing tests to debug specific issues")

if __name__ == "__main__":
    main()
