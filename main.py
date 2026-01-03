import customtkinter as ctk
import psutil
import os
from tkinter import filedialog, messagebox
import threading
import json

class UnHangerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("UnHanger - App Hang Analyzer")
        self.geometry("800x600")

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar for process list
        self.sidebar = ctk.CTkFrame(self, width=300, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(1, weight=1)

        self.label_processes = ctk.CTkLabel(self.sidebar, text="Running Processes", font=ctk.CTkFont(size=16, weight="bold"))
        self.label_processes.grid(row=0, column=0, padx=20, pady=10)

        self.search_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Search processes...")
        self.search_entry.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_processes())

        self.process_listbox = ctk.CTkScrollableFrame(self.sidebar, width=280)
        self.process_listbox.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")

        self.refresh_button = ctk.CTkButton(self.sidebar, text="Refresh Processes", command=self.refresh_processes)
        self.refresh_button.grid(row=3, column=0, padx=20, pady=10)

        self.select_file_button = ctk.CTkButton(self.sidebar, text="Select Executable", command=self.select_executable)
        self.select_file_button.grid(row=4, column=0, padx=20, pady=10)

        # Main area with Tabs
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.tabview.add("Analysis")
        self.tabview.add("Settings")

        # Analysis Tab
        self.tabview.tab("Analysis").grid_columnconfigure(0, weight=1)
        self.tabview.tab("Analysis").grid_rowconfigure(1, weight=1)

        self.label_status = ctk.CTkLabel(self.tabview.tab("Analysis"), text="Selected: None", font=ctk.CTkFont(size=14))
        self.label_status.grid(row=0, column=0, padx=20, pady=10, sticky="w")

        self.log_area = ctk.CTkTextbox(self.tabview.tab("Analysis"), width=500)
        self.log_area.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.analyze_button = ctk.CTkButton(self.tabview.tab("Analysis"), text="Capture & Analyze", command=self.start_analysis, state="disabled")
        self.analyze_button.grid(row=2, column=0, padx=20, pady=10)

        self.fix_button = ctk.CTkButton(self.tabview.tab("Analysis"), text="Review & Apply Fix", command=self.review_fix, state="disabled", fg_color="green", hover_color="darkgreen")
        self.fix_button.grid(row=3, column=0, padx=20, pady=10)

        # Settings Tab
        self.tabview.tab("Settings").grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(self.tabview.tab("Settings"), text="Custom API Key:").grid(row=0, column=0, padx=20, pady=10, sticky="w")
        self.entry_api_key = ctk.CTkEntry(self.tabview.tab("Settings"), show="*", width=300)
        self.entry_api_key.grid(row=0, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(self.tabview.tab("Settings"), text="Base URL:").grid(row=1, column=0, padx=20, pady=10, sticky="w")
        self.entry_base_url = ctk.CTkEntry(self.tabview.tab("Settings"), width=300)
        self.entry_base_url.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(self.tabview.tab("Settings"), text="Model:").grid(row=2, column=0, padx=20, pady=10, sticky="w")
        self.entry_model = ctk.CTkEntry(self.tabview.tab("Settings"), width=300)
        self.entry_model.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

        self.save_settings_button = ctk.CTkButton(self.tabview.tab("Settings"), text="Save Settings", command=self.save_settings)
        self.save_settings_button.grid(row=3, column=0, columnspan=2, padx=20, pady=20)

        self.load_settings()

        self.selected_pid = None
        self.selected_path = None
        self.all_processes = []
        self.pending_fix = None

        self.refresh_processes()

    def refresh_processes(self):
        self.all_processes = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                self.all_processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # Sort by name
        self.all_processes.sort(key=lambda x: x['name'].lower())
        self.filter_processes()

    def filter_processes(self):
        for widget in self.process_listbox.winfo_children():
            widget.destroy()

        search_term = self.search_entry.get().lower()

        for proc in self.all_processes:
            if search_term in proc['name'].lower() or search_term in str(proc['pid']):
                btn = ctk.CTkButton(self.process_listbox, text=f"{proc['name']} ({proc['pid']})", 
                                    fg_color="transparent", text_color=("gray10", "gray90"),
                                    anchor="w", command=lambda p=proc: self.select_process(p))
                btn.pack(fill="x", padx=5, pady=2)

    def select_process(self, proc):
        self.selected_pid = proc['pid']
        self.selected_path = None
        self.label_status.configure(text=f"Selected Process: {proc['name']} (PID: {proc['pid']})")
        self.analyze_button.configure(state="normal")

    def select_executable(self):
        file_path = filedialog.askopenfilename(filetypes=[("Executable", "*.exe")])
        if file_path:
            self.selected_path = file_path
            self.selected_pid = None
            self.label_status.configure(text=f"Selected File: {os.path.basename(file_path)}")
            self.analyze_button.configure(state="normal")

    def load_settings(self):
        from dotenv import load_dotenv
        load_dotenv()
        self.entry_api_key.insert(0, os.getenv("OPENAI_API_KEY", ""))
        self.entry_base_url.insert(0, os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"))
        self.entry_model.insert(0, os.getenv("OPENAI_MODEL", "gpt-4-turbo"))

    def save_settings(self):
        api_key = self.entry_api_key.get()
        base_url = self.entry_base_url.get()
        model = self.entry_model.get()
        
        with open(".env", "w") as f:
            f.write(f"OPENAI_API_KEY={api_key}\n")
            f.write(f"OPENAI_BASE_URL={base_url}\n")
            f.write(f"OPENAI_MODEL={model}\n")
        self.log("Settings saved to .env")

    def log(self, message):
        self.log_area.insert("end", message + "\n")
        self.log_area.see("end")

    def start_analysis(self):
        self.analyze_button.configure(state="disabled")
        self.log("Starting analysis...")
        # This will be implemented in Task 4 & 5
        threading.Thread(target=self.run_analysis_thread, daemon=True).start()

    def run_analysis_thread(self):
        try:
            from debugger import Debugger
            from llm_client import LLMClient
            
            dbg = Debugger()
            self.log(f"Using CDB at: {dbg.cdb_path}")
            
            target = self.selected_pid if self.selected_pid else self.selected_path
            if not target:
                self.log("No target selected.")
                return

            wait_mode = True if self.selected_path else False
            if wait_mode:
                self.log(f"Monitoring for {os.path.basename(target)} to start and hang...")
            else:
                self.log(f"Attaching to PID {target} and waiting for hang (or manual trigger)...")

            proc_handle, dump_file = dbg.capture_dump(target, wait=wait_mode)
            
            # Wait for procdump to finish (it finishes when it captures a dump or is killed)
            stdout, stderr = proc_handle.communicate()
            
            if not os.path.exists(dump_file):
                self.log("Procdump exited without creating a dump.")
                if stderr: self.log(f"Error: {stderr}")
                return

            self.log(f"Dump captured: {dump_file}")
            self.log("Analyzing dump with CDB...")
            cdb_output = dbg.analyze_dump(dump_file)
            self.log("CDB analysis complete.")

            self.log("Sending analysis to LLM...")
            llm = LLMClient(
                api_key=self.entry_api_key.get(),
                base_url=self.entry_base_url.get(),
                model=self.entry_model.get()
            )
            tools = llm.get_tools()
            message = llm.analyze_hang(cdb_output, tools=tools)
            
            self.log("\n=== LLM ANALYSIS REPORT ===\n")
            if message.content:
                self.log(message.content)
            
            if message.tool_calls:
                for tool_call in message.tool_calls:
                    if tool_call.function.name == "apply_fix":
                        self.pending_fix = json.loads(tool_call.function.arguments)
                        self.log(f"\n[LLM Suggestion] Proposed fix for: {self.pending_fix.get('path')}")
                        self.fix_button.configure(state="normal")
                    else:
                        self.log(f"\n[Tool Call] {tool_call.function.name}: {tool_call.function.arguments}")
            
            self.log("\n===========================\n")

        except Exception as e:
            self.log(f"Error: {str(e)}")
        finally:
            self.analyze_button.configure(state="normal")

    def review_fix(self):
        if not self.pending_fix:
            return

        file_path = self.pending_fix.get("path")
        new_content = self.pending_fix.get("content")

        # Create a simple review window
        review_win = ctk.CTkToplevel(self)
        review_win.title("Review Proposed Fix")
        review_win.geometry("600x500")
        review_win.attributes("-topmost", True)

        label = ctk.CTkLabel(review_win, text=f"Proposed changes for: {file_path}", font=ctk.CTkFont(weight="bold"))
        label.pack(pady=10)

        text_area = ctk.CTkTextbox(review_win, width=550, height=350)
        text_area.pack(padx=20, pady=10)
        text_area.insert("1.0", new_content)

        def confirm():
            try:
                from repair_manager import RepairManager
                rm = RepairManager()
                backup_path = rm.apply_fix(file_path, new_content)
                messagebox.showinfo("Success", f"Fix applied!\nBackup created at: {backup_path}")
                self.log(f"Fix applied to {file_path}. Backup: {backup_path}")
                self.fix_button.configure(state="disabled")
                self.pending_fix = None
                review_win.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        btn_frame = ctk.CTkFrame(review_win, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Apply Fix (Backup First)", command=confirm, fg_color="green").pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Cancel", command=review_win.destroy, fg_color="red").pack(side="left", padx=10)

if __name__ == "__main__":
    app = UnHangerApp()
    app.mainloop()
