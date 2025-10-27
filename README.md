
# Traffic Agent

A smart traffic monitoring agent that integrates Google Maps and Calendar APIs to provide intelligent routing and scheduling assistance.

## Features

- **Real-time Traffic Analysis**: Get current traffic conditions and route recommendations
- **Calendar Integration**: Sync with your calendar to optimize travel times
- **Intelligent Planning**: AI-powered suggestions for departure times and route selection
- **Evaluation Framework**: Built-in testing and performance evaluation

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yanglid/traffic-agent.git
cd traffic-agent
```

2. Install dependencies:
```bash
pip install -e .
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys - see SETUP_GUIDE.md for detailed instructions
```

## Configuration

**📋 See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions on obtaining API keys.**

Create a `.env` file with the following variables:
```bash
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
GMAIL_USER=your.email@gmail.com
GMAIL_APP_PASSWORD=your_gmail_app_password
OPENAI_API_KEY=your_openai_api_key  # Optional
```

## Usage

### Basic Usage
```bash
traffic-agent
```

### Automated Weekday Scheduling
Run the traffic agent automatically every weekday:

```bash
# Start with default time (8:45 AM Pacific)
./src/run_scripts/start_traffic_agent_scheduler.sh

# Customize schedule time with environment variables
SCHEDULE_HOUR=9 SCHEDULE_MINUTE=30 ./src/run_scripts/start_traffic_agent_scheduler.sh

# Different timezone
SCHEDULE_TIMEZONE="America/New_York" ./src/run_scripts/start_traffic_agent_scheduler.sh

# Or run directly with arguments
python -m traffic_agent.main --schedule --hour 9 --minute 30 --timezone "America/New_York"
```

The scheduler will:
- Run every weekday (Monday-Friday) at your specified time
- Use `caffeinate` to prevent your computer from sleeping
- Generate and email daily traffic reports
- Log all activity to `logs/traffic_agent_scheduler.log`

### One-time Manual Run
```bash
# Run with default prompt
traffic-agent

# Run with custom prompt
traffic-agent "Check traffic and suggest best departure time for 9:30 AM meeting"
```

### Running Tests
```bash
pytest tests/
```

### Running Evaluations

**📊 See [RUN_EVAL.md](tests/eval/RUN_EVAL.md) for evaluation setup and instructions.**

## Project Structure

```
├── src/traffic_agent/          # Main application code
│   ├── main.py                 # Entry point
│   └── tools/                  # Tool implementations
├── tests/                      # Test suite
│   ├── eval/                   # Evaluation framework
│   └── test_*.py              # Unit tests
├── .kiro/specs/               # Feature specifications
└── pyproject.toml             # Project configuration
```

## Development

### Setting up Development Environment

1. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install development dependencies:
```bash
pip install -e ".[dev]"
```

### Running Tests
```bash
pytest tests/ -v
```

### Code Style
This project follows PEP 8 style guidelines.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Google Maps API for traffic data
- Calendar APIs for scheduling integration