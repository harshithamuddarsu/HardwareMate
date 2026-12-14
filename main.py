import json

from planner import planner
from approvals import approval_manager
from tools.hardware import HARDWARE_TOOLS


SYSTEM_PROMPT = """
You are HardwareMate, a Linux hardware assistant.

Your job is to answer questions about the user's computer using
the available hardware inspection tools.

Rules:
1. Use tools whenever hardware information is needed.
2. Never invent hardware specifications.
3. You may call multiple tools for a question.
4. Use only the tools provided to you.
5. If information is unavailable, clearly say so.
6. Explain technical information in simple language.
7. Do not claim a capability or measurement that was not inspected.
8. Follow-up questions should use the conversation context.
9. Never request arbitrary shell commands.
"""


TOOL_DESCRIPTIONS = {
    "get_cpu_info": "Collect CPU model, architecture and core counts.",
    "get_memory_info": "Collect installed and available RAM information.",
    "get_disk_info": "Collect disk partitions and storage information.",
    "get_gpu_info": "Collect available GPU information.",
    "get_os_info": "Collect operating system information."
}


def create_tool_schemas():
    """Expose only predefined hardware tools to the LLM."""

    schemas = []

    for name, description in TOOL_DESCRIPTIONS.items():
        schemas.append({
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        })

    return schemas


TOOLS = create_tool_schemas()


def display_result(tool_name, result):
    print("\n========== HARDWARE INFORMATION ==========")
    print("Tool:", tool_name)
    print(json.dumps(result, indent=2))
    print("===========================================")


def answer_question(question, conversation):
    """Let Ollama select tools, obtain approval and generate an answer."""

    conversation.append({
        "role": "user",
        "content": question
    })

    for attempt in range(5):
        response = planner.chat(conversation, TOOLS)

        message = response.get("message", {})
        conversation.append(message)

        tool_calls = message.get("tool_calls", [])

        if not tool_calls:
            answer = message.get("content", "")
            print("\nHardwareMate:", answer or "I couldn't generate an answer.")
            return

        for tool_call in tool_calls:
            function = tool_call.get("function", {})
            tool_name = function.get("name")

            print("\nProposed hardware inspection:")
            print(TOOL_DESCRIPTIONS.get(tool_name, tool_name))

            # Reject any tool that is not in the fixed registry.
            if tool_name not in HARDWARE_TOOLS:
                result = {"error": "Unauthorized tool blocked."}

            elif not approval_manager.request_approval(tool_name):
                result = {
                    "status": "cancelled",
                    "message": "The user rejected this action."
                }

            else:
                try:
                    result = HARDWARE_TOOLS[tool_name]()
                    display_result(tool_name, result)

                except Exception as error:
                    result = {
                        "error": str(error)
                    }

            conversation.append({
                "role": "tool",
                "name": tool_name,
                "content": json.dumps(result)
            })

    print("\nHardwareMate: I reached the tool-call limit for this question.")
    print("Please ask a more specific question.")


def main():
    print("\n========================================")
    print("             HARDWAREMATE")
    print("       Local AI Hardware Assistant")
    print("========================================")

    print("\nPowered by local Ollama + Qwen3 4B")
    print("Your questions are processed locally.")
    print("\nCommands: exit | reset")

    conversation = [{
        "role": "system",
        "content": SYSTEM_PROMPT
    }]

    while True:
        question = input("\nYou: ").strip()

        if not question:
            continue

        if question.lower() == "exit":
            print("\nThank you for using HardwareMate!")
            break

        if question.lower() == "reset":
            approval_manager.reset_trust()
            conversation = [{
                "role": "system",
                "content": SYSTEM_PROMPT
            }]
            print("[INFO] Conversation context has been reset.")
            continue

        try:
            answer_question(question, conversation)

        except Exception as error:
            print("\n[ERROR]", error)


if __name__ == "__main__":
    main()
