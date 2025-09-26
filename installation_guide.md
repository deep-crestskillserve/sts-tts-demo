# Installation & Setup Guide

## Prerequisites

Before setting up the demo, ensure you have the following installed on your system:

### Required Software
- **Python 3.8 or higher** - [Download Python](https://www.python.org/downloads/)
- **Microsoft Visual C++ Build Tools** - Required for Japanese TTS package compilation
- **FFmpeg** - Required for audio processing
- **Ollama** - Required for running Gemma 3 1B model locally
- **IDE/Code Editor (Optional but Recommended)** - For viewing and modifying code

---

## Windows Installation

### Step 1: Install Prerequisites

#### 1.1 Install Microsoft Visual C++ Build Tools
This is **required** for the Japanese TTS functionality (misaki[ja] package).

**Option A: Visual Studio Installer (Recommended)**
1. Download [Visual Studio Installer](https://visualstudio.microsoft.com/downloads/)
2. Install **Visual Studio Community** (free)
3. During installation, select:
   - ✅ **Desktop development with C++** workload
   - ✅ **MSVC v143 - VS 2022 C++ x64/x86 build tools**
   - ✅ **Windows 10/11 SDK**

**Option B: Build Tools Only**
1. Download [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
2. Run the installer and select:
   - ✅ **C++ build tools**
   - ✅ **Windows 10/11 SDK**

#### 1.2 Install FFmpeg
**Option A: Using Package Manager (Recommended)**
1. Install [Chocolatey](https://chocolatey.org/install) if not already installed
2. Open **Command Prompt as Administrator**
3. Run: `choco install ffmpeg`

**Option B: Manual Installation**
1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to your system PATH:
   - Press `Win + R`, type `sysdm.cpl`, press Enter
   - Click **Environment Variables**
   - Under **System Variables**, find and select **Path**, click **Edit**
   - Click **New** and add: `C:\ffmpeg\bin`
   - Click **OK** to save

#### 1.3 Install Ollama
1. Visit [ollama.com](https://ollama.com/download) and download the Windows installer
2. Run the installer and follow the installation prompts
3. **Important:** Ensure "Add to PATH" option is selected during installation

#### 1.4 Install IDE/Code Editor (Optional but Recommended)
Choose one of the following popular options:

**Visual Studio Code (Recommended)**
1. Download from [code.visualstudio.com](https://code.visualstudio.com/)
2. Install with default settings
3. Recommended extensions: Python, Jupyter

**PyCharm Community Edition**
1. Download from [jetbrains.com/pycharm](https://www.jetbrains.com/pycharm/download/)
2. Choose Community Edition (free)

**Other Options:**
- **Sublime Text** - Lightweight and fast
- **Atom** - GitHub's text editor
- **Notepad++** - Simple Windows editor

#### 1.5 Verify Prerequisites
Open **Command Prompt** and run:
```cmd
python --version
ffmpeg -version
ollama --version
```
All commands should return version information without errors.

### Step 2: Setup Demo Environment

#### 2.1 Extract Demo Files
1. Extract the provided ZIP file to your desired location (e.g., `C:\offline-demo\`)
2. Open **Command Prompt** and navigate to the extracted folder:
```cmd
cd C:\offline-demo
```

#### 2.2 Create Virtual Environment
```cmd
python -m venv .venv
```

#### 2.3 Activate Virtual Environment
```cmd
.venv\Scripts\activate
```
You should see `(.venv)` prefix in your command prompt.

#### 2.4 Install Dependencies
```cmd
pip install -r requirements.txt
```

**Note:** This step may take several minutes as it downloads and compiles various packages, especially the Japanese TTS components.

#### 2.5 Download Gemma 3 1B Model
Start Ollama service and download the required model:
```cmd
# Start Ollama service (run in background)
ollama serve

# In a new Command Prompt window, download Gemma 3 1B
ollama pull gemma3:1b
```

**Model Download Details:**
- **Size:** ~1GB download
- **Time:** 5-15 minutes depending on internet speed
- **Storage:** Ensure you have at least 2GB free space
- **Note:** This is a one-time download; the model will be cached locally

### Step 3: Verify Ollama Setup

Before running the demo, verify that Ollama and the Gemma model are working:

#### 3.1 Test Ollama Installation
```cmd
# Windows
ollama list

# Should show gemma3:1b in the list of installed models
```

```bash
# Linux
ollama list

# Should show gemma3:1b in the list of installed models
```

#### 3.2 Test Gemma 3 1B Model
```cmd
# Windows
ollama run gemma3:1b "Hello, how are you?"

# Should return a response from the model
```

```bash
# Linux
ollama run gemma3:1b "Hello, how are you?"

# Should return a response from the model
```

**Note:** If the model responds successfully, your Ollama setup is ready for the demo.

### Step 4: Run Demo

#### 4.1 Run STS (Speech-to-Speech) Demo
```cmd
python sts.py
```

#### 4.2 Run TTS (Text-to-Speech) Demo
```cmd
python tts.py
```

### Step 5: Deactivate Environment (When Done)
```cmd
deactivate
```

---

## Linux Installation

### Step 1: Install Prerequisites

#### 1.1 Update Package Manager
**Ubuntu/Debian:**
```bash
sudo apt update && sudo apt upgrade -y
```

**CentOS/RHEL/Fedora:**
```bash
sudo yum update -y  # or sudo dnf update -y for newer versions
```

#### 1.2 Install Build Tools
**Ubuntu/Debian:**
```bash
sudo apt install -y build-essential python3-dev python3-venv python3-pip
sudo apt install -y gcc g++ make cmake
```

**CentOS/RHEL/Fedora:**
```bash
sudo yum groupinstall -y "Development Tools"
sudo yum install -y python3-devel python3-venv python3-pip
# or for newer versions: sudo dnf groupinstall -y "Development Tools"
```

#### 1.3 Install FFmpeg
**Ubuntu/Debian:**
```bash
sudo apt install -y ffmpeg
```

**CentOS/RHEL:**
```bash
# Enable EPEL repository first
sudo yum install -y epel-release
sudo yum install -y ffmpeg
```

**Fedora:**
```bash
sudo dnf install -y ffmpeg
```

#### 1.4 Install eSpeak-NG (Required for Korean/Japanese TTS)
**Ubuntu/Debian:**
```bash
sudo apt install -y espeak-ng espeak-ng-data
```

**CentOS/RHEL/Fedora:**
```bash
sudo yum install -y espeak-ng
# or: sudo dnf install -y espeak-ng
```

#### 1.4 Install Ollama
**Method 1: Using curl (Recommended)**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Method 2: Manual Download**
1. Visit [ollama.com/download](https://ollama.com/download)
2. Download the appropriate package for your Linux distribution
3. Install using your package manager

**Ubuntu/Debian:**
```bash
# If downloaded .deb package
sudo dpkg -i ollama-*.deb
sudo apt install -f  # Fix any dependency issues
```

**CentOS/RHEL/Fedora:**
```bash
# If downloaded .rpm package
sudo rpm -i ollama-*.rpm
# or for newer versions: sudo dnf install ollama-*.rpm
```

#### 1.5 Install IDE/Code Editor (Optional but Recommended)
Choose one of the following popular options:

**Visual Studio Code (Recommended)**
```bash
# Ubuntu/Debian
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > packages.microsoft.gpg
sudo install -o root -g root -m 644 packages.microsoft.gpg /etc/apt/trusted.gpg.d/
sudo sh -c 'echo "deb [arch=amd64,arm64,armhf signed-by=/etc/apt/trusted.gpg.d/packages.microsoft.gpg] https://packages.microsoft.com/repos/code stable main" > /etc/apt/sources.list.d/vscode.list'
sudo apt update
sudo apt install code

# CentOS/RHEL/Fedora
sudo rpm --import https://packages.microsoft.com/keys/microsoft.asc
sudo sh -c 'echo -e "[code]\nname=Visual Studio Code\nbaseurl=https://packages.microsoft.com/yumrepos/vscode\nenabled=1\ngpgcheck=1\ngpgkey=https://packages.microsoft.com/keys/microsoft.asc" > /etc/yum.repos.d/vscode.repo'
sudo yum install code
```

**Other Options:**
- **PyCharm Community**: Download from JetBrains website
- **Vim/Neovim**: `sudo apt install vim` or `sudo yum install vim`
- **Emacs**: `sudo apt install emacs` or `sudo yum install emacs`

#### 1.6 Verify Prerequisites
```bash
python3 --version
ffmpeg -version
espeak-ng --version
ollama --version
```

### Step 2: Setup Demo Environment

#### 2.1 Extract Demo Files
```bash
# Extract to your desired location
unzip offline-demo.zip -d ~/offline-demo
cd ~/offline-demo
```

#### 2.2 Create Virtual Environment
```bash
python3 -m venv .venv
```

#### 2.3 Activate Virtual Environment
```bash
source .venv/bin/activate
```
You should see `(.venv)` prefix in your terminal prompt.

#### 2.4 Install Dependencies
```bash
pip install -r requirements.txt
```

#### 2.5 Download Gemma 3 1B Model
Start Ollama service and download the required model:
```bash
# Start Ollama service in background
ollama serve &

# Download Gemma 3 1B model
ollama pull gemma3:1b
```

**Model Download Details:**
- **Size:** ~1GB download
- **Time:** 5-15 minutes depending on internet speed
- **Storage:** Ensure you have at least 2GB free space
- **Note:** This is a one-time download; the model will be cached locally

**Alternative: Run Ollama as a service**
```bash
# To run Ollama as a system service (optional)
sudo systemctl enable ollama
sudo systemctl start ollama
```

### Step 3: Verify Ollama Setup

Before running the demo, verify that Ollama and the Gemma model are working:

#### 3.1 Test Ollama Installation
```bash
ollama list
# Should show gemma3:1b in the list of installed models
```

#### 3.2 Test Gemma 3 1B Model
```bash
ollama run gemma3:1b "Hello, how are you?"
# Should return a response from the model
```

**Note:** If the model responds successfully, your Ollama setup is ready for the demo.

### Step 4: Run Demo

#### 4.1 Run STS (Speech-to-Speech) Demo
```bash
python sts.py
```

#### 4.2 Run TTS (Text-to-Speech) Demo
```bash
python tts.py
```

### Step 5: Deactivate Environment (When Done)
```bash
deactivate
```

---

## Troubleshooting

### Common Issues

#### Windows Issues

**Error: "Microsoft Visual C++ 14.0 is required"**
- **Solution:** Install Visual C++ Build Tools as described in Step 1.1
- **Alternative:** Install Visual Studio Community with C++ workload

**Error: "FFmpeg not found"**
- **Solution:** Ensure FFmpeg is installed and added to system PATH
- **Verification:** Run `ffmpeg -version` in Command Prompt

**Error: "python is not recognized"**
- **Solution:** Reinstall Python and check "Add Python to PATH" during installation
- **Alternative:** Use `py` instead of `python` command

#### Linux Issues

**Error: "No module named '_ctypes'"**
- **Solution:** Install libffi development package
  ```bash
  # Ubuntu/Debian
  sudo apt install -y libffi-dev
  
  # CentOS/RHEL/Fedora
  sudo yum install -y libffi-devel
  ```

**Error: "Failed building wheel for [package]"**
- **Solution:** Ensure build tools are installed
  ```bash
  sudo apt install -y python3-dev build-essential
  ```

**Error: "espeak-ng: command not found"**
- **Solution:** Install eSpeak-NG as described in Step 1.4

**Error: "ollama: command not found"**
- **Solution:** Install Ollama from the official website and ensure it's added to your system PATH
- **Windows:** Restart Command Prompt after installation
- **Linux:** Run `source ~/.bashrc` or restart terminal

**Error: "Failed to download gemma3:1b"**
- **Solution:** Check internet connection and try again
- **Alternative:** Ensure sufficient disk space (at least 2GB free)
- **Verification:** Run `ollama list` to check if model was partially downloaded

**Error: "Ollama server not running"**
- **Windows Solution:** Run `ollama serve` in a separate Command Prompt
- **Linux Solution:** Start service with `ollama serve &` or `sudo systemctl start ollama`

**IDE Installation Issues**
- **VS Code not starting:** Try running as administrator/sudo
- **Extension installation fails:** Check internet connection and VS Code version compatibility

### Performance Optimization

#### For Low-Memory Systems
If you encounter memory issues:
1. Close other applications
2. Consider processing files in smaller batches
3. Monitor system resources during execution

#### For Slower Systems
- First run may take longer due to model loading
- Subsequent runs will be faster due to caching
- Consider using SSD storage for better I/O performance

### Verification Steps

#### Test Installation
After setup, verify everything works:

1. **Check Python Environment:**
   ```bash
   # Windows
   .venv\Scripts\activate && python --version
   
   # Linux
   source .venv/bin/activate && python --version
   ```

2. **Check Required Packages:**
   ```bash
   python -c "import torch; import onnxruntime; print('Core packages OK')"
   python -c "import sherpa_onnx; print('Sherpa-ONNX OK')"
   ```

3. **Check Audio Processing:**
   ```bash
   ffmpeg -version
   # Linux only
   espeak-ng --version
   ```

4. **Check Ollama and Gemma Model:**
   ```bash
   ollama --version
   ollama list | grep gemma3
   ollama run gemma3:1b "Test message" --timeout 10s
   ```

---

## System Requirements

### Minimum Requirements
- **RAM:** 4GB (8GB recommended)
- **Storage:** 3GB free space
- **CPU:** Multi-core processor (Intel i5 or AMD equivalent)
- **OS:** Windows 10+, Ubuntu 18.04+, CentOS 7+

### Recommended Requirements
- **RAM:** 8GB or more (12GB+ recommended for smooth Gemma 3 1B operation)
- **Storage:** SSD with 5GB+ free space (additional 2GB for Ollama models)
- **CPU:** Intel i7/AMD Ryzen 5 or better
- **GPU:** Optional, but CUDA-compatible GPU will improve performance
- **Internet:** Required only for initial setup and model downloads

---

## Contact & Support

If you encounter issues not covered in this guide:

1. Check that all prerequisites are properly installed
2. Ensure you're using the correct Python version (3.8+)
3. Verify that the virtual environment is activated before running commands
4. Make sure all required system dependencies are installed

**Note:** All processing runs completely offline. No internet connection is required after initial setup.