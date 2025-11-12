#!/usr/bin/env python3
"""Minimal TUI test"""
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Label, Button
from textual.containers import Container

class TestApp(App):
    """Minimal test app"""
    
    def compose(self) -> ComposeResult:
        yield Header()
        yield Container(
            Label("TUI Test - If you see this, Textual is working!"),
            Button("Click me", id="test-btn")
        )
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "test-btn":
            self.exit(message="Button worked!")

if __name__ == "__main__":
    app = TestApp()
    result = app.run()
    print(f"TUI test result: {result}")