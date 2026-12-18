# Complaint Management MCP

A lightweight customer complaint tracker exposed as a [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server. It uses a local JSON file for storage and can be used from Claude Desktop or through the included interactive Python client.

## Features

- Register complaints with a unique complaint ID, customer name, issue, and priority.
- Find complaints by ID or priority.
- View all complaints and update their status.
- Delete a complaint by ID.
- Count total, open, and resolved complaints.
- Store records locally in `complaints.json`; no database service is required.

## Project files

| File | Purpose |
| --- | --- |
| `server.py` | FastMCP server and the seven complaint-management tools. |
| `client.py` | Optional interactive MCP client that starts the server over stdio. |
| `complaints.json` | Local JSON data store. It is initialized as an empty list for publication. |
| `requirements.txt` | Python package dependencies. |

## Architecture

```text
Claude Desktop ─┐
                ├── MCP over stdio ──> server.py ──> complaints.json
client.py ──────┘
```

The server reads and writes `complaints.json` in the same directory as `server.py`. The client is optional: Claude Desktop can launch the server directly.

## Requirements

- Python 3
- Packages listed in `requirements.txt`

## Installation

Open PowerShell in the project directory and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell does not allow environment activation, run pip using the virtual environment directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the interactive client

```powershell
python client.py
```

The client starts `server.py` as a subprocess, connects over stdio, lists the available tools, and presents a menu. Choose `0` to exit.

## Use with Claude Desktop

1. Install the project dependencies in a virtual environment as described above.
2. Locate Claude Desktop's configuration file. On Windows, it is typically:

   ```text
   %APPDATA%\Claude\claude_desktop_config.json
   ```

3. Add a server entry to the configuration. Replace both example paths with the **absolute paths** to your project and its virtual-environment Python executable:

   ```json
   {
     "mcpServers": {
       "complaint-management": {
         "command": "C:\\Path\\To\\Complaint_Management_MCP\\.venv\\Scripts\\python.exe",
         "args": [
           "C:\\Path\\To\\Complaint_Management_MCP\\server.py"
         ]
       }
     }
   }
   ```

   If the file already contains other MCP servers, add only the `"complaint-management"` entry under the existing `"mcpServers"` object; preserve valid JSON commas and braces.

4. Save the configuration and restart Claude Desktop. The server should appear among the available MCP tools.

The server uses stdio for MCP communication. Do not add diagnostic `print()` statements to its standard output, because that stream is used by the MCP protocol.

## Available MCP tools

| Tool | Purpose |
| --- | --- |
| `register_complaint` | Add a complaint. Requires `complaint_id`, `customer_name`, `issue`, and `priority`. |
| `view_all_complaints` | Return all stored complaints. |
| `search_complaint_by_id` | Find one complaint by its ID. |
| `update_complaint_status` | Set a complaint's status using its ID and `new_status`. |
| `search_complaints_by_priority` | Find complaints matching a priority. |
| `delete_complaint` | Permanently remove a complaint by its ID. |
| `count_open_and_resolved_complaints` | Return the total number of complaints and the counts in Open and Resolved status. |

Allowed priorities are `Low`, `Medium`, and `High`. Allowed statuses are `Open`, `In Progress`, and `Resolved`. The server trims and normalizes capitalization for these values. Complaint IDs are trimmed and duplicate IDs are checked without regard to capitalization.

## Data and privacy

The committed `complaints.json` starts as an empty list:

```json
[]
```

Using the application writes complaint records to this file. Complaint data may contain personal or sensitive information. Do not publish real customer records: clear the file and verify its contents before committing or pushing changes. The `.gitignore` intentionally does not ignore `complaints.json`, so the published starter file remains available.

## License

No license is currently specified. Add a license before allowing others to reuse or distribute this project.
