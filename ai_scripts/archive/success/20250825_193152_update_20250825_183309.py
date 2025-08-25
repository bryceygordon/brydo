#!/usr/bin/env python3
"""
A debugging script to diagnose and fix the 'null byte' syntax error in a
given Python source file.
"""
import os
import shutil
import subprocess

def diagnose_and_fix_null_bytes():
    """
    Scans for, reports, and removes null bytes from tests/test_cli.py.
    """
    filepath = "tests/test_cli.py"
    
    print(f"--- Stage 1: Diagnosing `{filepath}` for null bytes ---")

    try:
        # Open in binary mode to inspect the raw bytes
        with open(filepath, 'rb') as f:
            content_bytes = f.read()

        null_byte_positions = [i for i, byte in enumerate(content_bytes) if byte == 0]

        if not null_byte_positions:
            print("✅ No null bytes found in the file.")
        else:
            print(f"⚠️ DIAGNOSIS: Found {len(null_byte_positions)} null bytes.")
            
            print(f"\n--- Stage 2: Cleaning `{filepath}` ---")
            
            # Create a backup before modifying the file
            backup_path = f"{filepath}.bak_before_null_fix"
            shutil.copy2(filepath, backup_path)
            print(f"✅ Created backup: {backup_path}")

            # Remove all null bytes
            cleaned_content_bytes = content_bytes.replace(b'\x00', b'')
            
            # Write the cleaned content back to the file
            with open(filepath, 'wb') as f:
                f.write(cleaned_content_bytes)
            
            print(f"✅ Successfully removed null bytes and saved the file.")

        print(f"\n--- Stage 3: Verifying with pytest ---")
        try:
            result = subprocess.run(
                ["pytest", "-xvs"],
                capture_output=True, text=True, check=True
            )
            print("\n✅✅✅ SUCCESS! The file was cleaned and all tests passed.")
            print(result.stdout)
        except subprocess.CalledProcessError as e:
            print("\n❌ VERIFICATION FAILED: The cleaned file still fails tests.")
            print("This means there is an underlying error besides the null bytes.")
            print(e.stdout)
            print(e.stderr)

    except FileNotFoundError:
        print(f"❌ FATAL: The file `{filepath}` was not found.")
    except Exception as e:
        print(f"❌ FATAL: An unexpected error occurred: {e}")

if __name__ == "__main__":
    diagnose_and_fix_null_bytes()
