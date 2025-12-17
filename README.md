# Appium iOS Agent

A generic, reusable Appium agent for iOS app automation. Provides simple primitives for UI interaction - app-specific logic stays in your test scripts or AI assistant.

## Installation

### Prerequisites

1. **Appium Server** (v3.x)
   ```bash
   npm install -g appium
   appium driver install xcuitest
   ```

2. **Python 3.9+** with dependencies
   ```bash
   pip install Appium-Python-Client
   ```

3. **Xcode** with iOS Simulator

### Install the Agent

Copy `appium_agent.py` to your project, or install from the directory:

```bash
pip install -e /path/to/appium-ios-agent
```

## Quick Start

### 1. Start Appium Server
```bash
appium --relaxed-security &
```

### 2. Boot Simulator & Launch App
```bash
xcrun simctl boot "iPhone 16 Pro"
xcrun simctl launch booted com.example.myapp
```

### 3. Use the Agent

**CLI:**
```bash
# Tap an element by accessibility ID
python appium_agent.py --bundle-id com.example.myapp --tap SubmitButton

# Tap a button by visible text
python appium_agent.py --bundle-id com.example.myapp --tap-button "Sign In"

# Type into a field
python appium_agent.py --bundle-id com.example.myapp --type EmailField "user@example.com"

# Get text from an element
python appium_agent.py --bundle-id com.example.myapp --get-text WelcomeLabel

# Chain actions with wait
python appium_agent.py --bundle-id com.example.myapp \
  --tap-button "Generate" --wait 2 --get-text ResultLabel

# Debug: list all buttons
python appium_agent.py --bundle-id com.example.myapp --list-buttons
```

**Python:**
```python
from appium_agent import AppiumAgent

with AppiumAgent(bundle_id="com.example.myapp") as agent:
    # Navigate
    agent.tap("SettingsTab")
    agent.tap_button("Sign Out")
    
    # Input
    agent.type_text("SearchField", "hello world")
    
    # Read
    result = agent.get_text("StatusLabel")
    
    # Wait for async operations
    agent.tap_button("Submit")
    agent.wait(2)  # or agent.wait_for("SuccessLabel", timeout=10)
    
    # Gestures
    agent.swipe("up")
    agent.tap_coords(100, 200)
    
    # Debug
    agent.screenshot("debug.png")
    print(agent.list_buttons())
```

## API Reference

### Core Actions

| Method | Description |
|--------|-------------|
| `tap(identifier)` | Tap element by accessibility ID or name |
| `tap_button(text)` | Tap button by visible text/label |
| `type_text(id, text)` | Type into input field |
| `get_text(identifier)` | Get element's text content |
| `exists(identifier)` | Check if element exists |
| `wait(seconds)` | Wait for duration |
| `wait_for(id, timeout)` | Wait for element to appear |

### Gestures

| Method | Description |
|--------|-------------|
| `swipe(direction)` | Swipe: 'up', 'down', 'left', 'right' |
| `tap_coords(x, y)` | Tap at screen coordinates |

### Debug

| Method | Description |
|--------|-------------|
| `screenshot(path)` | Save screenshot to file |
| `page_source()` | Get XML source (for finding elements) |
| `list_buttons()` | List all button labels |
| `list_elements()` | List all elements with attributes |

## Usage with AI Assistants (Copilot, etc.)

This agent is designed for AI-assisted testing. The AI knows your app's structure and can compose commands:

```
Human: "Go to Settings and enable dark mode"

AI runs:
  python appium_agent.py --bundle-id com.myapp \
    --tap SettingsTab --wait 0.5
  python appium_agent.py --bundle-id com.myapp \
    --tap-button "Dark Mode" --wait 0.5
  python appium_agent.py --bundle-id com.myapp \
    --get-text ThemeLabel
```

### Copilot Instructions Example

Add to your `.github/copilot-instructions.md`:

```markdown
## iOS App Automation

Use the Appium agent for UI testing:

- Agent location: `automation/appium_agent.py`
- Bundle ID: `com.example.myapp`
- Start Appium: `appium --relaxed-security &`

Key elements:
| Element | Accessibility ID |
|---------|------------------|
| Login Button | LoginBtn |
| Email Field | EmailInput |
| Password Field | PasswordInput |
| Home Tab | HomeTab |
| Settings Tab | SettingsTab |

Example flow - Login:
1. `--tap EmailInput --type EmailInput "user@test.com"`
2. `--tap PasswordInput --type PasswordInput "password123"`
3. `--tap-button "Sign In" --wait 2`
4. `--get-text WelcomeLabel`
```

## Troubleshooting

### "No booted iOS simulator found"
```bash
xcrun simctl boot "iPhone 16 Pro"
```

### "Appium server not running"
```bash
appium --relaxed-security &
```

### Element not found
1. Use `--list-buttons` to see available buttons
2. Use `--page-source` to see full element tree
3. Ensure elements have `accessibilityIdentifier` set in code

### Finding Element Identifiers

**SwiftUI:**
```swift
Button("Submit") { ... }
    .accessibilityIdentifier("SubmitButton")
```

**UIKit:**
```swift
button.accessibilityIdentifier = "SubmitButton"
```

**.NET MAUI:**
```xml
<Button Text="Submit" AutomationId="SubmitButton" />
```

## License

MIT
