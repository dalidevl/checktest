import requests
import concurrent.futures
from urllib.parse import urlparse
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox

def check_email_amazon(email):
    url = "https://www.amazon.com/ap/signin"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    data = {
        "email": email,
        "password": "randompassword123!",
        "rememberMe": "true"
    }
    try:
        response = requests.post(url, headers=headers, data=data, timeout=10, allow_redirects=False)
        if response.status_code == 302 and "ap/signin" not in response.headers.get("Location", ""):
            return True
    except:
        pass
    return False

def check_email_paypal(email):
    url = "https://www.paypal.com/signin"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    data = {
        "login_email": email,
        "login_password": "randompassword123!",
        "submit": "Log In"
    }
    try:
        response = requests.post(url, headers=headers, data=data, timeout=10, allow_redirects=False)
        if response.status_code == 302 and "webapps/hermes" in response.headers.get("Location", ""):
            return True
    except:
        pass
    return False

def check_email_apple(email):
    url = "https://id.apple.com/account/validate"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Content-Type": "application/json"
    }
    data = {
        "appleId": email,
        "password": "randompassword123!"
    }
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        if response.status_code == 200 and "isValid" in response.text and "true" in response.text:
            return True
    except:
        pass
    return False

def check_email(email):
    results = {
        "email": email,
        "amazon": False,
        "paypal": False,
        "apple": False
    }

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        future_amazon = executor.submit(check_email_amazon, email)
        future_paypal = executor.submit(check_email_paypal, email)
        future_apple = executor.submit(check_email_apple, email)

        results["amazon"] = future_amazon.result()
        results["paypal"] = future_paypal.result()
        results["apple"] = future_apple.result()

    return results

class EmailCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Email Checker")
        self.root.geometry("800x600")

        self.create_widgets()

    def create_widgets(self):
        # Frame for email input
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=10, fill=tk.X, padx=10)

        tk.Label(input_frame, text="Enter Emails (one per line):").pack(anchor=tk.W)

        self.email_text = scrolledtext.ScrolledText(input_frame, height=10, width=80)
        self.email_text.pack(fill=tk.BOTH, expand=True)

        # Frame for buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=5)

        tk.Button(button_frame, text="Load from File", command=self.load_from_file).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Check Emails", command=self.check_emails).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Clear Results", command=self.clear_results).pack(side=tk.LEFT, padx=5)

        # Frame for results
        results_frame = tk.Frame(self.root)
        results_frame.pack(pady=10, fill=tk.BOTH, expand=True, padx=10)

        tk.Label(results_frame, text="Results:").pack(anchor=tk.W)

        self.results_text = scrolledtext.ScrolledText(results_frame, height=20, width=80)
        self.results_text.pack(fill=tk.BOTH, expand=True)

    def load_from_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            try:
                with open(file_path, "r") as f:
                    emails = f.read()
                    self.email_text.delete(1.0, tk.END)
                    self.email_text.insert(tk.END, emails)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {e}")

    def check_emails(self):
        emails = self.email_text.get(1.0, tk.END).strip().split('
')
        emails = [email.strip() for email in emails if email.strip()]

        if not emails:
            messagebox.showwarning("Warning", "No emails to check")
            return

        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, f"Checking {len(emails)} emails...
")
        self.results_text.insert(tk.END, "-" * 50 + "
")
        self.root.update()

        for email in emails:
            result = check_email(email)
            self.results_text.insert(tk.END, f"Email: {result['email']}
")
            self.results_text.insert(tk.END, f"Amazon: {'Yes' if result['amazon'] else 'No'}
")
            self.results_text.insert(tk.END, f"PayPal: {'Yes' if result['paypal'] else 'No'}
")
            self.results_text.insert(tk.END, f"Apple: {'Yes' if result['apple'] else 'No'}
")
            self.results_text.insert(tk.END, "-" * 30 + "
")
            self.root.update()

    def clear_results(self):
        self.results_text.delete(1.0, tk.END)

def main():
    root = tk.Tk()
    app = EmailCheckerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()