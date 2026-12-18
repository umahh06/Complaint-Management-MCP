"""
Simple interactive MCP test client.
This is optional: Claude Desktop can connect directly to server.py.
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_FILE = Path(__file__).with_name("server.py").resolve()


async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_FILE)],
        env=None
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            tools_result = await session.list_tools()
            print("\nComplaint Management MCP Client")
            print("Available tools:")
            for tool in tools_result.tools:
                print(f"- {tool.name}: {tool.description}")

            while True:
                print("\n1. Register complaint")
                print("2. View all complaints")
                print("3. Search complaint by ID")
                print("4. Update complaint status")
                print("5. Search complaints by priority")
                print("6. Delete complaint")
                print("7. Count open and resolved complaints")
                print("0. Exit")

                choice = input("Choose an option: ").strip()

                if choice == "0":
                    print("Goodbye!")
                    break
                elif choice == "1":
                    arguments = {
                        "complaint_id": input("Complaint ID: ").strip(),
                        "customer_name": input("Customer name: ").strip(),
                        "issue": input("Issue: ").strip(),
                        "priority": input("Priority (Low/Medium/High): ").strip()
                    }
                    tool_name = "register_complaint"
                elif choice == "2":
                    arguments = {}
                    tool_name = "view_all_complaints"
                elif choice == "3":
                    arguments = {"complaint_id": input("Complaint ID: ").strip()}
                    tool_name = "search_complaint_by_id"
                elif choice == "4":
                    arguments = {
                        "complaint_id": input("Complaint ID: ").strip(),
                        "new_status": input("New status (Open/In Progress/Resolved): ").strip()
                    }
                    tool_name = "update_complaint_status"
                elif choice == "5":
                    arguments = {"priority": input("Priority (Low/Medium/High): ").strip()}
                    tool_name = "search_complaints_by_priority"
                elif choice == "6":
                    arguments = {"complaint_id": input("Complaint ID to delete: ").strip()}
                    tool_name = "delete_complaint"
                elif choice == "7":
                    arguments = {}
                    tool_name = "count_open_and_resolved_complaints"
                else:
                    print("Invalid option. Please choose 0 to 7.")
                    continue

                result = await session.call_tool(tool_name, arguments)
                for item in result.content:
                    if hasattr(item, "text"):
                        print("\nResult:")
                        print(item.text)
                if result.isError:
                    print("The MCP tool reported an error.")


if __name__ == "__main__":
    asyncio.run(main())
