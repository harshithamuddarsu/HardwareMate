# HardwareMate – Local AI Hardware Assistant

HardwareMate is a local AI-powered hardware Q&A assistant that answers natural-language questions about a computer's hardware specifications.

It uses **Ollama with Qwen3 4B** for local language-model inference and Python-based hardware inspection tools to retrieve system information.

## Features

- Ask questions about your computer in natural language.
- Retrieve CPU, memory, disk, GPU, and operating system information.
- Use local AI inference through Ollama.
- AI-powered tool selection to identify which hardware inspection function is needed.
- Ask for user approval before executing hardware inspection tools.
- Support one-time approval and session-level trusted approval.
- Maintain conversation context for follow-up questions.
- Use an allowlist of predefined, read-only inspection tools.

## Technology Stack

- Python
- Ollama
- Qwen3 4B
- psutil
- SQLite is not required for this project.

## Project Structure

```text
HardwareMate/
│
├── tools/
│   └── hardware.py
│
├── approvals.py
├── main.py
├── planner.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Prerequisites

- Python 3.10 or later
- Ollama installed
- Qwen3 4B model downloaded
- Windows or Linux

For Linux-specific hardware information, utilities such as `lscpu`, `free`, `lsblk`, and `lspci` are used when available.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/harshithamuddarsu/HardwareMate.git
cd HardwareMate
```

### 2. Create and activate a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and download the local model

Install Ollama from https://ollama.com/

Download Qwen3 4B:

```bash
ollama pull qwen3:4b
```

Verify the model:

```bash
ollama list
```

### 5. Run HardwareMate

Make sure Ollama is running, then execute:

```bash
python main.py
```

## Example Usage

```text
You: How much RAM do I have?

Proposed hardware inspection:
Collect installed and available RAM information.

ACTION APPROVAL

Proposed action: get_memory_info

Choose an option:
YES   - Execute this action once
NO    - Cancel this action
TRUST - Automatically approve this tool for the current session

Your choice: YES

HARDWARE INFORMATION
{
  "total_ram_gb": 15.4,
  "available_ram_gb": 3.84,
  "used_ram_percent": 75.1
}
```

Other example questions:

- How many CPU cores does my computer have?
- What is my disk capacity?
- Which GPU do I have?
- What operating system am I using?
- Summarize my hardware specifications.

## Safety and Privacy

- HardwareMate uses predefined hardware inspection functions.
- Only registered tools can be executed.
- Hardware inspection is read-only.
- The application requests user approval before running a tool.
- `YES` approves an action once.
- `NO` cancels the action.
- `TRUST` approves that tool