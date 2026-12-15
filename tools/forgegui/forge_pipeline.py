#!/usr/bin/env python3
"""
Durable, ledger-backed ForgeGUI MCP asset generator for gameRblx.
Records every uploaded reference asset_id, request_id, job_id, and downloaded file
in assets/forgegui/ledger.json so paid jobs are never duplicated or lost.
"""

import json
import os
import sys
import time
import urllib.request

from tools.forgegui.forge_mcp_client import ForgeMCPClient, parse_tool_result

LEDGER_PATH = "assets/forgegui/ledger.json"


def load_ledger():
    if os.path.exists(LEDGER_PATH):
        with open(LEDGER_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"uploads": {}, "jobs": {}}


def save_ledger(ledger):
    os.makedirs(os.path.dirname(LEDGER_PATH), exist_ok=True)
    with open(LEDGER_PATH, "w", encoding="utf-8") as f:
        json.dump(ledger, f, indent=2, ensure_ascii=False)
        f.write("\n")


def upload_reference_image(client, ledger, key, img_path):
    if key in ledger["uploads"] and ledger["uploads"][key].get("asset_id"):
        return ledger["uploads"][key]["asset_id"]

    data = open(img_path, "rb").read()
    ext = os.path.splitext(img_path)[1].lower()
    ctype = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}[ext]

    auth = parse_tool_result(
        client.call_tool("image_upload_authorize", {"content_type": ctype, "byte_size": len(data)})
    )
    upload_url = auth["upload_url"]
    req = urllib.request.Request(upload_url, data=data, headers={"Content-Type": ctype}, method="PUT")
    with urllib.request.urlopen(req, timeout=60) as resp:
        if resp.status not in (200, 201, 204):
            raise RuntimeError(f"Upload failed with HTTP {resp.status}")

    reg = parse_tool_result(client.call_tool("image_upload_register", {"upload_id": auth["upload_id"]}))
    asset_id = reg["asset_id"]
    ledger["uploads"][key] = {
        "path": img_path,
        "asset_id": asset_id,
        "width": reg.get("width"),
        "height": reg.get("height"),
        "sha256": reg.get("sha256"),
    }
    save_ledger(ledger)
    print(f"[Upload] {key} -> {asset_id} ({reg.get('width')}x{reg.get('height')})")
    return asset_id


def find_download_urls(obj, found=None):
    if found is None:
        found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and v.startswith("http"):
                found.append((k, v))
            else:
                find_download_urls(v, found)
    elif isinstance(obj, list):
        for item in obj:
            find_download_urls(item, found)
    return found


def download_file(url, dst_path):
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "gameRblx-builder/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = resp.read()
    with open(dst_path, "wb") as f:
        f.write(raw)
    return len(raw)


def submit_and_poll(client, ledger, tool_name, request_id, arguments, poll_interval=5, timeout_s=420):
    entry = ledger["jobs"].get(request_id)
    if entry and entry.get("job_id"):
        job_id = entry["job_id"]
        print(f"[Resume] {request_id} -> existing job_id={job_id} (status={entry.get('status')})")
    else:
        ledger["jobs"][request_id] = {
            "tool": tool_name,
            "request_id": request_id,
            "arguments": arguments,
            "status": "submitting",
            "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        save_ledger(ledger)

        res = client.call_tool(tool_name, arguments)
        data = parse_tool_result(res)
        is_err = res.get("isError", False)
        ledger["jobs"][request_id]["submit_response"] = data
        ledger["jobs"][request_id]["is_error"] = is_err

        if isinstance(data, dict):
            err_code = data.get("error_code") or data.get("code")
            if is_err or err_code == "insufficient_credits" or data.get("upgrade_url"):
                ledger["jobs"][request_id]["status"] = err_code or "error"
                save_ledger(ledger)
                return ledger["jobs"][request_id], data
            job_id = data.get("job_id") or data.get("id")
        else:
            ledger["jobs"][request_id]["status"] = "error"
            save_ledger(ledger)
            return ledger["jobs"][request_id], data

        if not job_id:
            ledger["jobs"][request_id]["status"] = "outcome_unknown"
            save_ledger(ledger)
            return ledger["jobs"][request_id], data

        ledger["jobs"][request_id]["job_id"] = job_id
        ledger["jobs"][request_id]["status"] = data.get("status", "queued")
        save_ledger(ledger)
        print(f"[Submit] {request_id} -> job_id={job_id} (status={ledger['jobs'][request_id]['status']})")

    # Poll generation_status until terminal
    t0 = time.time()
    last_status = None
    while True:
        st_res = client.call_tool("generation_status", {"job_id": job_id})
        st_data = parse_tool_result(st_res)
        status = st_data.get("status") if isinstance(st_data, dict) else "unknown"
        if status != last_status:
            print(f"  [Poll {int(time.time()-t0):3d}s] {request_id}: status={status}")
            last_status = status
        ledger["jobs"][request_id]["status"] = status
        ledger["jobs"][request_id]["last_poll"] = st_data
        save_ledger(ledger)

        if status in ("succeeded", "completed", "ready", "failed", "canceled", "cancelled", "outcome_unknown", "insufficient_credits"):
            return ledger["jobs"][request_id], st_data
        if isinstance(st_data, dict) and (st_data.get("error_code") == "insufficient_credits" or st_data.get("upgrade_url")):
            return ledger["jobs"][request_id], st_data
        if time.time() - t0 > timeout_s:
            print(f"  [Timeout] {request_id} still {status} after {timeout_s}s (job_id saved in ledger)")
            return ledger["jobs"][request_id], st_data
        time.sleep(poll_interval)


if __name__ == "__main__":
    print("Importable module: tools.forgegui.forge_pipeline")
