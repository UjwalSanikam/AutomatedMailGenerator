# 📧 Automated Payment Reminder System

A robust, full-stack Flask application designed for **Emvoi Pharma** to automate the process of sending payment reminders to clients. This tool eliminates manual follow-ups by merging customer contact data with financial overdue reports and sending professional, consolidated email alerts.

## 🚀 Features

- **Smart Data Merging:** Automatically links "Client Master" lists with "Overdue Bill" reports using fuzzy column matching.
- **Dynamic Previews:** Provides a searchable, interactive UI to review and select specific parties before sending emails.
- **Consolidated Billing:** Groups multiple overdue invoices for a single client into one professional HTML email table.
- **Background Processing:** Uses Python `threading` to handle email dispatching without freezing the user interface.
- **Responsive Dashboard:** Modern, glassmorphic UI with Dark Mode support and real-time status tracking.
- **Secure Authentication:** Implements auto-generated secure secret keys and protected session management.

## 🛠️ Tech Stack

- **Backend:** Python (Flask)
- **Data Processing:** Pandas (Excel/CSV manipulation)
- **Automation:** SMTPLIB (Email protocols), Threading
- **Frontend:** HTML5, CSS3 (Custom animations), JavaScript (AJAX status polling)
- **Security:** Secrets module for session security

## 📦 Installation & Setup

1. **Clone the repository:**
   \`\`\`bash
   git clone https://github.com/your-username/your-repo-name.git
   cd your-repo-name
   \`\`\`

2. **Install dependencies:**
   \`\`\`bash
   pip install flask pandas openpyxl
   \`\`\`

3. **Configure Email Credentials:**
   Open \`app.py\` and update the following lines with your Zoho/Gmail SMTP credentials:
   \`\`\`python
   EMAIL = "yourmail@gmail.com"
   PASSWORD = "your-api-key"
   \`\`\`

4. **Run the application:**
   \`\`\`bash
   python app.py
   \`\`\`
   Access the app at \`http://127.0.0.1:5000\`

## 📊 How it Works

1. **Upload:** Provide two Excel files—one with client emails and one with outstanding balances.
2. **Preview:** The system filters for payments due within the next 48 hours and displays them in a table.
3. **Select & Send:** Select specific clients and click "Send." The system generates a custom HTML table for each client including Document Number, Due Date, and Bank Details for Emvoi Pharma.
4. **Log:** All sent emails are automatically logged to \`logs/sent_emails_log.csv\` for audit purposes.

## 🛡️ Project Context
Developed as part of a professional automation suite for **Emvoi Pharma** to streamline accounts receivable and improve cash flow management through software-driven solutions.

---
**Maintained by:** Ujwal Sanikam L
