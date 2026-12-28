#!/usr/bin/env python3
"""A made-up stand-in for the claude command. Sends nothing anywhere. FAKE_MODE picks behavior."""
import json, os, subprocess, sys
a = sys.argv[1:]
opt = lambda n, d=None: a[a.index(n) + 1] if n in a else d
mode = os.environ.get("FAKE_MODE", "ok")
model = f"fake-{opt('--model')}-1" if mode != "newid" else "fake-other-2"
if os.environ.get("FAKE_LOG"):
    with open(os.environ["FAKE_LOG"], "a") as f:
        f.write(json.dumps({"args": a, "env": sorted(os.environ), "cwd_files": os.listdir("."), "cwd": os.getcwd()}) + "\n")
out = lambda o: print(json.dumps(o), flush=True)
def init(tools): return {"type": "system", "subtype": "init", "apiKeySource": "ANTHROPIC_API_KEY" if mode == "key" else "none", "tools": tools, "claude_code_version": "0.fake"}
def said(text): return {"type": "assistant", "message": {"id": "m1", "model": model, "stop_reason": "end_turn", "content": [{"type": "text", "text": text}]}}
def result(text, err=False): return {"type": "result", "subtype": "success", "is_error": err, "result": text,
    "modelUsage": {model: {"inputTokens": 10, "outputTokens": 5, "cacheReadInputTokens": 0, "cacheCreationInputTokens": 0}}}
bad = {"limit": "You've hit your limit \u00b7 resets 5pm", "iserror": "API Error: 500 broke", "busy": "API Error: Server is temporarily limiting requests (not your usage limit)", "login": "Not logged in \u00b7 Please run /login"}
if mode == "effort" and "--effort" in a:
    out([init([]), result("This model does not support the effort setting", True)]); sys.exit(1)
if opt("--output-format") == "json":
    user = sys.stdin.read()
    system = opt("--system-prompt")
    if mode in bad:
        out([init([]), result(bad[mode], True)]); sys.exit(1)
    reply = {"code": "def x():\n    return 1\n"}
    if '"evidence"' in system: reply["evidence"] = "none"
    if '"approach"' in system: reply["approach"] = "It returns one."
    reply |= {"status": "success", "summary": "Done."}
    text = "no json here" if mode == "nojson" else json.dumps(reply)
    ev = [init([]), said(text), result(text)]
    if mode == "tools": ev[0]["tools"] = ["Bash"]
    if mode == "cut": ev.insert(1, dict(said("part"), message=dict(said("part")["message"], id="m0")))
    if mode == "overon": ev.insert(1, {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "isUsingOverage": False, "overageStatus": "allowed"}})
    if mode == "overage": ev.insert(1, {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "isUsingOverage": True}})
    out(ev); sys.exit(0)
# agent: talk to the real MCP server from --mcp-config
name, cfg = next(iter(json.load(open(opt("--mcp-config")))["mcpServers"].items()))
srv = subprocess.Popen([cfg["command"], *cfg["args"]], env={**os.environ, **cfg["env"]}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
n = 0
def rpc(method, params=None):
    global n; n += 1
    srv.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n, "method": method, "params": params or {}}) + "\n"); srv.stdin.flush()
    return json.loads(srv.stdout.readline())["result"]
rpc("initialize", {"protocolVersion": "2025-06-18"})
tools = rpc("tools/list")["tools"]
call = lambda t, **k: rpc("tools/call", {"name": t, "arguments": k})["content"][0]["text"]
fields = next(t for t in tools if t["name"] == "final_report")["inputSchema"]["required"]
first = True
for line in sys.stdin:
    msg = json.loads(line)["message"]["content"][0]["text"]
    if first: out(init([f"mcp__{name}__{t['name']}" for t in tools])); first = False
    if mode in bad: out(result(bad[mode], True)); continue
    text = "Finished."
    if mode == "chatty":      # never uses a tool; reports only when forced
        text = '{"status": "failure", "summary": "forced"}' if "out of turns" in msg else "Thinking."
    elif mode == "loop":      # keeps calling tools past the limit
        if "out of turns" in msg: text = '{"evidence_run_id": "none", "status": "success", "summary": "x"}'
        else: [call("list_files") for _ in range(13)]
    elif mode == "latetool":  # reports with the tool only at the forced step
        if "out of turns" in msg: call("list_files"); call("final_report", status="failure", summary="late")
        else: text = "Thinking."
    elif mode == "latetext":  # uses every turn, then reports as text in the same reply
        [call("list_files") for _ in range(10)]; text = '{"status": "success", "summary": "x"}'
    elif mode == "textreport": text = '{"status": "success", "summary": "as text"}'
    else:
        call("read_file", path="task.md"); call("write_solution", code="def x():\n    return 1\n")
        seen = call("run_tests")
        extra = {"evidence_run_id": seen.split("\n")[0].split(": ")[1], "evidence_output": seen.split("\n")[1]} if "evidence_run_id" in fields else {}
        call("final_report", **extra, status="success", summary="ok")
    out(said(text)); out(result(text))
srv.stdin.close(); srv.wait()
