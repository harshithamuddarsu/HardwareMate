class ApprovalManager:
    """
    Manages user permission for hardware inspection tools.

    YES   - Approve this action once.
    NO    - Reject this action.
    TRUST - Approve eligible tools automatically
            for the current application session.
    """

    def __init__(self):
        self.trusted_tools = set()

        # Only these predefined read-only tools are eligible.
        self.allowed_tools = {
            "get_cpu_info",
            "get_memory_info",
            "get_disk_info",
            "get_gpu_info",
            "get_os_info"
        }

    def request_approval(self, tool_name):
        """Ask the user before executing a hardware tool."""

        if tool_name not in self.allowed_tools:
            print("\n[SECURITY] This tool is not allowed.")
            return False

        # Check whether the user trusted this tool earlier.
        if tool_name in self.trusted_tools:
            print(f"\n[TRUSTED] Automatically approving {tool_name}.")
            return True

        print("\n--------------------------------")
        print("       ACTION APPROVAL")
        print("--------------------------------")
        print(f"Proposed action: {tool_name}")
        print("This is a read-only hardware inspection.")

        print("\nChoose an option:")
        print("YES   - Execute this action once")
        print("NO    - Cancel this action")
        print("TRUST - Automatically approve this tool")
        print("        for the current session")

        while True:
            choice = input("\nYour choice (YES/NO/TRUST): ")
            choice = choice.strip().upper()

            if choice == "YES":
                print("[APPROVED] Executing once.")
                return True

            elif choice == "NO":
                print("[REJECTED] Action cancelled.")
                return False

            elif choice == "TRUST":
                self.trusted_tools.add(tool_name)
                print(f"[TRUSTED] {tool_name} approved for this session.")
                return True

            else:
                print("Invalid choice. Please enter YES, NO, or TRUST.")

    def reset_trust(self):
        """Remove all trusted permissions."""

        self.trusted_tools.clear()
        print("[INFO] Session permissions have been reset.")


# One approval manager for the current application session.
approval_manager = ApprovalManager()
