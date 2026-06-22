import requests
import pandas as pd
import re
from email import policy
from email.parser import BytesParser
from fpdf import FPDF

# ====================== CONFIGURATION ======================
GITHUB_USERNAME = "zrtrmwps8y-lgtm"
REPO_NAME = "email-forensics"
BRANCH = "main"

# Add more filenames here as needed
FILES_TO_PROCESS = [
    "2026-05-20_Re__Urgent__Formal_Complaint_Against_Unethical_Pra.eml",
    "2026-05-23_Re__Urgent__Formal_Complaint_Against_Unethical_Pra.eml",
    "2026-05-23_Re__Urgent__Formal_Complaint_Against_Unethical_Pra 2.txt",
    "2026-05-23_Re__Urgent__Formal_Complaint_Against_Unethical_Pra 3.txt",
    "2026-06-10_Re__Urgent__Formal_Complaint_Against_Unethical_Pra.eml",
    "2026-06-04_Re__Urgent__Formal_Complaint_Against_Unethical_Pra.eml",
]

OUTPUT_CSV = "reports/Message_ID_Genealogy_Report.csv"
OUTPUT_PDF = "reports/Message_ID_Genealogy_Report.pdf"
# ===========================================================

def extract_case_id(text):
    if not text:
        return ""
    match = re.search(r'CaseId\s*:\s*(2605\d{6,10})', text, re.IGNORECASE)
    if match:
        return match.group(1)
    match = re.search(r'(2605\d{6,10})', text)
    if match:
        return match.group(1)
    return ""

def get_raw_url(filename):
    return f"https://raw.githubusercontent.com/{GITHUB_USERNAME}/{REPO_NAME}/{BRANCH}/{filename}"

def parse_email(content):
    try:
        msg = BytesParser(policy=policy.default).parsebytes(content)
        subject = msg.get("Subject", "")
        body = msg.get_payload()
        if isinstance(body, bytes):
            body = body.decode(errors="ignore")
        full_text = f"{subject} {body}" if body else subject

        return {
            "Date": msg.get("Date", ""),
            "From (Sender)": msg.get("From", ""),
            "To (Receiver)": msg.get("To", ""),
            "Subject": subject,
            "Case ID": extract_case_id(full_text),
            "Message-ID": msg.get("Message-ID", ""),
            "In-Reply-To": msg.get("In-Reply-To", ""),
        }
    except Exception as e:
        return {"Error": str(e)}

def create_pdf(df, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Message-ID Genealogy Report - Axis Bank Case", ln=True, align="C")
    pdf.ln(8)

    pdf.set_font("Arial", "B", 8)
    headers = ["Date", "Sender", "Receiver", "Case ID", "Message-ID", "In-Reply-To"]
    col_widths = [28, 48, 48, 28, 55, 55]

    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 8, header, border=1)
    pdf.ln()

    pdf.set_font("Arial", size=7)
    for _, row in df.iterrows():
        for i, col in enumerate(headers):
            value = str(row.get(col, ""))[:45]
            pdf.cell(col_widths[i], 7, value, border=1)
        pdf.ln()

    pdf.output(filename)

def main():
    data = []
    print("Downloading and parsing files from GitHub...")

    for filename in FILES_TO_PROCESS:
        print(f"Processing: {filename}")
        url = get_raw_url(filename)
        try:
            response = requests.get(url, timeout=15)
            if response.status_code == 200:
                parsed = parse_email(response.content)
                parsed["File Name"] = filename
                data.append(parsed)
            else:
                print(f"  Failed (Status: {response.status_code})")
        except Exception as e:
            print(f"  Error: {e}")

    if not data:
        print("No data extracted.")
        return

    df = pd.DataFrame(data)
    df = df[["File Name", "Date", "From (Sender)", "To (Receiver)", "Subject", "Case ID", "Message-ID", "In-Reply-To"]]

    # Create reports folder if needed
    import os
    os.makedirs("reports", exist_ok=True)

    df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nCSV saved: {OUTPUT_CSV}")

    create_pdf(df, OUTPUT_PDF)
    print(f"PDF saved: {OUTPUT_PDF}")

if __name__ == "__main__":
    main()
