#!/usr/bin/env python3
"""
Fixes the final 'unterminated string literal' SyntaxError in
tests/test_cli.py by correcting a malformed docstring.
"""
import os
import shutil
import subprocess

def fix_malformed_docstring():
    """
    Replaces the broken docstring in tests/test_cli.py with a valid one.
    """
    filepath = "tests/test_cli.py"
    backup_path = f"{filepath}.bak_final_fix"
    
    print(f"--- Applying final docstring fix to `{filepath}` ---")

    try:
        # Create a backup
        shutil.copy2(filepath, backup_path)
        print(f"✅ Created backup: {backup_path}")

        # Read the file content
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Define the broken string and the correct string
        broken_docstring = "'\"'Mocks pathlib.Path.home() to use the test's temp directory.''',"
        correct_docstring = '"""Mocks pathlib.Path.home() to use the test\'s temp directory."""'

        # This is a fallback for slight variations
        broken_docstring_alt = "\"'Mocks pathlib.Path.home() to use the test's temp directory.''\""

        # Perform the replacement
        if broken_docstring in content:
            content = content.replace(broken_docstring, correct_docstring)
            print("✅ Found and fixed the malformed docstring.")
        elif broken_docstring_alt in content:
            content = content.replace(broken_docstring_alt, correct_docstring)
            print("✅ Found and fixed the malformed docstring (alternate).")
        else:
            print("⚠️  Warning: Malformed docstring not found. It may already be fixed.")


        # Write the corrected content back
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ Successfully saved the corrected file.")

        # Final verification
        print("\n--- Verifying the definitive fix with pytest ---")
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("\n✅✅✅ ALL TESTS PASSED! The project is stable. ✅✅✅")
        print(result.stdout)

    except FileNotFoundError:
        print(f"❌ FATAL: The file `{filepath}` was not found.")
    except subprocess.CalledProcessError as e:
        print("\n❌ VERIFICATION FAILED.")
        print(e.stdout)
        print(e.stderr)
    except Exception as e:
        print(f"❌ FATAL: An unexpected error occurred: {e}")

if __name__ == "__main__":
    fix_malformed_docstring()
