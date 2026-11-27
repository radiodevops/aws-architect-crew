from rich.console import Console
from rich.markdown import Markdown


class PrettyOutput:
    """Shows what the agent does in the terminal: one line per tool call, and its Markdown as real tables.

    Strands prints the raw text by default. This waits for each message to finish, then renders it.
    """

    def __init__(self):
        self.console = Console()
        self.text = ""
        self.tool_count = 0
        self.after_tools = False

    def __call__(self, **kwargs):
        self.text += kwargs.get("data", "")
        event = kwargs.get("event", {})
        tool_use = event.get("contentBlockStart", {}).get("start", {}).get("toolUse")
        if tool_use:
            self._render()
            self.tool_count += 1
            self.after_tools = True
            print(f"Tool #{self.tool_count}: {tool_use['name']}")
        if "messageStop" in event:
            self._render()

    def _render(self):
        if self.text.strip():
            if self.after_tools:
                print()
            self.console.print(Markdown(self.text))
            print()
            self.after_tools = False
        self.text = ""
