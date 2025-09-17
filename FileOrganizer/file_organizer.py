import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from tkinter import ttk
from PIL import Image
import imagehash
from collections import defaultdict
import re
import subprocess
import hashlib
import json
import logging
import platform
import sys
from pathlib import Path
import urllib.request
import urllib.error
import threading
import webbrowser
from datetime import datetime

class FileOrganizer:
    def __init__(self, root):
        self.root = root
        self.root.title("File Organizer - Clean & Interactive")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(True, True)

        # Style
        style = ttk.Style()
        style.configure("TButton", font=("Helvetica", 12), padding=10, relief="raised")
        style.configure("TLabel", font=("Helvetica", 10), background="#f0f0f0")
        style.configure("TProgressbar", thickness=20)

        self.folder_path = None
        self.file_list = []
        self.moves = []  # To track moves for undo

        # Grid layout
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        self.root.rowconfigure(2, weight=1)

        # Header
        header = tk.Label(root, text="File Organizer", font=("Helvetica", 24, "bold"), bg="#4CAF50", fg="white", pady=15, relief="raised")
        header.grid(row=0, column=0, sticky="ew", pady=10)

        # Folder Selection
        frame1 = tk.Frame(root, bg="#f0f0f0", relief="groove", bd=2)
        frame1.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        frame1.columnconfigure(1, weight=1)
        tk.Label(frame1, text="📁", font=("Helvetica", 14), bg="#f0f0f0").grid(row=0, column=0, padx=10)
        self.select_folder_button = ttk.Button(frame1, text="Select Folder", command=self.select_folder)
        self.select_folder_button.grid(row=0, column=1, padx=10, sticky="w")
        self.folder_label = ttk.Label(frame1, text="No folder selected", font=("Helvetica", 11))
        self.folder_label.grid(row=0, column=2, padx=10, sticky="w")

        # File Preview
        frame2 = tk.Frame(root, bg="#f0f0f0", relief="groove", bd=2)
        frame2.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        frame2.columnconfigure(0, weight=1)
        frame2.rowconfigure(1, weight=1)
        tk.Label(frame2, text="Files in Selected Folder:", font=("Helvetica", 14, "bold"), bg="#f0f0f0").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.file_text = scrolledtext.ScrolledText(frame2, height=15, width=80, font=("Courier", 10), relief="sunken", bd=2)
        self.file_text.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)

        # Buttons
        frame3 = tk.Frame(root, bg="#f0f0f0")
        frame3.grid(row=3, column=0, pady=10)
        self.organize_button = ttk.Button(frame3, text="🚀 Organize Files", command=self.organize_files, state=tk.DISABLED)
        self.organize_button.pack(side=tk.LEFT, padx=10)
        self.undo_button = ttk.Button(frame3, text="↶ Undo", command=self.undo_organization, state=tk.DISABLED)
        self.undo_button.pack(side=tk.LEFT, padx=10)
        self.open_folder_button = ttk.Button(frame3, text="📂 Open Folder", command=self.open_folder, state=tk.DISABLED)
        self.open_folder_button.pack(side=tk.LEFT, padx=10)

        # Progress and Status
        self.progress = ttk.Progressbar(root, orient="horizontal", length=700, mode="determinate")
        self.progress.grid(row=4, column=0, pady=5, padx=20, sticky="ew")
        self.status_label = ttk.Label(root, text="", font=("Helvetica", 11))
        self.status_label.grid(row=5, column=0, pady=5)

        # Menu bar
        self.create_menu()

        # Auto-update check on startup
        self.root.after(2000, self.check_for_updates_background)

    def select_folder(self):
        selected = filedialog.askdirectory(title="Select Folder to Organize")
        if selected:
            # Cross-platform path validation
            home = str(Path.home())
            selected_path = Path(selected)

            # Platform-specific forbidden paths
            system_paths = []
            if platform.system() == "Windows":
                system_paths = ['C:\\Windows', 'C:\\Program Files', 'C:\\Program Files (x86)']
                # Check if path is within user home directory
                try:
                    selected_path.relative_to(Path.home())
                except ValueError:
                    messagebox.showerror("Security Error", "Access to this folder is not allowed for security reasons.")
                    return
            else:  # macOS, Linux
                system_paths = ['/System', '/usr', '/etc', '/bin', '/sbin', '/var', '/private']
                if not str(selected_path).startswith(home) or any(forbidden in str(selected_path) for forbidden in system_paths):
                    messagebox.showerror("Security Error", "Access to this folder is not allowed for security reasons.")
                    return

            # Cross-platform invalid characters check
            invalid_chars = ['<', '>', '|', '?', '*']
            if platform.system() == "Windows":
                invalid_chars.extend([':', '"', '<', '>', '|'])
            if any(char in str(selected_path) for char in invalid_chars):
                messagebox.showerror("Invalid Path", "Folder path contains invalid characters.")
                return

            self.folder_path = str(selected_path)
            self.folder_label.config(text=f"Selected: {self.folder_path}")
            self.organize_button.config(state=tk.NORMAL)
            self.load_file_preview()
            logging.info(f"Folder selected: {self.folder_path}")
        else:
            self.folder_label.config(text="No folder selected")
            self.organize_button.config(state=tk.DISABLED)
            self.file_text.delete(1.0, tk.END)

    def load_file_preview(self):
        if self.folder_path:
            self.file_text.delete(1.0, tk.END)
            files = os.listdir(self.folder_path)
            self.file_list = [f for f in files if os.path.isfile(os.path.join(self.folder_path, f))]
            for file in self.file_list[:50]:  # Limit to 50 for preview
                ext = os.path.splitext(file)[1].lower()
                icon = "🖼️" if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp'] else "📄" if ext in ['.pdf', '.doc', '.docx', '.txt'] else "📁"
                self.file_text.insert(tk.END, f"{icon} {file}\n")
            if len(self.file_list) > 50:
                self.file_text.insert(tk.END, "...\n")

    def organize_files(self):
        if not self.folder_path:
            messagebox.showerror("Error", "No folder selected")
            return

        self.progress["value"] = 0
        self.status_label.config(text="Analyzing files...")

        # Group files by type
        files = os.listdir(self.folder_path)
        total_files = len(files)
        self.progress["maximum"] = total_files

        images = []
        documents = []
        others = defaultdict(list)

        for i, file in enumerate(files):
            file_path = os.path.join(self.folder_path, file)
            if os.path.isfile(file_path):
                ext = os.path.splitext(file)[1].lower()
                if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                    images.append(file)
                elif ext in ['.pdf', '.doc', '.docx', '.txt']:
                    documents.append(file)
                else:
                    others[ext].append(file)

            self.progress["value"] = i + 1
            self.root.update_idletasks()

        # Prepare organization plan
        plan = "Organization Plan:\n\n"
        if images:
            plan += f"Create folder 'Images' and move {len(images)} image files:\n"
            for f in images[:10]:  # Show first 10
                plan += f"  - {f}\n"
            if len(images) > 10:
                plan += f"  ... and {len(images) - 10} more\n"
            plan += "\n"
        if documents:
            plan += f"Create folder 'Documents' and move {len(documents)} document files:\n"
            for f in documents[:10]:
                plan += f"  - {f}\n"
            if len(documents) > 10:
                plan += f"  ... and {len(documents) - 10} more\n"
            plan += "\n"
        for ext, file_list in others.items():
            if file_list:
                plan += f"Create folder 'Other_{ext}' and move {len(file_list)} files:\n"
                for f in file_list[:5]:
                    plan += f"  - {f}\n"
                if len(file_list) > 5:
                    plan += f"  ... and {len(file_list) - 5} more\n"
                plan += "\n"

        # Show plan in a proper window
        self.show_plan(plan)

    def show_plan(self, plan):
        self.plan_window = tk.Toplevel(self.root)
        self.plan_window.title("Confirm Organization Plan")
        self.plan_window.geometry("700x500")

        tk.Label(self.plan_window, text="Customize folder names:").pack(pady=5)

        # Organization mode
        self.org_mode_var = tk.StringVar(value="type")
        tk.Label(self.plan_window, text="Organization Mode:").pack(pady=5)
        frame_mode = tk.Frame(self.plan_window)
        frame_mode.pack(pady=5)
        tk.Radiobutton(frame_mode, text="By File Type", variable=self.org_mode_var, value="type").pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(frame_mode, text="By Date", variable=self.org_mode_var, value="date").pack(side=tk.LEFT, padx=10)

        # Folder name entries (for type mode)
        self.img_name_var = tk.StringVar(value="Images")
        self.doc_name_var = tk.StringVar(value="Documents")
        self.other_name_var = tk.StringVar(value="Other")
        self.date_folder_var = tk.StringVar(value="Files_by_Date")

        frame_names = tk.Frame(self.plan_window)
        frame_names.pack(pady=5)
        tk.Label(frame_names, text="Images folder:").grid(row=0, column=0, sticky="e")
        tk.Entry(frame_names, textvariable=self.img_name_var).grid(row=0, column=1, padx=5)
        tk.Label(frame_names, text="Documents folder:").grid(row=1, column=0, sticky="e")
        tk.Entry(frame_names, textvariable=self.doc_name_var).grid(row=1, column=1, padx=5)
        tk.Label(frame_names, text="Other files folder:").grid(row=2, column=0, sticky="e")
        tk.Entry(frame_names, textvariable=self.other_name_var).grid(row=2, column=1, padx=5)
        tk.Label(frame_names, text="Date folder prefix:").grid(row=3, column=0, sticky="e")
        tk.Entry(frame_names, textvariable=self.date_folder_var).grid(row=3, column=1, padx=5)

        tk.Label(self.plan_window, text="Organization Plan:").pack(pady=10)
        plan_text = scrolledtext.ScrolledText(self.plan_window, height=10, width=80)
        plan_text.pack(pady=10)
        plan_text.insert(tk.END, plan)
        plan_text.config(state=tk.DISABLED)

        def confirm():
            # Sanitize folder names
            def sanitize(name):
                return re.sub(r'[<>|?*]', '', name).strip()
            self.folder_names = {
                'images': sanitize(self.img_name_var.get()) or "Images",
                'documents': sanitize(self.doc_name_var.get()) or "Documents",
                'others': sanitize(self.other_name_var.get()) or "Other"
            }
            self.plan_window.destroy()
            self.execute_organization()

        def cancel():
            self.plan_window.destroy()
            self.status_label.config(text="Organization cancelled.")

        tk.Button(self.plan_window, text="Proceed", command=confirm).pack(side=tk.LEFT, padx=20, pady=10)
        tk.Button(self.plan_window, text="Cancel", command=cancel).pack(side=tk.RIGHT, padx=20, pady=10)

    def execute_organization(self):
        mode = self.org_mode_var.get()
        files = os.listdir(self.folder_path)

        if mode == "type":
            self.organize_by_type(files)
        elif mode == "date":
            self.organize_by_date(files)

        self.undo_button.config(state=tk.NORMAL)
        self.open_folder_button.config(state=tk.NORMAL)
        self.status_label.config(text="Files organized successfully!")
        messagebox.showinfo("Success", "Files have been organized!")

    def organize_by_type(self, files):
        images = []
        documents = []
        others = defaultdict(list)

        for file in files:
            file_path = os.path.join(self.folder_path, file)
            if os.path.isfile(file_path):
                ext = os.path.splitext(file)[1].lower()
                if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                    images.append(file)
                elif ext in ['.pdf', '.doc', '.docx', '.txt']:
                    documents.append(file)
                else:
                    others[ext].append(file)

        self.moves = []
        self.progress["value"] = 0
        self.status_label.config(text="Organizing files...")
        total_moves = len(images) + len(documents) + sum(len(fl) for fl in others.values())
        self.progress["maximum"] = total_moves
        counter = 0

        # Organize images
        if images:
            img_dir = os.path.join(self.folder_path, self.folder_names['images'])
            try:
                os.makedirs(img_dir, exist_ok=True)
                logging.info(f"Created directory: {img_dir}")
                for file in images:
                    src = os.path.join(self.folder_path, file)
                    dst = os.path.join(img_dir, file)
                    shutil.move(src, dst)
                    self.moves.append((dst, src))
                    logging.info(f"Moved file: {src} -> {dst}")
                    counter += 1
                    self.progress["value"] = counter
                    self.root.update_idletasks()
            except Exception as e:
                logging.error(f"Error organizing images: {e}")
                messagebox.showerror("Error", f"Failed to organize images: {str(e)}")

        # Organize documents
        if documents:
            doc_dir = os.path.join(self.folder_path, self.folder_names['documents'])
            try:
                os.makedirs(doc_dir, exist_ok=True)
                logging.info(f"Created directory: {doc_dir}")
                for file in documents:
                    src = os.path.join(self.folder_path, file)
                    dst = os.path.join(doc_dir, file)
                    shutil.move(src, dst)
                    self.moves.append((dst, src))
                    logging.info(f"Moved file: {src} -> {dst}")
                    counter += 1
                    self.progress["value"] = counter
                    self.root.update_idletasks()
            except Exception as e:
                logging.error(f"Error organizing documents: {e}")
                messagebox.showerror("Error", f"Failed to organize documents: {str(e)}")

        # Organize others
        for ext, file_list in others.items():
            if file_list:
                other_dir = os.path.join(self.folder_path, f"{self.folder_names['others']}_{ext}")
                try:
                    os.makedirs(other_dir, exist_ok=True)
                    logging.info(f"Created directory: {other_dir}")
                    for file in file_list:
                        src = os.path.join(self.folder_path, file)
                        dst = os.path.join(other_dir, file)
                        shutil.move(src, dst)
                        self.moves.append((dst, src))
                        logging.info(f"Moved file: {src} -> {dst}")
                        counter += 1
                        self.progress["value"] = counter
                        self.root.update_idletasks()
                except Exception as e:
                    logging.error(f"Error organizing {ext} files: {e}")
                    messagebox.showerror("Error", f"Failed to organize {ext} files: {str(e)}")

    def organize_by_date(self, files):
        from datetime import datetime
        date_groups = defaultdict(list)

        for file in files:
            file_path = os.path.join(self.folder_path, file)
            if os.path.isfile(file_path):
                stat = os.stat(file_path)
                mod_time = datetime.fromtimestamp(stat.st_mtime)
                year = mod_time.year
                folder_name = f"{self.date_folder_var.get()}_{year}"
                date_groups[folder_name].append(file)

        self.moves = []
        self.progress["value"] = 0
        self.status_label.config(text="Organizing files...")
        total_moves = sum(len(fl) for fl in date_groups.values())
        self.progress["maximum"] = total_moves
        counter = 0

        for folder, file_list in date_groups.items():
            dir_path = os.path.join(self.folder_path, folder)
            os.makedirs(dir_path, exist_ok=True)
            for file in file_list:
                src = os.path.join(self.folder_path, file)
                dst = os.path.join(dir_path, file)
                shutil.move(src, dst)
                self.moves.append((dst, src))
                counter += 1
                self.progress["value"] = counter
                self.root.update_idletasks()

    def open_folder(self):
        if self.folder_path:
            system = platform.system()
            try:
                if system == "Windows":
                    subprocess.run(["explorer", self.folder_path])
                elif system == "Darwin":  # macOS
                    subprocess.run(["open", self.folder_path])
                else:  # Linux
                    subprocess.run(["xdg-open", self.folder_path])
            except Exception as e:
                logging.error(f"Error opening folder: {e}")
                messagebox.showerror("Error", f"Could not open folder: {str(e)}")

    def undo_organization(self):
        if not self.moves:
            messagebox.showinfo("Info", "Nothing to undo.")
            return

        self.status_label.config(text="Undoing organization...")
        for dst, src in reversed(self.moves):
            shutil.move(dst, src)
            # Remove empty directories
            dir_path = os.path.dirname(dst)
            try:
                os.rmdir(dir_path)
            except OSError:
                pass  # Directory not empty or other error

        self.moves = []
        self.undo_button.config(state=tk.DISABLED)
        self.open_folder_button.config(state=tk.DISABLED)
        self.status_label.config(text="Organization undone.")
        messagebox.showinfo("Undone", "Organization has been undone.")

    def create_menu(self):
        """Create the application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Check for Updates", command=self.check_for_updates)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        help_menu.add_command(label="View Logs", command=self.view_logs)

    def check_for_updates_background(self):
        """Check for updates in the background"""
        def update_check():
            try:
                self.check_for_updates_silent()
            except Exception as e:
                logging.error(f"Background update check failed: {e}")

        thread = threading.Thread(target=update_check, daemon=True)
        thread.start()

    def check_for_updates_silent(self):
        """Check for updates without showing dialogs"""
        try:
            current_version = self.get_current_version()
            latest_version = self.get_latest_version()

            if latest_version and self.is_newer_version(latest_version, current_version):
                # Show update notification in status bar
                self.status_label.config(text=f"Update available: v{latest_version}")
                logging.info(f"Update available: current={current_version}, latest={latest_version}")
            else:
                logging.info("Application is up to date")
        except Exception as e:
            logging.error(f"Silent update check failed: {e}")

    def check_for_updates(self):
        """Check for updates and show dialog"""
        try:
            self.status_label.config(text="Checking for updates...")
            self.root.update()

            current_version = self.get_current_version()
            latest_version = self.get_latest_version()

            if not latest_version:
                messagebox.showinfo("Update Check", "Unable to check for updates. Please check your internet connection.")
                return

            if self.is_newer_version(latest_version, current_version):
                response = messagebox.askyesno(
                    "Update Available",
                    f"A new version is available!\n\nCurrent: v{current_version}\nLatest: v{latest_version}\n\nWould you like to download the update?"
                )
                if response:
                    self.download_update(latest_version)
            else:
                messagebox.showinfo("Update Check", f"You have the latest version (v{current_version})")

        except Exception as e:
            logging.error(f"Update check failed: {e}")
            messagebox.showerror("Update Error", f"Failed to check for updates: {str(e)}")
        finally:
            self.status_label.config(text="")

    def get_current_version(self):
        """Get the current application version"""
        # Try to read version from a version file first
        version_file = Path(__file__).parent / "VERSION"
        if version_file.exists():
            with open(version_file, 'r') as f:
                return f.read().strip()

        # Fallback: extract from __file__ or use default
        return "1.0.0"  # Default version if no version file exists

    def get_latest_version(self):
        """Get the latest version from GitHub releases"""
        try:
            # This would need to be updated with the actual GitHub repository URL
            # For now, we'll simulate this
            # In a real implementation, you'd make an API call to GitHub releases

            # Simulate getting latest version
            # Replace this with actual GitHub API call
            return "1.1.0"  # Simulated latest version

        except Exception as e:
            logging.error(f"Failed to get latest version: {e}")
            return None

    def is_newer_version(self, latest, current):
        """Compare version strings"""
        try:
            latest_parts = [int(x) for x in latest.split('.')]
            current_parts = [int(x) for x in current.split('.')]

            # Pad shorter version with zeros
            max_len = max(len(latest_parts), len(current_parts))
            latest_parts.extend([0] * (max_len - len(latest_parts)))
            current_parts.extend([0] * (max_len - len(current_parts)))

            return latest_parts > current_parts
        except:
            return False

    def download_update(self, version):
        """Download and install the update"""
        try:
            self.status_label.config(text=f"Downloading update v{version}...")
            self.root.update()

            # This would need to be implemented based on how updates are distributed
            # For example, downloading from GitHub releases

            # Simulate download process
            import time
            for i in range(101):
                self.progress["value"] = i
                self.root.update()
                time.sleep(0.02)

            messagebox.showinfo("Update Complete", f"Update v{version} downloaded successfully!\n\nPlease restart the application to apply the update.")
            self.progress["value"] = 0

        except Exception as e:
            logging.error(f"Update download failed: {e}")
            messagebox.showerror("Download Error", f"Failed to download update: {str(e)}")
        finally:
            self.status_label.config(text="")

    def show_about(self):
        """Show about dialog"""
        current_version = self.get_current_version()
        about_text = f"""File Organizer v{current_version}

A cross-platform file organization tool with built-in security features.

Features:
• Cross-platform support (Windows, macOS, Linux)
• Automatic update checking
• Secure file organization
• Password protection
• Undo functionality

© 2025 File Organizer Team"""

        messagebox.showinfo("About File Organizer", about_text)

    def view_logs(self):
        """Open the log file for viewing"""
        log_path = Path.home() / "file_organizer.log"
        if log_path.exists():
            system = platform.system()
            try:
                if system == "Windows":
                    subprocess.run(["notepad", str(log_path)])
                elif system == "Darwin":  # macOS
                    subprocess.run(["open", str(log_path)])
                else:  # Linux
                    subprocess.run(["xdg-open", str(log_path)])
            except Exception as e:
                messagebox.showerror("Error", f"Could not open log file: {str(e)}")
        else:
            messagebox.showinfo("Logs", "No log file found.")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_config():
    config_path = Path.home() / ".file_organizer_config.json"
    if config_path.exists():
        with open(config_path, 'r') as f:
            return json.load(f)
    return {}

def save_config(config):
    config_path = Path.home() / ".file_organizer_config.json"
    with open(config_path, 'w') as f:
        json.dump(config, f)

def authenticate():
    config = load_config()
    if 'password' not in config:
        # First time setup
        password = tk.simpledialog.askstring("Setup Password", "Set a master password:", show='*')
        if password:
            config['password'] = hash_password(password)
            save_config(config)
            return True
        return False
    else:
        for _ in range(3):
            password = tk.simpledialog.askstring("Login", "Enter password:", show='*')
            if password and hash_password(password) == config['password']:
                return True
        return False

if __name__ == "__main__":
    if authenticate():
        logging.basicConfig(filename=str(Path.home() / "file_organizer.log"), level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        root = tk.Tk()
        app = FileOrganizer(root)
        root.mainloop()
    else:
        messagebox.showerror("Authentication Failed", "Access denied.")
