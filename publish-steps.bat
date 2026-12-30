@echo off
cd /d "%~dp0"
if not exist .git git init -b main
git config user.name "adnanafridikhan"
git config user.email "10775261+adnanafridikhan@users.noreply.github.com"
git add -A
git status --short
git commit -m "ANPR plate reader: small pre-trained detector and OCR on CPU, web page, CLI, tests"
git remote remove origin 2>nul
git remote add origin https://adnanafridikhan@github.com/adnanafridikhan/anpr-plate-reader.git
git branch -M main
echo.
echo If a GitHub sign-in window opens, sign in as adnanafridikhan (adnanafridi16@gmail.com).
git push -u origin main
git log -1 --format="author: %%an <%%ae>"
echo === finished ===
