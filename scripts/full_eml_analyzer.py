from email import message_from_binary_file, policy
import hashlib
import re
from datetime import datetime
import sys

def hash_file(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for block in iter(lambda: f.read(4096), b""):
            sha256.update(block)
    return sha256.hexdigest()

def analyze_eml(file_path):
    print(f"\n{'='*70}")
    print(f"📧 EMAIL FORENSICS FULL ANALYSIS REPORT")
    print(f"File     : {file_path}")
    print(f"SHA256   : {hash_file(file_path)}")
    print(f"Time     : {datetime.now()}")
    print(f"{'='*70}\n")

    with open(file_path, 'rb') as f:
        msg = message_from_binary_file(f, policy=policy.default)

    print("📌 BASIC INFO")
    print(f"Subject  : {msg.get('Subject', 'None')}")
    print(f"From     : {msg.get('From', 'None')}")
    print(f"To       : {msg.get('To', 'None')}")
    print(f"Date     : {msg.get('Date', 'None')}")

    print("\n🔍 IMPORTANT HEADERS")
    key_headers = ['Received', 'Authentication-Results', 'Message-ID', 
                   'Return-Path', 'X-Originating-IP', 'X-Mailer', 'Reply-To']
    for header in key_headers:
        values = msg.get_all(header)
        if values:
            print(f"{header}:")
            for v in values:
                print(f"   {v}")

    print("\n🚨 SPOOFING CHECKS")
    from_addr = msg.get('From')
    reply_to = msg.get('Reply-To')
    if reply_to and from_addr and str(reply_to).lower() != str(from_addr).lower():
        print("⚠️  POSSIBLE SPOOFING: Reply-To differs from From")

    print("\n📝 EMAIL BODY PREVIEW")
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                body = part.get_payload(decode=True).decode(errors='ignore')
                break
    else:
        body = msg.get_payload(decode=True).decode(errors='ignore')
    print(body[:800] + "..." if len(body) > 800 else body)

    print("\n🔗 EXTRACTED LINKS")
    links = re.findall(r'https?://[^\s<>"]+|www\.[^\s<>"]+', body)
    for i, link in enumerate(links[:15], 1):
        print(f"{i}. {link}")

    print("\n📎 ATTACHMENTS")
    attachments = []
    for part in msg.walk():
        if part.get_filename():
            fn = part.get_filename()
            attachments.append(fn)
            print(f"   📄 {fn}  ({part.get_content_type()})")
    if not attachments:
        print("   No attachments found.")

    print(f"\n✅ Full analysis completed.\n")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        analyze_eml(sys.argv[1])
    else:
        print("Usage: python scripts/full_eml_analyzer.py samples/yourfile.eml")
