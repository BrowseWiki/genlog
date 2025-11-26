#!/usr/bin/env python3
import os
import sys
import json
import subprocess
import urllib.request
import urllib.error
from datetime import datetime

# Configuration
CHANGELOG_DIR = "changelog"
REQUIRED_VARS = ["LLM_API_HOST", "LLM_API_KEY", "LLM_API_MODEL"]

def log_info(msg):
    print(f"\033[0;32m[INFO]\033[0m {msg}")

def log_warn(msg):
    print(f"\033[1;33m[WARN]\033[0m {msg}")

def log_error(msg):
    print(f"\033[0;31m[ERROR]\033[0m {msg}")

def check_env():
    missing = [var for var in REQUIRED_VARS if not os.environ.get(var)]
    if missing:
        log_error(f"Missing environment variables: {', '.join(missing)}")
        sys.exit(1)

def run_command(cmd):
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return None

def get_last_changelog():
    if not os.path.exists(CHANGELOG_DIR):
        return None, None
    
    files = [f for f in os.listdir(CHANGELOG_DIR) if f.endswith(".md")]
    if not files:
        return None, None
    
    # Sort by filename (YYYYMMDD-hash)
    files.sort()
    last_file = files[-1]
    
    # Extract commit hash (filename format: date-hash.md)
    try:
        basename = os.path.splitext(last_file)[0]
        last_commit = basename.split("-")[-1]
        return last_file, last_commit
    except:
        return last_file, None

def get_git_logs(last_commit=None):
    if last_commit:
        # Check if commit exists
        if run_command(f'git cat-file -e "{last_commit}^{{commit}}"') is None:
            log_warn(f"Previous commit {last_commit} not found in history. Fetching last 50 commits.")
            cmd = 'git log -n 50 --pretty=format:"- %h %s (by %an)" --no-merges'
        else:
            current_head = run_command("git rev-parse --short HEAD")
            if last_commit == current_head:
                return None # No new commits
            cmd = f'git log {last_commit}..HEAD --pretty=format:"- %h %s (by %an)" --no-merges'
    else:
        cmd = 'git log -n 50 --pretty=format:"- %h %s (by %an)" --no-merges'
    
    return run_command(cmd)

def get_context():
    if not os.path.exists(CHANGELOG_DIR):
        return ""
    
    files = sorted([f for f in os.listdir(CHANGELOG_DIR) if f.endswith(".md")])
    recent_files = files[-2:] # Get last 2 files
    
    context = []
    for f in recent_files:
        path = os.path.join(CHANGELOG_DIR, f)
        try:
            with open(path, 'r', encoding='utf-8') as file:
                context.append(f"--- File: {f} ---\n{file.read()}")
        except Exception as e:
            log_warn(f"Could not read context file {f}: {e}")
            
    return "\n\n".join(context)

def call_llm(logs, context):
    api_host = os.environ["LLM_API_HOST"].rstrip('/')
    api_key = os.environ["LLM_API_KEY"]
    model = os.environ["LLM_API_MODEL"]

    # URL Construction logic matching the shell script intent
    if not api_host.endswith("/v1/chat/completions"):
        if "/v1" in api_host and not api_host.endswith("/v1"):
             # Host likely ends in /v1/something, leave it? No, usually strictly base or full path.
             # Let's assume if it doesn't have chat/completions, we add it.
             pass
        
        if api_host.endswith("/v1"):
            api_url = f"{api_host}/chat/completions"
        else:
            # Check if it already has v1 but maybe not at end
            if "/v1/" not in api_host:
                 api_url = f"{api_host}/v1/chat/completions"
            else:
                 # It has v1 somewhere but not at end, maybe user gave full path?
                 # If it doesn't end in chat/completions, append.
                 api_url = f"{api_host}/v1/chat/completions"
    else:
        api_url = api_host

    log_info(f"Generating changelog using {model}...")
    log_info(f"API URL: {api_url}")

    system_prompt = """You are an expert developer tasked with writing a Changelog. 
Analyze the provided git commit messages and generate a clear, concise, and professional Markdown changelog.
- Group changes logically (e.g., Features, Fixes, Refactoring, Chore).
- Use the provided 'Previous Changelog Context' to maintain consistent style and avoid duplication if there is overlap.
- Focus on the 'What' and 'Why' rather than technical implementation details unless necessary.
- Do NOT include a main H1 title (like '# Changelog'), start directly with H2 or bullet points.
"""

    user_prompt = f"""
# New Git Commits
{logs}

# Previous Changelog Context (For Reference Style)
{context}

Please generate the Markdown changelog for the new commits.
"""

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.5
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    try:
        req = urllib.request.Request(api_url, data=json.dumps(payload).encode('utf-8'), headers=headers)
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result['choices'][0]['message']['content']
    except urllib.error.HTTPError as e:
        log_error(f"HTTP Error {e.code}: {e.reason}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"Response body: {error_body}")
        except:
            pass
        sys.exit(1)
    except Exception as e:
        log_error(f"Error calling LLM: {e}")
        sys.exit(1)

def main():
    check_env()
    
    if not os.path.isdir(".git"):
        log_error("Current directory is not a git repository.")
        sys.exit(1)

    if not os.path.exists(CHANGELOG_DIR):
        log_info(f"Creating {CHANGELOG_DIR} directory...")
        os.makedirs(CHANGELOG_DIR)

    current_commit = run_command("git rev-parse --short HEAD")
    current_date = datetime.now().strftime("%Y%m%d")
    output_file = os.path.join(CHANGELOG_DIR, f"{current_date}-{current_commit}.md")

    if os.path.exists(output_file):
        log_warn(f"Changelog for commit {current_commit} already exists: {output_file}")
        sys.exit(0)

    last_file, last_commit = get_last_changelog()
    
    if last_commit:
        log_info(f"Found previous changelog: {last_file} (Last commit: {last_commit})")
    else:
        log_info("No valid previous changelog found.")

    logs = get_git_logs(last_commit)
    if not logs:
        log_info("No new commits found.")
        sys.exit(0)

    context = get_context()
    
    content = call_llm(logs, context)
    
    if content:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        log_info(f"Changelog generated successfully: {output_file}")
        print("-" * 40)
        print(content)
        print("-" * 40)
    else:
        log_error("Failed to generate content.")
        sys.exit(1)

if __name__ == "__main__":
    main()

