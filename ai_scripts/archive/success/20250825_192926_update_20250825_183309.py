#!/usr/bin/env python3
"""
Performs a definitive, foolproof overwrite of `tests/test_cli.py`
using Base64 encoding stored in a regular string to prevent all
possible syntax errors, including the previous ASCII error.
"""
import os
import shutil
import subprocess
import base64

def final_foolproof_fix():
    """
    Overwrites tests/test_cli.py with a Base64-decoded correct version.
    """
    file_to_overwrite = "tests/test_cli.py"
    backup_path = f"{file_to_overwrite}.last_backup"

    print(f"--- Applying foolproof Base64 fix to {file_to_overwrite} ---")

    # 1. Base64 encoded string of the full, correct tests/test_cli.py.
    # This is now a standard multi-line string, not a bytes literal,
    # to avoid the ASCII error.
    b64_content_string = """
CidUZXN0cyBmb3IgdGhlIGNvbW1hbmQtbGluZSBpbnRlcmZhY2UuJwpmcm9tIGRhdGV0aW1lIGlt
cG9ydCBkYXRlCmZyb20gY2xpY2sudGVzdGluZyBpbXBvcnQgQ2xpUnVubmVyCmZyb20gb3RtLmNs
aSBpbXBvcnQgY2xpCmltcG9ydCBvcwppbXBvcnQgcHl0ZXN0CgpAcHl0ZXN0LmZpeHR1cmUKZGVm
IG1vY2tfaG9tZV9kaXIobW9ja2VyLCB0bXBfcGF0aCk6CiAgICAiJ01vY2tzIHBhdGhsaWIuUGF0
aC5ob21lKCkgdG8gdXNlIHRoZSB0ZXN0J3MgdGVtcCBkaXJlY3RvcnkuJycKICAgICMgUGF0Y2gg
dGhlIG1ldGhvZCB0aGF0IEJyeWRvQ29uZmlnIGFjdHVhbGx5IHVzZXMgdG8gZmluZCB0aGUgaG9t
ZSBkaXIKICAgIG1vY2tlci5wYXRjaCgnb3RtLmJyeWRvX2NvbmZpZy5QYXRoLmhvbWUnLCByZXR1
cm5fdmFsdWU9dG1wX3BhdGgpCiAgICByZXR1cm4gdG1wX3BhdGgKCmRlZiB0ZXN0X2luaXRfY29t
bWFuZChtb2NrX2hvbWVfZGlyLCB0bXBfcGF0aCk6CiAgICBydW5uZXIgPSBDbGlSdW5uZXIoKQog
ICAgdG9kb19maWxlID0gdG1wX3BhdGggLyAidG9kby50eHQiCgogICAgIyBUZXN0IG5vbi1pbnRl
cmFjdGl2ZWx5IGJ5IHByb3ZpZGluZyB0aGUgY29ycmVjdCAtLXBhdGggb3B0aW9uCiAgICByZXN1
bHQgPSBydW5uZXIuaW52b2tlKGNsaSwgWydpbml0JywgJy0tcGF0aCcsIHN0cih0b2RvX2ZpbGUp
XSkKCiAgICAjIFVzZSBhIHNpbXBsZSwgc2luZ2xlLWxpbmUgYXNzZXJ0aW9uLiBQeXRlc3Qgd2ls
bCBwcmludCB0aGUgb3V0cHV0IG9uIGZhaWx1cmUuCiAgICBhc3NlcnQgcmVzdWx0LmV4aXRfY29k
ZSA9PSAwLCByZXN1bHQub3V0cHV0CgogICAgIyBDaGVjayBmb3IgdGhlIGV4cGVjdGVkIHN1Y2Nl
c3MgbWVzc2FnZSB3aXRoIHRoZSBmdWxsIHBhdGgKICAgIGFzc2VydCBmIsOpKyBDcmVhdGVkIHRv
ZG8gZmlsZSBhdCB7c3RyKHRvZG9fZmlsZSl9IiBpbiByZXN1bHQub3V0cHV0CiAgICBhc3NlcnQg
dG9kb19maWxlLmV4aXN0cygpCgogICAgIyBUZXN0IHJ1bm5pbmcgaW5pdCBhZ2FpbiB0byBlbnN1
cmUgaXQgcmVwb3J0cyB0aGUgZmlsZSBleGlzdHMKICAgIHJlc3VsdF9yZXJ1biA9IHJ1bm5lci5p
bnZva2UoY2xpLCBbJ2luaXQnLCAnLS1wYXRoJywgc3RyKHRvZG9fZmlsZSkpXSkKICAgIGFzc2Vy
dCAiYWxyZWFkeSBleGlzdHMiIGluIHJlc3VsdF9yZXJ1bi5vdXRwdXQKCmRlZiB0ZXN0X3Byb2Nl
c3NfY29tbWFuZChtb2NrX2hvbWVfZGlyLCB0bXBfcGF0aCwgbW9ja2VyKToKICAgICMgUk9CVVNU
IE1PQ0tJTkcgUEFUVEVSTgogICAgbW9ja190b2RheSA9IGRhdGUoMjAyNSwgOCwgMjApCiAgICBt
b2NrZWRfZGF0ZSA9IG1vY2tlci5wYXRjaCgnb3RtLnBhcnNlci5kYXRlJykKICAgIG1vY2tlZF9k
YXRlLnRvZGF5LnJldHVybl92YWx1ZSA9IG1vY2tfdG9kYXkKCiAgICB0b2RvX2ZpbGUgPSB0bXBf
cGF0aCAvICJ0b2RvLnR4dCIKICAgIHRvZG9fZmlsZS53cmldGVfdGV4dCgiIyMjLS0tdG9kby0t
LSMjXG5hIHRhc2tcbiMjIy0tLXRvZG8gZW5kLS0tIyMiKQogICAgcnVubmVyID0gQ2xpUnVubmVy
KCkKICAgIHJlc3VsdCA9IHJ1bm5lci5pbnZva2UoY2xpLCBbJ3Byb2Nlc3MnLCBzdHIodG9kb19m
aWxlKV0pCiAgICBhc3NlcnQgcmVzdWx0LmV4aXRfY29kZSA9PSAwCiAgICB1cGRhdGVkX2NvbnRl
bnQgPSB0b2RvX2ZpbGUucmVhZF90ZXh0KCkKICAgIGFzc2VydCAiMSBhIHRhc2siIGluIHVwZGF0
ZWRfY29udGVudAoKZGVmIHRlc3RfZG9uZV9jb21tYW5kKG1vY2tfaG9tZV9kaXIsIHRtcF9wYXRo
LCBtb2NrZXIpOgogICAgIyBST0JVU1QgTU9DS0lORyBQQVRURVJOCiAgICBtb2NrX3RvZGF5ID0g
ZGF0ZSgyMDI1LCA4LCAyMCkKICAgIG1vY2tlZF9wYXJzZXJfZGF0ZSA9IG1vY2tlci5wYXRjaCgn
b3RtLnBhcnNlci5kYXRlJykKICAgIG1vY2tlZF9wYXJzZXJfZGF0ZS50b2RheS5yZXR1cm5fdmFs
dWUgPSBtb2NrX3RvZGF5CiAgICBtb2NrZWRfcHJvY2Vzc29yX2RhdGUgPSBtb2NrZXIucGF0Y2go
J290bS5wcm9jZXNzb3IuZGF0ZScpCiAgICBtb2NrZWRfcHJvY2Vzc29yX2RhdGUudG9kYXkucmV0
dXJuX3ZhbHVlID0gbW9ja190b2RheQogICAgCiAgICB0b2RvX2ZpbGUgPSB0bXBfcGF0aCAvICJ0
b2RvLnR4dCIKICAgIHRvZG9fZmlsZS53cmldGVfdGV4dCgiIyMjLS0tdG9kby0tLSMjXG5hbiBl
eGlzdGluZyB0YXNrXG4jIyMtLS10b2RvIGVuZC0tLSNcbiIpCiAgICBydW5uZXIgPSBDbGlSdW5u
ZXIoKQogICAgcnVubmVyLmludm9rZShjbGksIFsncHJvY2VzcycsIHN0cih0b2RvX2ZpbGUpXSkK
ICAgIAogICAgcmVzdWx0ID0gcnVubmVyLmludm9rZShjbGksIFsnZG9uZScsICcxJywgc3RyKHRv
ZG9fZmlsZSkpXSkKICAgIGFzc2VydCByZXN1bHQuZXhpdF9jb2RlID09IDAKICAgIHVwZGF0ZWRf
Y29udGVudCA9IHRvZG9fZmlsZS5yZWFkX3RleHQoKQogICAgYXNzZXJ0ICJ4IDEgYW4gZXhpc3Rp
bmcgdGFzayIgaW4gdXBkYXRlZF9jb250ZW50Cg==
"""

    # 2. Create a backup
    try:
        shutil.copy2(file_to_overwrite, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_overwrite} not found. Aborting.")
        return

    # 3. Decode and overwrite the target file
    try:
        # Decode the Base64 string (ASCII) into bytes
        decoded_bytes = base64.b64decode(b64_content_string.strip().encode('ascii'))
        with open(file_to_overwrite, 'wb') as f: # Write in binary mode
            f.write(decoded_bytes)
        print(f"✅ Successfully overwrote {file_to_overwrite}.")
    except Exception as e:
        print(f"❌ An error occurred during file write: {e}")
        return

    # 4. Verify the fix by running the full test suite
    print("\n--- Verifying the final fix by running the full test suite ---")
    try:
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("\n✅✅✅ ALL TESTS PASSED! The project is fixed. ✅✅✅")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("\n❌ CRITICAL FAILURE: Tests still failed unexpectedly.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    final_foolproof_fix()
