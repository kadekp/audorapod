# Contributing to Audorapod

Thank you for your interest in contributing to Audorapod! This document provides guidelines and information for contributors.

## How to Contribute

### Reporting Issues

Before creating a new issue, please:
1. Check if a similar issue already exists
2. Provide a clear, descriptive title
3. Include steps to reproduce the problem
4. Add relevant system information (Python version, OS, etc.)
5. Include error messages and logs if applicable

### Suggesting Enhancements

Enhancement suggestions are welcome! Please include:
1. A clear description of the proposed feature
2. The motivation/use case for the enhancement
3. Any implementation ideas you might have
4. Examples of how the feature would be used

### Pull Requests

1. **Fork the repository** and create your feature branch:
   ```bash
   git checkout -b feature/amazing-feature
   ```

2. **Set up development environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Make your changes**:
   - Follow the existing code style and conventions
   - Add tests for new functionality
   - Update documentation as needed
   - Ensure all existing tests still pass

4. **Test your changes**:
   ```bash
   # Run the application with a test topic
   cd src
   python main.py --topic "test topic" --duration 2
   ```

5. **Commit your changes**:
   - Use clear, descriptive commit messages
   - Reference issue numbers when applicable
   - Keep commits focused and atomic

6. **Push to your fork** and create a pull request:
   - Provide a clear description of what your PR does
   - Reference any related issues
   - Include testing instructions

## Development Guidelines

### Code Style

- Follow PEP 8 Python style guidelines
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and reasonably sized
- Use type hints where appropriate

### Project Structure

```
audorapod/
├── src/                    # Main source code
├── prompts/               # AI prompt templates
├── output/                # Generated files (not committed)
├── requirements.txt       # Python dependencies
└── .env.example          # Environment variable template
```

### Adding New Features

When adding new features:
1. Consider backward compatibility
2. Add configuration options when appropriate
3. Update documentation
4. Add appropriate error handling
5. Consider performance implications

### Prompt Engineering

When modifying AI prompts in `/prompts/`:
1. Test thoroughly with different topics
2. Consider edge cases and unusual inputs
3. Maintain consistency in output format
4. Document any format changes

## Environment Setup

### Required API Keys

- **Exa.AI**: For research functionality
- **Azure OpenAI**: For script generation
- **ElevenLabs** (optional): For audio generation

### Dependencies

- Python 3.11+
- FFmpeg (for audio processing)
- See `requirements.txt` for Python packages

## Testing

Currently, testing is primarily manual. When testing:

1. Test with various topics (short, long, technical, general)
2. Test different duration settings (1-60 minutes)
3. Test audio generation if you have ElevenLabs access
4. Test error handling (invalid inputs, missing API keys)

## Documentation

When contributing:
- Update README.md if you change functionality
- Add inline comments for complex logic
- Update docstrings for API changes
- Consider adding examples for new features

## Questions or Help

If you need help or have questions:
1. Check existing issues for similar questions
2. Create a new issue with the "question" label
3. Be specific about what you're trying to achieve

## License

By contributing to Audorapod, you agree that your contributions will be licensed under the MIT License.

## Recognition

Contributors will be recognized in the project documentation. Thank you for helping make Audorapod better!