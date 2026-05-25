# Contributing

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/ATLAS-DEV78423/Graphify-Updated-Obsidian.git
   cd Graphify-Updated-Obsidian
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # Unix
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install pytest  # for running tests
   ```

## Running Tests

```bash
pytest tests/
```

## Code Style

- Follow PEP 8 conventions
- Include type hints for all public functions
- Write tests for new features

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes with clear commit messages
3. Run tests to ensure nothing is broken
4. Submit a pull request describing the changes
