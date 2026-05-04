import subprocess, os

PROJECT_DIR = '/mnt/d/桌面/FinalWork-Trae/hermes-arxiv-agent'

def run_monitor(command):
    os.chdir(PROJECT_DIR)
    r = subprocess.run(['python3', 'monitor.py', command], capture_output=True, text=True, timeout=120)
    return r.stdout + r.stderr
