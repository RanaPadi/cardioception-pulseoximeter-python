# Cardioception Using Pulse Oximeter and Python

## Hardware Requirements

Any Nonin Pulse Oximeter with USB-A cable.

## System Prerequisites

Before setting up the project, ensure your operating system has the necessary base requirements installed:

* **Windows**: Install Python 3.9 and MS Visual Studio C++ 14.
* **Linux**: Install Python 3.9 and standard build tools (e.g., via `sudo apt install python3.9 python3.9-venv python3.9-dev build-essential`).
* **macOS**: Install Python 3.9 and the Xcode Command Line Tools (by running `xcode-select --install` in your terminal).

## Environment Setup

Open your Command Prompt (Windows) or Terminal (macOS/Linux) and navigate to the root folder where the project files are located.

**For Windows:**

```cmd
python -m venv .\cardioception_venv
.\cardioception_venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r .\requirements.txt

```

**For macOS and Linux:**

```bash
python3.9 -m venv cardioception_venv
source cardioception_venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

```

## Configuring Serial Ports (Python Files)

Before running the experiment, you must update the OS-specific serial port in **both** `correct_feedback.py` and `false_feedback.py`. Open these files in a text editor, locate the `serialPort` argument within the `getParameters` function, and change it according to your OS:

* **Windows**: Set `serialPort="COM3"` (or the specific COM port your device is connected to).
* **Linux**: Set `serialPort="/dev/ttyUSB0"` (or the specific tty/USB port assigned to your device).
* **macOS**: Set `serialPort="/dev/cu.usbserial-110"` (You must find your exact port by running `ls /dev/cu.*` in your terminal and finding the one with `usbserial` or `usbmodem`).

## Executing the Tasks

Once your environment is set up and the Python files are configured for your OS, you can run the application.

* **Windows**: You do not need the command prompt. Simply double-click `correct_feedback.bat` or `false_feedback.bat` directly from the folder in Windows Explorer.
* **macOS and Linux**: The `.bat` files will not work natively. Open your terminal in the root directory, ensure your virtual environment is activated, and execute the Python files directly:

```bash
python correct_feedback.py
# OR
python false_feedback.py

```

---
