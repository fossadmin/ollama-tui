#!/usr/bin/env python3
"""
Interactive TUI test
Tests keyboard input, tabs, and scrolling
"""
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, RichLog, TabbedContent, TabPane
from textual.containers import Container

class InteractiveTestApp(App):
    """Test app with more interactive features"""
    
    CSS = """
    RichLog {
        height: 1fr;
        border: solid green;
    }
    
    Input {
        dock: bottom;
    }
    """
    
    def compose(self) -> ComposeResult:
        yield Header()
        
        # Tabs to test tab switching
        with TabbedContent():
            with TabPane("Chat Test"):
                yield RichLog(id="log")
            
            with TabPane("Info"):
                yield RichLog(id="info")
        
        yield Input(placeholder="Type something and press Enter", id="input")
        yield Footer()
    
    def on_mount(self) -> None:
        """Run when app starts"""
        log = self.query_one("#log", RichLog)
        log.write("[bold green]✓ TUI loaded![/bold green]")
        log.write("Type in the box below and press Enter.")
        log.write("Try switching tabs, scrolling, and typing.")
        
        info = self.query_one("#info", RichLog)
        info.write("[yellow]Test Info[/yellow]")
        info.write("• Tabs work if you can see this")
        info.write("• Scrolling works if text goes off screen")
        info.write("• Input works if typing shows up")
    
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Run when you press Enter in the input box"""
        log = self.query_one("#log", RichLog)
        log.write(f"[cyan]You typed:[/cyan] {event.value}")
        
        # Clear the input
        event.input.value = ""
        
        # Test command
        if "quit" in event.value.lower():
            self.exit("User quit")

if __name__ == "__main__":
    print("Starting interactive TUI test...")
    print("Test these features:")
    print("1. Type in the input box and press Enter")
    print("2. Click the 'Info' tab")
    print("3. Scroll up and down")
    print("4. Type 'quit' to exit")
    print()
    
    app = InteractiveTestApp()
    result = app.run()
    print(f"\n✓ Interactive test complete: {result}")