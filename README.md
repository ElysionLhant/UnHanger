# UnHanger

UnHanger is a lightweight "glue" tool designed to capture and analyze Windows application hangs. It integrates `procdump`, `cdb` (Windows Debugger), and LLM (Large Language Models) to automate the debugging workflow.

> **Disclaimer**: This is a personal project developed for experimental purposes. It is a simple debugging tool and has **NOT been extensively tested**. Use it at your own risk. Always ensure you have backups of your important files before allowing the tool to apply any fixes.

## Features

- **GUI Process Selection**: List running processes with a real-time search filter or manually select an executable.
- **Automatic Dump Capture**: Uses `procdump` to monitor and capture memory dumps specifically when an application hangs.
- **LLM-Powered Analysis**: Sends `cdb` verbose analysis (`!analyze -v`) to an LLM to identify root causes like deadlocks or resource contention.
- **Interactive Repair**: Supports MCP-like local file repair. LLM-suggested fixes are presented for user review and require explicit approval before being applied.
- **Automatic Backups**: Every file modification is preceded by an automatic backup in the `backups/` directory.

## Prerequisites

1. **Python 3.10+**
2. **Procdump**: Download from [Sysinternals](https://learn.microsoft.com/en-us/sysinternals/downloads/procdump) and place it in your PATH or the project root.
3. **CDB (Windows Debugging Tools)**: Usually included with the Windows SDK. Ensure `cdb.exe` is accessible.
4. **API Key**: A valid API key for an OpenAI-compatible service.

## Usage

1. **Quick Start**: Double-click `run.bat` (Windows) or execute `./run.ps1` in PowerShell. This will automatically set up the virtual environment and install dependencies.
2. **Configuration**: Go to the **Settings** tab in the GUI to enter your API Key, Base URL, and Model name.
3. **Analyze**:
   - Select a running process or an executable to monitor.
   - Click **Capture & Analyze**.
   - If a hang is detected, the tool will generate a report.
4. **Repair**: If the LLM suggests a fix, click **Review & Apply Fix** to inspect the code changes before committing them.

## License

This project is provided "as-is" under the MIT License.
