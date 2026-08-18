@echo off
rem 숫자 인식 프로그램 - 웹 버전 실행기
rem 이 파일을 더블클릭하면 서버가 실행되고 잠시 후 브라우저가 자동으로 열립니다.
rem 서버를 끄려면 이 창을 닫으세요.

cd /d "%~dp0"

where python >nul 2>nul
if not %errorlevel%==0 (
    echo Python이 설치되어 있지 않거나 PATH에 등록되어 있지 않습니다.
    echo https://www.python.org 에서 Python을 설치한 뒤 다시 실행해 주세요.
    pause
    exit /b 1
)

python -c "import flask" >nul 2>nul
if not %errorlevel%==0 (
    echo 필요한 패키지를 설치합니다 (최초 1회만 실행됩니다)...
    python -m pip install -r requirements.txt
    if not %errorlevel%==0 (
        echo 패키지 설치에 실패했습니다.
        pause
        exit /b 1
    )
)

start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:5000/"
python app.py
pause
