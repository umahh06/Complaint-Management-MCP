"""
Complaint Management MCP Server
Run directly with Claude Desktop or test using client.py.
"""

import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Complaint Management System")

DATA_FILE = Path(__file__).with_name("complaints.json")
VALID_PRIORITIES = {"Low", "Medium", "High"}
VALID_STATUSES = {"Open", "In Progress", "Resolved"}


def load_complaints():
    """Load complaint records from the JSON file."""
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_complaints(complaints):
    """Save complaint records to the JSON file."""
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(complaints, file, indent=4)


def find_complaint(complaints, complaint_id):
    """Find one complaint by its ID."""
    wanted_id = str(complaint_id).strip().casefold()
    for complaint in complaints:
        if complaint["complaint_id"].casefold() == wanted_id:
            return complaint
    return None


@mcp.tool()
def register_complaint(complaint_id: str, customer_name: str, issue: str, priority: str) -> str:
    """Register a new complaint. Priority must be Low, Medium, or High."""
    complaint_id = str(complaint_id).strip()
    customer_name = str(customer_name).strip()
    issue = str(issue).strip()
    priority = str(priority).strip().title()

    if not complaint_id or not customer_name or not issue:
        return "Error: Complaint ID, customer name, and issue cannot be empty."
    if priority not in VALID_PRIORITIES:
        return "Error: Priority must be Low, Medium, or High."

    complaints = load_complaints()
    if find_complaint(complaints, complaint_id):
        return f"Error: Complaint ID '{complaint_id}' already exists."

    complaint = {
        "complaint_id": complaint_id,
        "customer_name": customer_name,
        "issue": issue,
        "priority": priority,
        "status": "Open"
    }
    complaints.append(complaint)
    save_complaints(complaints)
    return f"Complaint {complaint_id} registered successfully. Initial status: Open."


@mcp.tool()
def view_all_complaints() -> str:
    """View all registered complaints."""
    complaints = load_complaints()
    if not complaints:
        return "No complaints have been registered yet."
    return json.dumps(complaints, indent=2, ensure_ascii=False)


@mcp.tool()
def search_complaint_by_id(complaint_id: str) -> str:
    """Search for a complaint using its Complaint ID."""
    complaint = find_complaint(load_complaints(), complaint_id)
    if complaint is None:
        return f"No complaint found with ID '{complaint_id}'."
    return json.dumps(complaint, indent=2, ensure_ascii=False)


@mcp.tool()
def update_complaint_status(complaint_id: str, new_status: str) -> str:
    """Update a complaint status to Open, In Progress, or Resolved."""
    complaint_id = str(complaint_id).strip()
    new_status = str(new_status).strip().title()

    if new_status not in VALID_STATUSES:
        return "Error: Status must be Open, In Progress, or Resolved."

    complaints = load_complaints()
    complaint = find_complaint(complaints, complaint_id)
    if complaint is None:
        return f"No complaint found with ID '{complaint_id}'."

    complaint["status"] = new_status
    save_complaints(complaints)
    return f"Complaint {complaint_id} status updated to {new_status}."


@mcp.tool()
def search_complaints_by_priority(priority: str) -> str:
    """Find all complaints with priority Low, Medium, or High."""
    priority = str(priority).strip().title()
    if priority not in VALID_PRIORITIES:
        return "Error: Priority must be Low, Medium, or High."

    matches = [
        complaint for complaint in load_complaints()
        if complaint["priority"] == priority
    ]
    if not matches:
        return f"No complaints found with {priority} priority."
    return json.dumps(matches, indent=2, ensure_ascii=False)


@mcp.tool()
def delete_complaint(complaint_id: str) -> str:
    """Delete a complaint using its Complaint ID."""
    complaints = load_complaints()
    complaint = find_complaint(complaints, complaint_id)
    if complaint is None:
        return f"No complaint found with ID '{complaint_id}'."

    remaining = [
        item for item in complaints
        if item["complaint_id"].casefold() != str(complaint_id).strip().casefold()
    ]
    save_complaints(remaining)
    return f"Complaint {complaint_id} deleted successfully."


@mcp.tool()
def count_open_and_resolved_complaints() -> str:
    """Display the total number of Open and Resolved complaints."""
    complaints = load_complaints()
    open_count = sum(1 for item in complaints if item["status"] == "Open")
    resolved_count = sum(1 for item in complaints if item["status"] == "Resolved")
    return json.dumps({
        "total_complaints": len(complaints),
        "open_complaints": open_count,
        "resolved_complaints": resolved_count
    }, indent=2)


if __name__ == "__main__":
    # Claude Desktop communicates with this server over standard input/output.
    mcp.run(transport="stdio")
