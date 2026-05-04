import subprocess, os, sys, time, signal

os.environ["PATH"] = "/root/.local/bin:/usr/local/lib/hermes-agent/venv/bin:" + os.environ.get("PATH", "")

existing = subprocess.run(["pgrep", "-f", "hermes gateway"], capture_output=True, text=True)
if existing.stdout.strip():
    for pid in existing.stdout.strip().split("\n"):
        try:
            os.kill(int(pid), signal.SIGTERM)
            print(f"Killed existing gateway PID: {pid}")
        except:
            pass
    time.sleep(2)

proc = subprocess.Popen(
    ["nohup", "hermes", "gateway", "run"],
    stdout=open("/root/.hermes/logs/gw_foreground.log", "w"),
    stderr=subprocess.STDOUT,
    start_new_session=True,
    cwd="/root/.hermes"
)
print("Gateway PID:", proc.pid)

time.sleep(5)

for _ in range(10):
    try:
        with open("/root/.hermes/logs/gw_foreground.log") as f:
            log = f.read()
        if "Feishu" in log or "feishu" in log or "connected" in log.lower():
            print("Gateway started, Feishu connected!")
            break
    except:
        pass
    time.sleep(2)
else:
    print("Gateway started (check logs for connection status)")
