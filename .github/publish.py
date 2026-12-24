"""Create the ClickMobs Mod Port if needed and submit the verified release."""
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import tomllib
import zipfile

key = os.environ.get("CALCITE_CREATOR_KEY")
if not key:
    raise SystemExit("Set CALCITE_CREATOR_KEY in GitHub Actions.")


def studio(tool, **fields):
    if tool != "list_projects":
        fields["project"] = "clickmobs"
    request = {"jsonrpc": "2.0", "method": "tools/call", "id": 1,
               "params": {"name": tool, "arguments": fields}}
    client = http.client.HTTPSConnection("calcitemc.com", timeout=90)
    try:
        client.request("POST", "/mcp", json.dumps(request),
                       {"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        response = client.getresponse()
        if response.status != 200:
            raise SystemExit(f"Studio {tool} failed with HTTP {response.status}")
        result = json.load(response).get("result")
        if not result or result.get("isError"):
            message = (result or {}).get("content", [{}])[0].get("text", "Invalid MCP response")
            reason = message.replace(key, "[redacted]").splitlines()[0][:360]
            raise SystemExit(f"Studio rejected {tool}: {reason}")
        return result["structuredContent"]["data"]
    finally:
        client.close()


bundle = Path("clickmobs.calcite")
with zipfile.ZipFile(bundle) as archive:
    manifest = tomllib.loads(archive.read("plugin.toml").decode())
    description = archive.read("assets/description.md").decode()
    assert manifest["id"] == "clickmobs" and "port" in manifest["directory"]
tag = os.environ["RELEASE_TAG"]
assert tag == "v" + manifest["version"]
data = bundle.read_bytes()
digest = hashlib.sha256(data).hexdigest()
if not any(row["id"] == "clickmobs" for row in studio("list_projects")):
    listing = manifest["directory"]
    port = listing["port"]
    studio("create_project", kind="port", name=manifest["name"],
           summary=listing["summary"], description=description,
           tags=listing["tags"], category=listing["category"],
           repository=listing["source"], homepage=listing["homepage"],
           issues=listing["issues"], commands=listing["commands"],
           upstream=port["project_page"], original=port["upstream"],
           authors=", ".join(port["authors"]), maintainers=", ".join(port["maintainers"]),
           license=listing["license"], permission=port["license_or_permission"])
draft = studio("get_project")
if draft["id"] != "clickmobs" or draft["kind"] != "port":
    raise SystemExit("Expected the clickmobs Mod Port project.")
for entry in studio("list_releases"):
    if entry["version"] == manifest["version"]:
        if entry["sha256"] != digest:
            raise SystemExit("This version already has a different bundle. Use a new version.")
        break
else:
    entry = studio("upload_release", revision=draft["revision"], tag=tag,
                   bundle=base64.b64encode(data).decode("ascii"))
    if entry["id"] != "clickmobs" or entry["sha256"] != digest:
        raise SystemExit("Unexpected Studio receipt.")
if entry["state"] not in {"pending", "approved", "published"}:
    raise SystemExit("Check the release status in Studio.")
print("ClickMobs", tag, entry["state"])
