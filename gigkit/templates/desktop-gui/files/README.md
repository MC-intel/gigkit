# Desktop window for your script

A small window: choose a file, press Run and read the result. Stop ends a run early.

## What you need
Python 3.10 or newer with tkinter. Nothing else to install.

- Windows and Mac: the installer from https://www.python.org/downloads/ includes tkinter.
  With Homebrew Python on a Mac, run `brew install python-tk`.
- Linux (Debian, Ubuntu): `sudo apt install python3-tk`. Other systems have a similar package.

Unzip the delivery, then open a terminal in the folder that contains `app.py`.

## Start it
Windows: `py app.py`

Mac and Linux: `python3 app.py`

Try it with `sample/input.txt`.

## The files
- `app.py`: the window.
- `runner.py`: runs the script and collects what it prints.
- `script.py`: the work itself. It also runs without the window:
  `python3 script.py sample/input.txt` (Windows: `py script.py sample\input.txt`).

## Check that it works
Windows: `py -m unittest discover -s tests -v`

Mac and Linux: `python3 -m unittest discover -s tests -v`

The last line should say `OK`. These checks do not open a window.
