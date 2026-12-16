@echo off
setlocal
cd /d "C:\Users\The Mask Power\Documents\Nueva carpeta (2)\signal-coherence-filter\weekly-benchmark-scripts"
if not exist "weekly_logs" mkdir "weekly_logs"

for /f %%I in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm"') do set "stamp=%%I"
if not defined stamp set "stamp=manual_run"
set "logfile=weekly_logs\synthetic_%stamp%.txt"

python -c "import sys; sys.path.insert(0, '..'); import benchmark_synthetic_weekly; benchmark_synthetic_weekly.run_weekly_synthetic_benchmark()" > "%logfile%" 2>&1
type "%logfile%"
pause
endlocal