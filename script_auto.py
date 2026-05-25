import requests
import concurrent.futures
from urllib.parse import urlparse
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox, ttk
import re
import json
from datetime import datetime

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def check_email_amazon(email):
    """Check Amazon by attempting password reset"""
    url = "https://www.amazon.com/ap/fp"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "email": email,
        "continue": "https://www.amazon.com/"
    }
    try:
        response = requests.post(url, headers=headers, data=data, timeout=10, allow_redirects=False)
        # If email exists, Amazon shows a message about sending instructions
        if response.status_code == 200 and ("sent" in response.text.lower() or "instructions" in response.text.lower()):
            return True
        # Check for specific error messages indicating email doesn't exist
        if response.status_code == 200 and "cannot find" in response.text.lower():
            return False
    except:
        pass
    return False

def check_email_paypal(email):
    """Check PayPal by attempting login with wrong password"""
    url = "https://www.paypal.com/signin"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "login_email": email,
        "login_password": "wrongpassword123"
    }
    try:
        session = requests.Session()
        # First get the login page to retrieve cookies/tokens
        session.get(url, headers=headers, timeout=10)
        response = session.post(url, headers=headers, data=data, timeout=10, allow_redirects=False)
        
        # If email exists, we get a password error, not an email error
        if response.status_code == 400 or response.status_code == 401:
            try:
                resp_json = response.json()
                if "PASSWORD" in str(resp_json) or "password" in str(resp_json).lower():
                    return True
                if "EMAIL" in str(resp_json) or "email" in str(resp_json).lower():
                    return False
            except:
                pass
        # If redirected after login attempt with wrong password, email exists
        if response.status_code == 302:
            return True
    except:
        pass
    return False

def check_email_apple(email):
    """Check Apple ID by attempting password reset"""
    url = "https://iforgot.apple.com/password/verify/appleid"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "text/html,application/xhtml+xml"
    }
    data = {
        "appleid": email,
        "flow": "forgot"
    }
    try:
        response = requests.post(url, headers=headers, data=data, timeout=10, allow_redirects=False)
        # Apple returns different responses based on whether the Apple ID exists
        if response.status_code == 302 or response.status_code == 200:
            location = response.headers.get("Location", "")
            if "challenge" in location.lower() or "verify" in location.lower():
                return True
            if response.status_code == 200 and ("send" in response.text.lower() or "code" in response.text.lower()):
                return True
    except:
        pass
    return False

def check_email_netflix(email):
    """Check Netflix by attempting password reset"""
    url = "https://www.netflix.com/loginhelp"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json, text/javascript, */*"
    }
    data = {
        "email": email,
        "action": "send_email"
    }
    try:
        response = requests.post(url, headers=headers, data=data, timeout=10, allow_redirects=False)
        # Netflix returns success if email exists
        if response.status_code == 200:
            try:
                resp_json = response.json()
                if resp_json.get("success") == True or "sent" in str(resp_json).lower():
                    return True
                if "not found" in str(resp_json).lower() or "doesn't exist" in str(resp_json).lower():
                    return False
            except:
                pass
            if "sent" in response.text.lower() or "email" in response.text.lower():
                return True
    except:
        pass
    return False

def check_email_spotify(email):
    """Check Spotify by attempting password reset"""
    url = "https://www.spotify.com/api/password-reset/request/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json"
    }
    data = {
        "email": email
    }
    try:
        response = requests.post(url, headers=headers, data=data, timeout=10, allow_redirects=False)
        # Spotify returns different status codes/messages based on email existence
        if response.status_code == 200:
            try:
                resp_json = response.json()
                if resp_json.get("status") == "success" or "sent" in str(resp_json).lower():
                    return True
                if "not found" in str(resp_json).lower() or "doesn't exist" in str(resp_json).lower():
                    return False
            except:
                pass
        # Sometimes returns 204 No Content for non-existent emails
        if response.status_code == 204:
            return False
    except:
        pass
    return False

def check_email(email):
    results = {
        "email": email,
        "amazon": False,
        "paypal": False,
        "apple": False,
        "netflix": False,
        "spotify": False
    }

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        future_amazon = executor.submit(check_email_amazon, email)
        future_paypal = executor.submit(check_email_paypal, email)
        future_apple = executor.submit(check_email_apple, email)
        future_netflix = executor.submit(check_email_netflix, email)
        future_spotify = executor.submit(check_email_spotify, email)

        results["amazon"] = future_amazon.result()
        results["paypal"] = future_paypal.result()
        results["apple"] = future_apple.result()
        results["netflix"] = future_netflix.result()
        results["spotify"] = future_spotify.result()

    return results

class EmailCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Email Checker - Advanced")
        self.root.geometry("900x700")
        
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        
        self.create_widgets()

    def create_widgets(self):
        # Main frame with padding
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = tk.Label(main_frame, text="📧 Email Account Checker", font=("Helvetica", 16, "bold"))
        title_label.pack(pady=(0, 10))

        # Frame for email input
        input_frame = tk.LabelFrame(main_frame, text="Email Input", padx=10, pady=10)
        input_frame.pack(pady=5, fill=tk.BOTH, expand=True)

        tk.Label(input_frame, text="Enter Emails (one per line):", font=("Arial", 10, "bold")).pack(anchor=tk.W)

        self.email_text = scrolledtext.ScrolledText(input_frame, height=10, width=80, font=("Courier", 10))
        self.email_text.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        # Email count label
        self.email_count_label = tk.Label(input_frame, text="Total emails: 0", fg="blue")
        self.email_count_label.pack(anchor=tk.W, pady=(5, 0))
        self.email_text.bind('<KeyRelease>', self.update_email_count)

        # Frame for buttons
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="📂 Load from File", command=self.load_from_file, bg="#4CAF50", fg="white", padx=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="✅ Check Emails", command=self.check_emails, bg="#2196F3", fg="white", padx=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="🗑️ Clear Results", command=self.clear_results, bg="#f44336", fg="white", padx=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="💾 Save Results", command=self.save_results, bg="#FF9800", fg="white", padx=10).pack(side=tk.LEFT, padx=5)

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=(5, 0))

        # Status label
        self.status_label = tk.Label(main_frame, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(fill=tk.X, pady=(5, 0))

        # Frame for results
        results_frame = tk.LabelFrame(main_frame, text="Results", padx=10, pady=10)
        results_frame.pack(pady=10, fill=tk.BOTH, expand=True)

        tk.Label(results_frame, text="Results:", font=("Arial", 10, "bold")).pack(anchor=tk.W)

        self.results_text = scrolledtext.ScrolledText(results_frame, height=20, width=80, font=("Courier", 9))
        self.results_text.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        # Statistics frame
        stats_frame = tk.Frame(main_frame)
        stats_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.stats_label = tk.Label(stats_frame, text="", fg="green", font=("Arial", 9, "bold"))
        self.stats_label.pack(anchor=tk.W)

    def update_email_count(self, event=None):
        emails = self.email_text.get(1.0, tk.END).strip().split('\n')
        emails = [email.strip() for email in emails if email.strip()]
        self.email_count_label.config(text=f"Total emails: {len(emails)}")

    def load_from_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            try:
                with open(file_path, "r", encoding='utf-8') as f:
                    emails = f.read()
                    self.email_text.delete(1.0, tk.END)
                    self.email_text.insert(tk.END, emails)
                    self.update_email_count()
                    messagebox.showinfo("Success", f"Loaded emails from {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {e}")

    def check_emails(self):
        emails = self.email_text.get(1.0, tk.END).strip().split('\n')
        emails = [email.strip() for email in emails if email.strip()]
        
        # Filter valid emails
        valid_emails = []
        invalid_emails = []
        for email in emails:
            if validate_email(email):
                valid_emails.append(email)
            else:
                invalid_emails.append(email)

        if not valid_emails:
            messagebox.showwarning("Warning", "No valid emails to check")
            return

        if invalid_emails:
            messagebox.showinfo("Info", f"{len(invalid_emails)} invalid email(s) will be skipped")

        self.results_text.delete(1.0, tk.END)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.results_text.insert(tk.END, f"{'='*60}\n")
        self.results_text.insert(tk.END, f"Email Check Report - {timestamp}\n")
        self.results_text.insert(tk.END, f"{'='*60}\n")
        self.results_text.insert(tk.END, f"Total emails to check: {len(valid_emails)}\n")
        self.results_text.insert(tk.END, f"Invalid emails skipped: {len(invalid_emails)}\n")
        self.results_text.insert(tk.END, "-" * 60 + "\n\n")
        self.root.update()

        self.status_label.config(text=f"Checking {len(valid_emails)} emails...")
        self.progress_var.set(0)

        total = len(valid_emails)
        found_count = 0
        
        for idx, email in enumerate(valid_emails, 1):
            result = check_email(email)
            
            # Count found accounts
            services_found = sum([result['amazon'], result['paypal'], result['apple'], 
                                 result['netflix'], result['spotify']])
            if services_found > 0:
                found_count += 1
            
            self.results_text.insert(tk.END, f"[{idx}/{total}] Email: {result['email']}\n")
            self.results_text.insert(tk.END, f"   Amazon:  {'✓ Yes' if result['amazon'] else '✗ No'}\n")
            self.results_text.insert(tk.END, f"   PayPal:  {'✓ Yes' if result['paypal'] else '✗ No'}\n")
            self.results_text.insert(tk.END, f"   Apple:   {'✓ Yes' if result['apple'] else '✗ No'}\n")
            self.results_text.insert(tk.END, f"   Netflix: {'✓ Yes' if result['netflix'] else '✗ No'}\n")
            self.results_text.insert(tk.END, f"   Spotify: {'✓ Yes' if result['spotify'] else '✗ No'}\n")
            self.results_text.insert(tk.END, "-" * 40 + "\n")
            
            # Update progress
            progress = (idx / total) * 100
            self.progress_var.set(progress)
            self.status_label.config(text=f"Checking: {idx}/{total} ({progress:.1f}%)")
            self.root.update()

        # Update statistics
        self.stats_label.config(text=f"Summary: {found_count}/{total} emails have at least one account")
        self.status_label.config(text="Completed!")
        messagebox.showinfo("Complete", f"Finished checking {total} emails!\nFound accounts in {found_count} emails.")

    def save_results(self):
        results_content = self.results_text.get(1.0, tk.END)
        if not results_content.strip():
            messagebox.showwarning("Warning", "No results to save")
            return
        
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", 
                                                  filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            try:
                with open(file_path, "w", encoding='utf-8') as f:
                    f.write(results_content)
                messagebox.showinfo("Success", f"Results saved to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {e}")

    def clear_results(self):
        self.results_text.delete(1.0, tk.END)
        self.progress_var.set(0)
        self.status_label.config(text="Ready")
        self.stats_label.config(text="")

def main():
    root = tk.Tk()
    app = EmailCheckerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
