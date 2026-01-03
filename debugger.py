import subprocess
import os
import shutil
import datetime

class Debugger:
    def __init__(self, procdump_path="procdump.exe", cdb_path=None):
        self.procdump_path = procdump_path
        self.cdb_path = cdb_path or self._find_cdb()

    def _find_cdb(self):
        # Common locations for CDB
        paths = [
            r"C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe",
            r"C:\Program Files (x86)\Windows Kits\10\Debuggers\x86\cdb.exe",
            r"C:\Program Files\Windows Kits\10\Debuggers\x64\cdb.exe",
        ]
        for p in paths:
            if os.path.exists(p):
                return p
        # Check PATH
        return shutil.which("cdb.exe")

    def capture_dump(self, target, output_dir="dumps", wait=False):
        """
        target: can be a PID (int) or a process name/path (str)
        wait: if True, wait for the process to start (uses -w)
        """
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        target_str = str(target)
        # If target is a path, use the filename for the dump name
        name_part = os.path.basename(target_str).replace(".exe", "")
        dump_file = os.path.join(output_dir, f"hang_{name_part}_{datetime.datetime.now().strftime('%H%M%S')}.dmp")
        
        # -ma: Full dump
        # -h: Write dump if the window is unresponsive (hang)
        # -w: Wait for the process to start if it's not running
        cmd = [self.procdump_path, "-ma", "-h"]
        if wait:
            cmd.append("-w")
        
        cmd.extend([target_str, dump_file])
        
        try:
            # We use Popen because procdump -h -w might wait indefinitely
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            return process, dump_file
        except FileNotFoundError:
            raise Exception("procdump.exe not found. Please ensure it is in PATH or bin/ folder.")

    def analyze_dump(self, dump_file):
        if not self.cdb_path:
            raise Exception("cdb.exe not found. Please install Windows Debugging Tools.")

        # !analyze -v: Display verbose information about the current exception or bug check.
        # q: Quit
        commands = "!analyze -v; q"
        cmd = [self.cdb_path, "-z", dump_file, "-c", commands]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return result.stdout
        except subprocess.CalledProcessError as e:
            # CDB often returns non-zero even on success if there are minor issues
            return e.stdout if e.stdout else str(e)

if __name__ == "__main__":
    # Quick test
    dbg = Debugger()
    print(f"CDB Path: {dbg.cdb_path}")
