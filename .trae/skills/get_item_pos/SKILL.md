---
name: "get_item_pos"
description: "Identifies position of UI elements in a screenshot by description. Invoke when you need to find position of specific UI control in a process window."
---

# Get Item Position Skill

## Skill Purpose

This skill helps identify the position of specific UI elements in a process screenshot. It takes a screenshot, window dimensions, and a description of what to find, then uses an AI model to determine the location coordinates.

## When to Use

Use this skill when:
- You need to find the position of a specific UI control (button, text box, menu item, etc.) in a process window
- You need to simulate clicks on GUI elements programmatically
- You need to verify UI element placement during testing
- You're working with automated GUI testing or interaction

## Usage

### Input Requirements

The skill requires three inputs:

1. **Screenshot Image**: A screenshot of the process window containing the UI element
2. **Window Size**: The dimensions (width, height) of the process window
3. **Item Description**: A clear text description of the UI element to locate

### Example Usage

```python
# Example: Finding a button position
screenshot_path = "process_window.png"
window_size = (1280, 720)
item_description = "The blue 'Submit' button at the bottom of the form"

result = get_item_pos(screenshot_path, window_size, item_description)
print(f"Found at position: {result}")
```

### Return Format

The skill returns coordinates in the following format:
```
{
  "x": <horizontal position>,
  "y": <vertical position>,
  "confidence": <confidence score 0-1>
}
```

## Best Practices

1. **Clear Descriptions**: Provide detailed descriptions including color, text, size, and position relative to other elements
2. **High-Quality Screenshots**: Use clear, well-lit screenshots without blurriness
3. **Accurate Window Size**: Ensure window dimensions match the screenshot exactly
4. **Multiple Attempts**: If initial detection fails, try rephrasing the description or taking a new screenshot

## Notes

- Coordinates are relative to the top-left corner of the window
- Confidence score indicates how sure the model is about the detection
- Always verify the position before using it for critical operations
