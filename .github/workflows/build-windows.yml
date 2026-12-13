name: Build Windows portable EXE

on:
  workflow_dispatch:

jobs:
  build:
    runs-on: windows-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install pyinstaller yt-dlp imageio-ffmpeg customtkinter

      - name: Locate FFmpeg
        id: ffmpeg
        shell: pwsh
        run: |
          $ffmpeg = python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"
          "path=$ffmpeg" >> $env:GITHUB_OUTPUT

      - name: Build portable EXE
        shell: pwsh
        run: |
          pyinstaller --noconfirm --clean --onefile --windowed --name MeuDownloader --collect-all yt_dlp --collect-all customtkinter --add-binary "${{ steps.ffmpeg.outputs.path }};." app.py- name: Upload EXE
           uses: actions/upload-artifact@v4
          with:           
          name: MeuDownloader-Windows-x64
          path: dist/MeuDownloader.exe
          if-no-files-found: error
