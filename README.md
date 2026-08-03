# Konachan Wallpaper Changer

A desktop application built with **Python** and **PySide6** that searches [Konachan](https://konachan.com) by tag, rating, and sort order, previews results in a masonry grid, and sets any image as your Windows desktop wallpaper - all wrapped in a modern translucent interface powered by the **Mica backdrop effect** via `winmica`.

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Features

- **Tag search** against the Konachan post API, with animated posts excluded automatically
- **Sort order selection**:
  - `id_desc`
  - `id`
  - `score`
  - `score_asc`
  - `mpixels`
  - `mpixels_asc`
  - `landscape`
  - `portrait`
  - `random`
  - `vote`
- **Rating filter**:
  - `safe`
  - `questionable`
  - `explicit`
- **Adjustable result limit** (1–100 images per search)
- **Async, non-blocking network requests** via `QNetworkAccessManager`
- **3-column masonry-style thumbnail grid** for previewing results
- **One-click wallpaper setting** - click a thumbnail to download the full-resolution image and apply it as your desktop background
- **Windows Mica transparency effect** for a native, modern look
- **Custom application icon** support
- **Optional Qt stylesheet (`.qss`) customization**

---

## Screenshots

![Wallpaper Changer Screenshot](screenshot.png)

---

## Requirements

- Python 3.12+
- Windows 11  
  - Required for setting wallpapers via `win32gui`/`win32con`
  - Required for the Mica effect
  - The UI can still run on other platforms without wallpaper-setting or Mica support

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/pyside6-konachan-wallpaper.git
cd pyside6-konachan-wallpaper
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install PySide6 pywin32 winmica
```

---

## Usage

Run the application:

```bash
python main.py
```

### Steps

1. Enter a **tag** to search for.
2. Choose a sort **order** and **rating**.
3. Set the result **limit**.
4. Click **Load Wallpapers** to fetch previews.
5. Click any thumbnail to download the full image and set it as your desktop wallpaper.

Downloaded wallpapers are saved to:

```text
%USERPROFILE%\Pictures\KonachanWallpapers\konachan.jpg
```

Each new wallpaper overwrites the previous file at that location.

---

## Custom Styling

The application supports Qt Style Sheets (`.qss`) for custom theming.

Edit `style.qss` in the project root to change the appearance. The stylesheet is loaded automatically on startup.

Example:

```css
QPushButton {
    padding: 10px;
    font-size: 16px;
}

QLabel {
    font-size: 14px;
}
```

---

## Mica Support

The application applies the Windows Mica material effect through:

```python
EnableMica(hwnd, BackdropType.MICA)
```

- Mica is enabled automatically when supported by the current Windows version.
- If Mica is unavailable, the application falls back gracefully and runs normally without it.

---

## Notes

- All Konachan requests use a browser-like `User-Agent` and `Referer` header, since the API/CDN may reject requests without them.
- Posts without a `preview_url` are skipped when building the thumbnail grid.
- Fetching previews and downloading full-resolution images are separate steps:
  - Previews are loaded first for the grid.
  - Only the image you click is downloaded at full resolution.
- Errors such as:
  - network failures
  - empty results
  - JSON parsing issues
  - missing images

  are displayed in the status label instead of causing uncaught exceptions.
- Konachan hosts anime/manga-style artwork, some of which may be rated `questionable` or `explicit`. Choose the rating filter appropriate for your use case.
- This project is primarily intended as a learning example/template for building modern desktop applications with PySide6.

---

## License

This project is licensed under the [MIT License](LICENSE).

Feel free to use, modify, and redistribute it.