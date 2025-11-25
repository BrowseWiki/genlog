# genlog - AI-Powered Changelog Generator

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

Generate professional changelogs from Git commits using AI.

[中文文档](./README_CN.md) | [English](./README.md)

## Features

- 🐍 Python script implementation for robust cross-platform support
- 🤖 AI-powered (OpenAI-compatible API) for high-quality changelog generation
- 📝 Automatic categorization (Features, Fixes, Improvements, etc.)
- 🔄 Incremental generation - only processes new commits
- 🎯 Supports multiple LLM models
- 📚 Maintains style consistency based on previous changelogs

## Quick Installation

### Method 1: One-Command Installation (Recommended)

Run this command in any Git repository:

```bash
curl -s https://raw.githubusercontent.com/BrowseWiki/genlog/main/genlog.py -o genlog.py
```

### Method 2: Manual Download

```bash
git clone https://github.com/BrowseWiki/genlog.git
cd genlog
cp genlog.py /path/to/your/project/
```

## Usage

### 1. Configure Environment Variables

Set the following environment variables before use:

```bash
export LLM_API_HOST="https://api.openai.com/v1"  # or other OpenAI-compatible API endpoint
export LLM_API_KEY="your-api-key-here"          # your API key
export LLM_API_MODEL="gpt-4o-mini"              # model to use
```

**Supported LLM Services:**
- OpenAI (GPT-4, GPT-3.5-turbo, etc.)
- Other OpenAI-compatible services (Azure OpenAI, locally deployed models, etc.)

### 2. Generate Changelog

Run in the root directory of your Git repository:

```bash
python3 genlog.py
```

The script will automatically:
- Detect the location of the last generated changelog
- Fetch new Git commit information
- Call AI to generate professionally formatted changelog
- Save to `changelog/YYYYMMDD-COMMITHASH.md`

### 3. View Generated Changelog

```bash
# View latest changelog
cat changelog/$(ls changelog/ | sort | tail -n 1)

# View all changelogs
ls -la changelog/
```

## Example Output

Generated changelog format:

```markdown
## Features
- Add user authentication system (#123)
- Implement dark mode toggle (#456)

## Fixes
- Fix memory leak in data processing (#789)
- Resolve login timeout issue (#101)

## Improvements
- Optimize database queries for better performance
- Update documentation with new API endpoints
```

## Dependencies

**Required:**
- `python3` (standard library only, no pip install required)
- `git` - for commit information

## How It Works

1. **Detect Change Range** - Automatically find new commits since last changelog generation
2. **Extract Git Logs** - Get commit info (hash, message, author)
3. **AI Processing** - Send to LLM to generate professional changelog format
4. **Style Consistency** - Reference previous changelogs for consistent formatting
5. **Save Output** - Generate timestamped filename with commit hash

## Advanced Usage

### CI/CD Integration

Add to GitHub Actions or other CI pipelines:

```yaml
- name: Generate Changelog
  run: |
    export LLM_API_HOST="${{ secrets.LLM_API_HOST }}"
    export LLM_API_KEY="${{ secrets.LLM_API_KEY }}"
    export LLM_API_MODEL="gpt-4o-mini"
    python3 genlog.py
```

## Troubleshooting

### Common Issues

**Q: "Missing required environment variables" error**
A: Ensure all required environment variables are set (LLM_API_HOST, LLM_API_KEY, LLM_API_MODEL)

**Q: "Current directory is not a git repository" error**
A: Run the script in the root directory of a Git repository

**Q: API call fails**
A: Check if API key is correct, network connection is working, and API endpoint is accessible

**Q: Generated changelog quality is poor**
A: Try a different model or adjust temperature parameter (requires script modification)

## License

This project is licensed under the [Apache License 2.0](LICENSE).

## Contributing

Issues and Pull Requests are welcome!

## Acknowledgments

Thanks to all contributors to open source projects.
