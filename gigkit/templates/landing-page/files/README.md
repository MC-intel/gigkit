# Landing page

One responsive page in plain HTML and CSS. It has light and dark colours, works without
JavaScript and loads nothing from other websites.

## View it
Unzip the delivery and double-click `index.html`. This works on Windows, Mac and Linux.

## Change it
- Text: edit `index.html` in any plain text editor, including the title and the description.
- Colours: the names at the top of `styles.css` (once for light, once for dark).
- Pictures: put files in `assets/`, update `src`, `width`, `height` and the `alt` description.

## Contact form
The form works without a server: pressing "Send message" opens the visitor's own email program
with the message filled in. Change the address in `action="mailto:..."` in `index.html`.

Visitors without an email program set up cannot send this way. To receive messages directly,
sign up with a form service and replace the `action` with the `https://` address it gives you,
then remove `enctype="text/plain"`.

## Publish it
Upload `index.html`, `styles.css` and the `assets` folder to your web host, keeping the same
layout. `README.md` and `tests` do not need to be uploaded.

## Check it (optional)
Needs Python 3.10 or newer from https://www.python.org/downloads/. In a terminal in this folder:

Windows: `py -m unittest discover -s tests -v`

Mac and Linux: `python3 -m unittest discover -s tests -v`

The last line should say `OK`. It checks the page structure, that local links and files exist
and that nothing is loaded from elsewhere. It does not judge how the page looks.
