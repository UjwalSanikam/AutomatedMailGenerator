from flask import Flask, request, render_template_string, redirect, url_for, session, flash, jsonify
import pandas as pd
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import secrets
import os
import threading
import json

app = Flask(__name__)

# Auto-generate a secure secret key
app.secret_key = secrets.token_hex(16)

# --- Change based on your requirement ---
EMAIL = "yourmail@gmail.com"
PASSWORD = "your api key"

# --- Directory & Status Setup ---
LOG_DIR = "logs"
TEMP_DIR = "temp_files"
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "sent_emails_log.csv")

# --- CSS Styles (No changes needed) ---
css_style = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap');
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css');
    :root { --bg-grad-start: #667eea; --bg-grad-end: #764ba2; --bg-color: #f0f2f5; --card-bg-color: #ffffff; --text-color: #333; --text-muted-color: #6c757d; --border-color: #ddd; --accent-color-1: #667eea; --accent-color-2: #764ba2; --shadow-color: rgba(0, 0, 0, 0.1); --success-color: #28a745; --success-bg-color: rgba(40, 167, 69, 0.1); --error-color: #721c24; --error-bg-color: #f8d7da; --error-border-color: #f5c6cb; }
    [data-theme="dark"] { --bg-grad-start: #232526; --bg-grad-end: #414345; --bg-color: #121212; --card-bg-color: #1e1e1e; --text-color: #e0e0e0; --text-muted-color: #a0a0a0; --border-color: #444; --accent-color-1: #8A2BE2; --accent-color-2: #4B0082; --shadow-color: rgba(0, 0, 0, 0.4); --success-color: #28a745; --success-bg-color: rgba(40, 167, 69, 0.2); --error-bg-color: #2b1c1d; --error-border-color: #5c2a32; --error-color: #f5c6cb; }
    body { font-family: 'Poppins', sans-serif; margin: 0; padding: 20px; background: var(--bg-color); color: var(--text-color); display: flex; justify-content: center; align-items: center; min-height: 100vh; transition: background-color 0.3s, color 0.3s; }
    body::before { content: ''; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: linear-gradient(135deg, var(--bg-grad-start), var(--bg-grad-end)); z-index: -1; opacity: 1; transition: opacity 0.3s; }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(-20px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes rowFadeIn { from { opacity: 0; transform: scale(0.95); } to { opacity: 1; transform: scale(1); } }
    @keyframes spin { to { transform: rotate(360deg); } }
    .container { background-color: var(--card-bg-color); padding: 30px 40px; border-radius: 12px; box-shadow: 0 10px 25px var(--shadow-color); width: 100%; max-width: 900px; text-align: center; animation: fadeIn 0.6s ease-out; transition: background-color 0.3s; }
    h2 { color: var(--text-color); margin-bottom: 25px; font-weight: 600; }
    h2 .fas, h2 .fa-solid { margin-right: 10px; color: var(--accent-color-2); }
    table { border-collapse: collapse; width: 100%; margin-bottom: 25px; box-shadow: 0 4px 15px var(--shadow-color); border-radius: 8px; overflow: hidden; }
    .table tbody tr { animation: rowFadeIn 0.5s ease-out forwards; opacity: 0; }
    .table tbody tr:nth-child(1) { animation-delay: 0.1s; } .table tbody tr:nth-child(2) { animation-delay: 0.2s; } .table tbody tr:nth-child(3) { animation-delay: 0.3s; } .table tbody tr:nth-child(4) { animation-delay: 0.4s; } .table tbody tr:nth-child(5) { animation-delay: 0.5s; }
    th, td { border-bottom: 1px solid var(--border-color); padding: 12px 15px; text-align: left; vertical-align: middle; }
    th { background: linear-gradient(90deg, var(--accent-color-1), var(--accent-color-2)); color: white; font-weight: 600; text-transform: uppercase; font-size: 14px; }
    tr:nth-child(even) { background-color: rgba(0,0,0,0.02); }
    [data-theme="dark"] tr:nth-child(even) { background-color: rgba(255,255,255,0.02); }
    tr:hover { background-color: rgba(0,0,0,0.05); }
    [data-theme="dark"] tr:hover { background-color: rgba(255,255,255,0.05); }
    .amount-high { color: #d9534f; font-weight: bold; }
    .btn { padding: 12px 25px; background: linear-gradient(135deg, var(--accent-color-1), var(--accent-color-2)); color: white; border: none; cursor: pointer; border-radius: 8px; font-size: 16px; font-weight: 600; text-decoration: none; display: inline-block; margin-top: 10px; transition: transform 0.2s ease, box-shadow 0.2s ease; }
    .btn:hover:not(:disabled) { transform: translateY(-3px); box-shadow: 0 8px 15px var(--shadow-color); }
    .btn:disabled { background: #ccc; cursor: not-allowed; }
    .btn .fas { margin-right: 8px; }
    .spinner { display: inline-block; width: 18px; height: 18px; border: 3px solid rgba(255,255,255,0.3); border-radius: 50%; border-top-color: #fff; animation: spin 1s ease-in-out infinite; margin-right: 8px; vertical-align: middle; }
    .info-box { background-color: rgba(102, 126, 234, 0.1); border-left: 5px solid var(--accent-color-1); padding: 15px; margin-bottom: 25px; text-align: left; border-radius: 5px; animation: fadeIn 0.8s ease-out; }
    .info-box p { margin: 5px 0; font-weight: 600; }
    .email-list { background-color: var(--success-bg-color); padding: 15px; border-radius: 8px; color: var(--text-color); word-break: break-all; text-align: left; }
    .footer-link { margin-top: 20px; display: inline-block; color: var(--accent-color-2); text-decoration: none; font-weight: 600; }
    .footer-link:hover { text-decoration: underline; }
    .flash-container { width: 100%; max-width: 820px; margin: 0 auto 20px auto; }
    .alert { padding: 15px; margin-bottom: 10px; border-radius: 8px; position: relative; text-align: left; animation: fadeIn 0.5s ease-out; }
    .alert-error { background-color: var(--error-bg-color); color: var(--error-color); border: 1px solid var(--error-border-color); }
    .closebtn { margin-left: 15px; color: inherit; font-weight: bold; float: right; font-size: 22px; line-height: 20px; cursor: pointer; transition: 0.3s; }
    .closebtn:hover { color: var(--text-color); }
    .search-container { display: flex; gap: 15px; margin-bottom: 20px; justify-content: center; }
    .search-wrapper { position: relative; width: 100%; max-width: 350px; }
    .search-input { width: 100%; padding: 12px 20px 12px 40px; border: 1px solid var(--border-color); border-radius: 25px; font-size: 16px; font-family: 'Poppins', sans-serif; transition: box-shadow 0.3s ease, background-color 0.3s, color 0.3s; box-sizing: border-box; background-color: var(--card-bg-color); color: var(--text-color); }
    .search-input:focus { outline: none; box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.3); border-color: var(--accent-color-1); }
    .search-icon { position: absolute; left: 15px; top: 50%; transform: translateY(-50%); color: #aaa; }
    .no-results-row td { text-align: center; color: var(--text-muted-color); font-style: italic; padding: 20px; }
    .file-drop-area { position: relative; border: 2px dashed var(--border-color); border-radius: 8px; padding: 30px; margin-bottom: 20px; cursor: pointer; transition: border-color 0.3s, background-color 0.3s; }
    .file-drop-area.drag-over { border-color: var(--accent-color-1); background-color: rgba(102, 126, 234, 0.05); }
    .file-input { position: absolute; top: 0; left: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; }
    .file-msg { color: var(--text-muted-color); }
    .file-icon { font-size: 24px; color: var(--accent-color-2); margin-bottom: 10px; }
    .theme-switch-wrapper { position: fixed; top: 20px; right: 20px; z-index: 100; }
    .theme-switch { display: inline-block; height: 34px; position: relative; width: 60px; }
    .theme-switch input { display:none; }
    .slider { background-color: #ccc; bottom: 0; cursor: pointer; left: 0; position: absolute; right: 0; top: 0; transition: .4s; }
    .slider:before { background-color: #fff; bottom: 4px; content: ""; height: 26px; left: 4px; position: absolute; transition: .4s; width: 26px; }
    input:checked + .slider { background-color: var(--accent-color-1); }
    input:checked + .slider:before { transform: translateX(26px); }
    .slider.round { border-radius: 34px; }
    .slider.round:before { border-radius: 50%; content: '☀️'; display: flex; justify-content: center; align-items: center; }
    input:checked + .slider.round:before { content: '🌙'; }
    th.checkbox-cell, td.checkbox-cell { width: 1%; text-align: center; }
    input[type="checkbox"] { transform: scale(1.5); cursor: pointer; accent-color: var(--accent-color-2); }
</style>
"""

# --- HTML Templates (No changes needed) ---
theme_toggle_html = """
<div class="theme-switch-wrapper"> <label class="theme-switch" for="checkbox"> <input type="checkbox" id="checkbox" /> <div class="slider round"></div> </label> </div>
<script>
    const themeToggle = document.getElementById('checkbox'); const currentTheme = localStorage.getItem('theme');
    function setTheme(theme) { document.body.setAttribute('data-theme', theme); localStorage.setItem('theme', theme); if (theme === 'dark') { themeToggle.checked = true; } else { themeToggle.checked = false; } }
    if (currentTheme) { setTheme(currentTheme); } else { setTheme('light'); }
    themeToggle.addEventListener('change', function() { if (this.checked) { setTheme('dark'); } else { setTheme('light'); } });
</script>
"""
html_upload = f'''
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Upload Payment Sheet</title>{css_style}</head><body>
{theme_toggle_html}
<div style="width: 100%; max-width: 900px;">
    <div class="flash-container">
        {{% with messages = get_flashed_messages(with_categories=true) %}} {{% if messages %}} {{% for category, message in messages %}}
        <div class="alert alert-{{{{ category }}}}"> <span class="closebtn" onclick="this.parentElement.style.display='none';">&times;</span> <strong>Error!</strong> {{{{ message }}}} </div>
        {{% endfor %}} {{% endif %}} {{% endwith %}}
    </div>
    <div class="container">
        <h2><i class="fas fa-file-upload"></i>Upload Payment Sheets</h2>
        <form id="upload-form" action="{{{{ url_for('preview') }}}}" method="post" enctype="multipart/form-data">
            
            <p style="text-align:left; font-weight:600; margin-bottom:10px;">1. Upload <b>Client Names and Mail IDs</b></p>
            <div class="file-drop-area" id="drop-area-1">
            <i class="fas fa-users file-icon"></i>
            <span class="file-msg" id="file-msg-1">Drag & drop <b>Client Details</b> Excel file, or click</span>
            <input class="file-input" type="file" name="party_file" accept=".xlsx,.xls" required>
            </div>

            <p style="text-align:left; font-weight:600; margin-top:20px; margin-bottom:10px;">2. Upload Overdue Bills (with Amounts & Due Dates)</p>
            <div class="file-drop-area" id="drop-area-2">
                <i class="fas fa-file-invoice-dollar file-icon"></i>
                <span class="file-msg" id="file-msg-2">Drag & drop Overdue Bills Excel file, or click</span>
                <input class="file-input" type="file" name="bills_file" accept=".xlsx,.xls" required>
            </div>

            <button type="submit" class="btn"><i class="fas fa-eye"></i>Upload and Preview</button>
        </form>
    </div>
</div>
<script>
    // Basic script to update file names on selection
    document.querySelector('input[name="party_file"]').addEventListener('change', function() {{
        if (this.files.length > 0) {{ document.getElementById('file-msg-1').textContent = this.files[0].name; }}
    }});
    document.querySelector('input[name="bills_file"]').addEventListener('change', function() {{
        if (this.files.length > 0) {{ document.getElementById('file-msg-2').textContent = this.files[0].name; }}
    }});
</script>
</body></html>
'''
html_preview_template = f'''
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Payments Preview</title>{css_style}</head><body>
{theme_toggle_html}
<div class="container">
    <h2><i class="fa-solid fa-file-invoice-dollar"></i>Payment Reminders Preview</h2>
    <div class="info-box"> <p>Total Parties Selected: <span id="party-count">{{{{ total_parties }}}}</span></p> <p>Total Amount for Reminder: Rs. <span id="amount-sum">{{{{ total_amount }}}}</span></p> </div>
    <div class="search-container">
        <div class="search-wrapper"> <i class="fas fa-user search-icon"></i> <input type="text" id="nameSearchInput" class="search-input" onkeyup="filterTable()" placeholder="Search by customer name..."> </div>
        <div class="search-wrapper"> <i class="fas fa-calendar-alt search-icon"></i> <input type="text" id="dateSearchInput" class="search-input" onkeyup="filterTable()" placeholder="Search by due date (DD-MM-YYYY)..."> </div>
    </div>
    <form id="email-form" action="{{{{ url_for('send_emails') }}}}" method="post">
        <input type="hidden" name="task_id" value="{{{{ task_id }}}}"> <input type="hidden" name="selected_indices" id="selected-indices"> {{{{ table | safe }}}}
        <button id="send-btn" type="submit" class="btn"><i class="fas fa-paper-plane"></i>Send Reminder Emails</button>
        <a href="{{{{ url_for('home') }}}}" class="btn" style="background: linear-gradient(135deg, #6c757d, #343a40);"><i class="fas fa-file-alt"></i>Upload New File</a>
    </form>
</div>
<script>
    const nameSearch = document.getElementById('nameSearchInput'); const dateSearch = document.getElementById('dateSearchInput'); const table = document.querySelector('.table'); const tbody = table.getElementsByTagName('tbody')[0]; const rows = tbody.getElementsByTagName('tr'); const selectAllCheckbox = document.getElementById('select-all-checkbox'); const rowCheckboxes = document.querySelectorAll('.row-checkbox');
    function filterTable() {{ const nameFilter = nameSearch.value.toUpperCase(); const dateFilter = dateSearch.value.toUpperCase(); const noResultsRow = document.getElementById('no-results'); let visibleRowCount = 0; for (let i = 0; i < rows.length; i++) {{ if (rows[i].id === 'no-results') continue; const nameCell = rows[i].getElementsByTagName('td')[1]; const dateCell = rows[i].getElementsByTagName('td')[4]; if (nameCell && dateCell) {{ const nameText = nameCell.textContent || nameCell.innerText; const dateText = dateCell.textContent || dateCell.innerText; const nameMatch = nameText.toUpperCase().indexOf(nameFilter) > -1; const dateMatch = dateText.toUpperCase().indexOf(dateFilter) > -1; if (nameMatch && dateMatch) {{ rows[i].style.display = ""; visibleRowCount++; }} else {{ rows[i].style.display = "none"; }} }} }} if (noResultsRow) {{ noResultsRow.style.display = visibleRowCount === 0 ? "" : "none"; }} updateTotals(); }}
    function updateTotals() {{ let amountSum = 0; const selectedParties = new Set(); rowCheckboxes.forEach(checkbox => {{ if (checkbox.checked) {{ const row = checkbox.closest('tr'); const nameCell = row.getElementsByTagName('td')[1]; const amountCell = row.getElementsByTagName('td')[3]; if (nameCell) selectedParties.add(nameCell.textContent || nameCell.innerText); if (amountCell) {{ let amountText = amountCell.textContent || amountCell.innerText; amountText = amountText.replace(/[^\\d.-]/g, ''); if (amountText) {{ amountSum += parseFloat(amountText); }} }} }} }}); document.getElementById('party-count').textContent = selectedParties.size; document.getElementById('amount-sum').textContent = amountSum.toLocaleString('en-IN', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }}); }}
    selectAllCheckbox.addEventListener('change', function() {{ rowCheckboxes.forEach(checkbox => {{ const row = checkbox.closest('tr'); if (window.getComputedStyle(row).display !== 'none') {{ checkbox.checked = this.checked; }} }}); updateTotals(); }});
    rowCheckboxes.forEach(checkbox => {{ checkbox.addEventListener('change', updateTotals); }});
    document.getElementById('email-form').addEventListener('submit', function(e) {{ const selected = []; rowCheckboxes.forEach(checkbox => {{ if (checkbox.checked) {{ selected.push(checkbox.value); }} }}); if (selected.length === 0) {{ e.preventDefault(); alert('Please select at least one party to send emails to.'); return; }} document.getElementById('selected-indices').value = selected.join(','); var sendBtn = document.getElementById('send-btn'); sendBtn.disabled = true; sendBtn.innerHTML = '<span class="spinner"></span>Sending...'; }});
    window.addEventListener('load', updateTotals);
</script></body></html>
'''
html_sending_template = f'''
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Sending Emails</title>{css_style}</head><body>
{theme_toggle_html}
<div class="container">
    <h2><i class="fas fa-hourglass-start" style="color: var(--accent-color-2);"></i>Sending in Progress...</h2>
    <p>Your emails are being sent in the background.</p> <p>This page will automatically update once the process is complete.</p>
</div>
<script>
    const taskId = '{{{{ task_id }}}}';
    const interval = setInterval(() => {{
        fetch(`/status/${{taskId}}`).then(response => response.json()).then(data => {{
            if (data.status === 'completed') {{ clearInterval(interval); window.location.href = `/success/${{taskId}}`; }}
            else if (data.status === 'error') {{ clearInterval(interval); window.location.href = `/?error=background_task_failed`; }}
        }}).catch(error => {{ console.error('Error checking status:', error); clearInterval(interval); }});
    }}, 3000);
</script></body></html>
'''
html_done_template = f'''
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Emails Sent</title>{css_style}</head><body>
{theme_toggle_html}
<div class="container">
    <h2><i class="fas fa-check-circle" style="color: var(--success-color);"></i>Success!</h2>
    <p>Emails have been sent to the following addresses:</p> <div class="email-list"> {{{{ emails | safe }}}} </div>
    <a href="{{{{ url_for('home') }}}}" class="footer-link">Send More Reminders</a>
</div></body></html>
'''

### Main email sending logic (No changes needed here) ###
def send_emails_in_background(filepath, column_map, task_id):
    """
    Function to send emails in a separate thread.
    It groups bills by customer email and sends one consolidated email per customer.
    """
    status_filepath = os.path.join(TEMP_DIR, f"{task_id}.status")
    try:
        overdue_df = pd.read_csv(filepath)
        
        customer_col = column_map['customername']
        email_col = column_map['email']
        amount_col = column_map['amount']
        due_col = column_map['duedate']
        docno_col = column_map.get('docno')
        docdate_col = column_map.get('docdate')
        docvalue_col = column_map.get('docvalue')

        bills_by_email = {}
        for _, row in overdue_df.iterrows():
            recipient = str(row[email_col]).strip()
            if recipient not in bills_by_email:
                bills_by_email[recipient] = {
                    'name': row[customer_col],
                    'bills': []
                }
            bills_by_email[recipient]['bills'].append(row.to_dict())
        server = smtplib.SMTP_SSL("smtppro.zoho.com", 465)
        
        server.login(EMAIL, PASSWORD)

        sent_emails_list = []
        for email, data in bills_by_email.items():
            try:
                customer_name = data['name']
                
                bills_html = "<table style='width: 100%; border-collapse: collapse; border: 1px solid #ddd;'>"
                bills_html += "<tr style='background-color: #f2f2f2;'><th style='padding: 8px; border: 1px solid #ddd;'>Doc No</th><th style='padding: 8px; border: 1px solid #ddd;'>Doc Date</th><th style='padding: 8px; border: 1px solid #ddd;'>Due Date</th><th style='padding: 8px; border: 1px solid #ddd;'>Doc Value</th><th style='padding: 8px; border: 1px solid #ddd;'>Outstanding</th></tr>"
                for bill in data['bills']:
                    doc_no = bill.get(docno_col, 'N/A')
                    doc_date = pd.to_datetime(bill.get(docdate_col)).strftime("%d-%m-xY") if docdate_col and pd.notna(bill.get(docdate_col)) else 'N/A'
                    due_date = pd.to_datetime(bill[due_col]).strftime("%d-%m-%Y")
                    doc_value = f"{float(bill.get(docvalue_col, bill[amount_col])):,.2f}"
                    outstanding = f"{float(bill[amount_col]):,.2f}"
                    bills_html += f"<tr><td style='padding: 8px; border: 1px solid #ddd;'>{doc_no}</td><td style='padding: 8px; border: 1px solid #ddd;'>{doc_date}</td><td style='padding: 8px; border: 1px solid #ddd;'>{due_date}</td><td style='padding: 8px; border: 1px solid #ddd;'>{doc_value}</td><td style='padding: 8px; border: 1px solid #ddd;'>{outstanding}</td></tr>"
                bills_html += "</table>"
                
                subject = f"Payment Reminder - M/s. {customer_name}"
                body = f"""<html><body><p>To,<br>M/s. {customer_name}</p><p>Dear Sir/ Madam,</p><p>This is a friendly reminder regarding the following bill(s) which are due for payment:</p>{bills_html}<p>Kindly arrange to make the payment on or before the due date/s to ensure continued service and avoid any late fees.</p><p><b>OUR BANK DETAILS</b><br>Account Name : EMVOI PHARMA<br>Account No. : 107505004287<br>IFSC : ICIC0001075<br>Bank & Branch : ICICI Bank, Bellandur Bangalore</p><p>If you have already made the payment, please disregard this reminder. Thank you!</p><p>Best Regards,<br>For Emvoi Pharma</p></body></html>"""
                
                msg = MIMEMultipart()
                msg['From'] = EMAIL
                msg['To'] = email
                msg['Subject'] = subject
                msg.attach(MIMEText(body, "html"))

                server.sendmail(EMAIL, email, msg.as_string())
                sent_emails_list.append(email)
            except Exception as e:
                print(f"Failed to send email to {email}: {e}")
        
        server.quit()
        
        with open(status_filepath, 'w') as f:
            unique_sent_emails = sorted(list(set(sent_emails_list)))
            json.dump({'status': 'completed', 'sent_emails': unique_sent_emails}, f)
        
        log_cols = [col for col in [customer_col, email_col, amount_col, due_col, docno_col, docdate_col, docvalue_col] if col]
        overdue_to_save = overdue_df[log_cols].copy()
        overdue_to_save['email_sent_date'] = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        
        if os.path.exists(LOG_FILE) and os.path.getsize(LOG_FILE) > 0:
            overdue_to_save.to_csv(LOG_FILE, index=False, mode='a', header=False)
        else:
            overdue_to_save.to_csv(LOG_FILE, index=False)
            
    except Exception as e:
        print(f"FATAL ERROR in background email thread: {e}")
        with open(status_filepath, 'w') as f:
            json.dump({'status': 'error', 'message': str(e)}, f)
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

# --- Flask Routes ---
@app.route('/')
def home():
    error = request.args.get('error')
    if error == 'background_task_failed':
        flash("An error occurred while sending emails. Please check the server console for details.", "error")
    return render_template_string(html_upload)

### CORRECTED: This function now correctly handles the original index ###
@app.route('/preview', methods=['POST'])
def preview():
    party_file = request.files.get('party_file')
    bills_file = request.files.get('bills_file')

    if not party_file or not bills_file:
        flash("Please upload both the Party Master and the Overdue Bills files.", "error")
        return redirect(url_for('home'))

    try:
        party_df = pd.read_excel(party_file, engine='openpyxl')
        bills_df = pd.read_excel(bills_file, engine='openpyxl')
    except Exception as e:
        flash(f"Error reading one of the Excel files: {e}", "error")
        return redirect(url_for('home'))

    # --- Find the common column ('customername') in both dataframes ---
    def find_column(df, aliases):
        def normalize(col_name): return ''.join(c for c in str(col_name) if c.isalnum()).lower()
        normalized_to_original = {normalize(c): c for c in df.columns}
        normalized_cols = list(normalized_to_original.keys())
        found_col = next((norm_col for alias in aliases for norm_col in normalized_cols if alias in norm_col), None)
        return normalized_to_original.get(found_col)

    customer_name_aliases = ['customername', 'partyname']
    party_customer_col = find_column(party_df, customer_name_aliases)
    bills_customer_col = find_column(bills_df, customer_name_aliases)

    if not party_customer_col or not bills_customer_col:
        flash("Could not find the 'Customer Name' or 'Party Name' column in both files. This column is required to link the data.", "error")
        return redirect(url_for('home'))

    # --- MERGE the two dataframes ---
    # This is the crucial step. We are merging the bills with the party info.
    df = pd.merge(
        bills_df,
        party_df,
        left_on=bills_customer_col,
        right_on=party_customer_col,
        how='left' # 'left' join keeps all rows from bills_df
    )
    
    # After merging, if you have duplicate customer name columns, you can drop one.
    # Let's assume the one from bills_df is the primary one.
    if party_customer_col != bills_customer_col:
        df.drop(columns=[party_customer_col], inplace=True)


    # --- FROM THIS POINT ON, THE REST OF THE FUNCTION IS THE SAME ---
    # It will now work on the newly merged 'df' DataFrame.

    COLUMN_ALIASES = {
        'customername': ['customername', 'partyname'], 'email': ['email'], 'duedate': ['duedate'],
        'amount': ['outstanding', 'out standing', 'outstandingamount', 'amount'], 'docno': ['docno', 'documentno', 'billno'],
        'docdate': ['docdate', 'documentdate', 'billdate'], 'docvalue': ['docvalue', 'documentvalue', 'billvalue']
    }
    def normalize(col_name): return ''.join(c for c in str(col_name) if c.isalnum()).lower()
    normalized_to_original = {normalize(c): c for c in df.columns}
    # ... the rest of your original function continues from here ...
    normalized_cols = list(normalized_to_original.keys())
    final_column_map = {}
    for key, aliases in COLUMN_ALIASES.items():
        found_normalized_col = next((norm_col for alias in aliases for norm_col in normalized_cols if alias in norm_col), None)
        if found_normalized_col:
            final_column_map[key] = normalized_to_original[found_normalized_col]
    for key in ['customername', 'email', 'amount', 'duedate']:
        if key not in final_column_map:
            flash(f"A required column for '{key}' could not be found. Please check your Excel file.", "error")
            return redirect(url_for('home'))
            
    due_col = final_column_map['duedate']
    df[due_col] = pd.to_datetime(df[due_col], errors='coerce')

    cutoff_date = pd.Timestamp.today().normalize() + pd.Timedelta(days=2)
    overdue = df[df[due_col] <= cutoff_date].copy()

    if overdue.empty:
        flash("No payments are overdue or due within the next 2 days.", "error")
        return redirect(url_for('home'))

    # CORRECTED: Reset the index here to create the 'index' column which holds the original row number
    overdue.reset_index(inplace=True)

    task_id = secrets.token_hex(16)
    temp_filepath = os.path.join(TEMP_DIR, f"{task_id}.csv")
    # Now save the dataframe that INCLUDES the new 'index' column
    overdue.to_csv(temp_filepath, index=False)
    session[f'col_map_{task_id}'] = final_column_map

    # Use this dataframe for the preview
    preview_df = overdue.copy()
    amount_col_orig = final_column_map['amount']
    preview_df[amount_col_orig] = pd.to_numeric(preview_df[amount_col_orig], errors='coerce').fillna(0)
    def highlight_amount(val):
        try:
            val_float = float(val)
            formatted_val = "{:,.2f}".format(val_float)
            return f'<span class="amount-high">{formatted_val}</span>' if val_float > 100000 else formatted_val
        except (ValueError, TypeError): return val
    preview_df['highlighted_amount'] = preview_df[amount_col_orig].apply(highlight_amount)
    preview_df['formatted_duedate'] = pd.to_datetime(preview_df[final_column_map['duedate']]).dt.strftime('%d-%m-%Y')
    
    table_body = ""
    for _, row in preview_df.iterrows():
        # The checkbox value now correctly uses the 'index' column
        table_body += f"""<tr> <td class="checkbox-cell"><input type="checkbox" class="row-checkbox" value="{row['index']}" checked></td> <td>{row[final_column_map['customername']]}</td> <td>{row[final_column_map['email']]}</td> <td>{row['highlighted_amount']}</td> <td>{row['formatted_duedate']}</td> </tr>"""
    no_results_html = '<tr id="no-results" style="display: none;"><td colspan="5" class="no-results-row">No results found</td></tr>'
    table_html = f"""<table class="table" id="preview-table"> <thead> <tr> <th class="checkbox-cell"><input type="checkbox" id="select-all-checkbox" checked></th> <th>Customer Name</th><th>Email</th><th>Amount</th><th>Due Date</th> </tr> </thead> <tbody> {table_body} {no_results_html} </tbody> </table>"""
    
    total_amount = overdue[final_column_map['amount']].sum()
    total_parties = overdue[final_column_map['customername']].nunique()
    
    return render_template_string(html_preview_template, table=table_html, total_amount=f'{total_amount:,.2f}', total_parties=total_parties, task_id=task_id)

### CORRECTED: This function now correctly filters using the 'index' column ###
@app.route('/send_emails', methods=['POST'])
def send_emails():
    task_id = request.form.get('task_id')
    selected_indices_str = request.form.get('selected_indices')
    if not task_id or not selected_indices_str:
        flash("Missing task ID or selected parties. Please try again.", "error")
        return redirect(url_for('home'))

    temp_filepath = os.path.join(TEMP_DIR, f"{task_id}.csv")
    column_map = session.get(f'col_map_{task_id}')
    if not os.path.exists(temp_filepath) or column_map is None:
        flash("Your session has expired. Please upload the file again.", "error")
        return redirect(url_for('home'))
        
    try:
        selected_indices = [int(i) for i in selected_indices_str.split(',')]
        full_df = pd.read_csv(temp_filepath)

        # CORRECTED: Filter by checking if the value in the 'index' column is in our list
        selected_df = full_df[full_df['index'].isin(selected_indices)]
        
        selected_df.to_csv(temp_filepath, index=False) 

    except Exception as e:
        flash(f"Error processing selected rows: {e}", "error")
        return redirect(url_for('home'))

    status_filepath = os.path.join(TEMP_DIR, f"{task_id}.status")
    with open(status_filepath, 'w') as f: json.dump({'status': 'sending'}, f)
    email_thread = threading.Thread(target=send_emails_in_background, args=(temp_filepath, column_map, task_id))
    email_thread.start()
    return render_template_string(html_sending_template, task_id=task_id)

@app.route('/status/<task_id>')
def status(task_id):
    status_filepath = os.path.join(TEMP_DIR, f"{task_id}.status")
    if not os.path.exists(status_filepath): return jsonify({'status': 'unknown'})
    try:
        with open(status_filepath, 'r') as f: status_info = json.load(f)
        return jsonify(status_info)
    except (IOError, json.JSONDecodeError): return jsonify({'status': 'pending'})

@app.route('/success/<task_id>')
def success(task_id):
    status_filepath = os.path.join(TEMP_DIR, f"{task_id}.status")
    if not os.path.exists(status_filepath):
        flash("Could not retrieve task results. It might have expired.", "error")
        return redirect(url_for('home'))
    try:
        with open(status_filepath, 'r') as f: status_info = json.load(f)
        if status_info['status'] != 'completed': raise ValueError("Task not completed.")
    except Exception:
        flash("Could not retrieve completed task results.", "error")
        return redirect(url_for('home'))
    finally:
         if os.path.exists(status_filepath): os.remove(status_filepath)
    session.pop(f'col_map_{task_id}', None)
    sent_emails = status_info.get('sent_emails', [])
    email_display_html = "<br>".join(sent_emails)
    return render_template_string(html_done_template, emails=email_display_html)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)