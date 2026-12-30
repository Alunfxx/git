@echo off
rem ==========================================================
rem  GitHub network fix - run manually when you need it.
rem  It checks the current GitHub IP in hosts and, if it is
rem  unreachable, switches to a reachable GitHub IP and flushes DNS.
rem  A UAC prompt will appear - click Yes.
rem ==========================================================
title GitHub network fix

powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -Verb RunAs -Wait -FilePath 'C:\Users\Alen\AppData\Local\Programs\Python\Python313\python.exe' -ArgumentList '\"C:\Users\Alen\Desktop\git\.git-tools\github_hosts_guard.py\"'"

echo.
echo Done. If no error was shown, GitHub should be reachable now.
echo.
echo Recent log:
type "C:\Users\Alen\Desktop\git\.git-tools\github_hosts_guard.log" 2>nul
echo.
echo Press any key to close.
pause >nul
exit /b 0
