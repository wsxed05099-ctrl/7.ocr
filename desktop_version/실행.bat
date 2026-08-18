@echo off
rem 숫자 인식 프로그램 실행기
rem 이 파일을 더블클릭하면 콘솔 창 없이 프로그램이 실행됩니다.

cd /d "%~dp0"

where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw digit_recognizer.pyw
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        start "" python digit_recognizer.pyw
    ) else (
        echo Python이 설치되어 있지 않거나 PATH에 등록되어 있지 않습니다.
        echo https://www.python.org 에서 Python을 설치한 뒤 다시 실행해 주세요.
        pause
    )
)
