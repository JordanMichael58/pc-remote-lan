@echo off
rem PC Remote, LAN version: the phone must be on the same Wi-Fi/home network as this PC (no Tailscale needed).
rem Opens its own "PC Remote (LAN)" window and the dashboard on http://127.0.0.1:4971. Ctrl+C there, or closing it, stops it.
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" for /f "delims=" %%p in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "PY=%%p"
if not exist "%PY%" set "PY=python"
start "PC Remote (LAN)" "%PY%" pc_remote.py %*
