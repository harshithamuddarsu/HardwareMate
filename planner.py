import json
import urllib.request
import urllib.error


class QuestionPlanner:
    def __init__(self, model="qwen3:4b"):
        self.model = model
        self.api_url = "http://localhost:11434/api/chat"

    def chat(self, messages, tools=None):
        """Send a conversation to the local Ollama model."""

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }

        if tools:
            payload["tools"] = tools

        request = urllib.request.Request(
            self.api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return json.loads(response.read().decode("utf-8"))

        except urllib.error.URLError as error:
            raise RuntimeError(
                "Cannot connect to Ollama. Make sure Ollama is running."
            ) from error

        except TimeoutError as error:
            raise RuntimeError(
                "Ollama took too long to respond. Please try again."
            ) from error


planner = QuestionPlanner()
