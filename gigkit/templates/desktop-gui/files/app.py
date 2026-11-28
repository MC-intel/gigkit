"""The window: choose a file, run script.py on it and read the result.

Start it with: python3 app.py
Logic belongs in runner.py; this file only connects it to the widgets.
"""

import sys

import runner

TITLE = "Run script"
POLL_MS = 100


class App:
    def __init__(self, root, tk, filedialog):
        self.root, self.tk, self.filedialog = root, tk, filedialog
        self.job = None
        self.path = tk.StringVar()
        self.status = tk.StringVar(value="Choose a file, then press Run.")

        root.title(TITLE)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        tk.Entry(root, textvariable=self.path, width=60).grid(
            row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=8)
        tk.Button(root, text="Browse...", command=self.browse).grid(
            row=0, column=2, sticky="ew", padx=8)
        self.run_button = tk.Button(root, text="Run", command=self.run)
        self.run_button.grid(row=1, column=1, sticky="e", padx=8)
        self.stop_button = tk.Button(root, text="Stop", command=self.stop,
                                     state="disabled")
        self.stop_button.grid(row=1, column=2, sticky="ew", padx=8)
        tk.Label(root, textvariable=self.status, anchor="w").grid(
            row=1, column=0, sticky="ew", padx=8)
        self.result = tk.Text(root, height=16, wrap="word", state="disabled")
        self.result.grid(row=2, column=0, columnspan=3, sticky="nsew",
                         padx=8, pady=8)
        scrollbar = tk.Scrollbar(root, command=self.result.yview)
        scrollbar.grid(row=2, column=3, sticky="ns", pady=8)
        self.result.configure(yscrollcommand=scrollbar.set)

        root.protocol("WM_DELETE_WINDOW", self.close)

    def browse(self):
        chosen = self.filedialog.askopenfilename()
        if chosen:  # empty when the user cancels
            self.path.set(chosen)

    def run(self):
        if self.job:
            return
        self.show("")
        try:
            self.job = runner.Job(runner.build_command(self.path.get()))
        except (ValueError, OSError) as exc:
            self.status.set(str(exc))
            return
        self.status.set("Running...")
        self.run_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.root.after(POLL_MS, self.poll)

    def poll(self):
        # tkinter must only be used from this thread, so check instead of calling back.
        if not self.job.done():
            self.root.after(POLL_MS, self.poll)
            return
        self.show(self.job.output)
        self.status.set(self.job.status())
        self.job = None
        self.run_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

    def stop(self):
        if self.job:
            self.job.stop()

    def close(self):
        self.stop()
        self.root.destroy()

    def show(self, text):
        self.result.configure(state="normal")
        self.result.delete("1.0", "end")
        self.result.insert("1.0", text)
        self.result.configure(state="disabled")


def main():
    try:
        import tkinter
        from tkinter import filedialog
    except ImportError:
        print("error: tkinter is not installed (see README.md)", file=sys.stderr)
        return 1
    try:
        root = tkinter.Tk()
    except tkinter.TclError as exc:
        print(f"error: cannot open a window: {exc}", file=sys.stderr)
        return 1
    App(root, tkinter, filedialog)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
