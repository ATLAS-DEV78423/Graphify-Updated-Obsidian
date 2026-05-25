# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability, please open an issue at:
https://github.com/ATLAS-DEV78423/Graphify-Updated-Obsidian/issues

Please do not report security vulnerabilities via public GitHub issues if they
could be exploited in production. Instead, reach out directly to the maintainers.

## Best Practices

- Never commit API keys or secrets to the repository
- Use environment variables (e.g., `OPENROUTER_API_KEY`, `HUGGINGFACE_API_KEY`)
  rather than hardcoding credentials
- Review any LLM-generated content before using it in production contexts
