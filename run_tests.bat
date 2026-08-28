@echo off
title NetSage AI - Automated Unit Tests
echo ======================================================================
echo           NETSAGE AI - ONE-CLICK UNIT TEST RUNNER
echo ======================================================================
echo.

python -m unittest test_netsage.py -v

echo.
echo ======================================================================
echo All tests finished.
echo ======================================================================
pause
