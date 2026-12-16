# What's new in slate

slate shows the sections below when an update is available and once after it is installed (slate/update.py). Each version
gets a `## X.Y.Z (date)` section, newest first, written for the people who use slate. Changes that are not released yet go
under `## Unreleased`; the version bump renames it.

## Unreleased

## 0.3.4 (2026-12-16)

- slate no longer freezes when a glycan string with an unpaired closing parenthesis, such as `"Gal(b1-3)GalNAc)"`, comes on screen in a file or a table.

## 0.3.3 (2026-12-09)

- Glycans show in SNFG even without glycowork: slate sets them in Pyranova SNFG, a color font of SNFG symbols, after each glycan string, in the table view, and in the hover.
- Suggestions while you type a glycan show each monosaccharide's SNFG symbol.
- Search by motif shows each matching glycan in SNFG symbols under its line, alternative linkages such as `b1-3/4` and `a2-3/6` as labeled bonds too.
- Glycans set in SNFG symbols show modifications such as `6S` and `9Ac` as bold labels over their symbol, as GlycoDraw draws them, and linkages typed with α or β as bonds.
- Glycan drawings show again with glycowork 1.12: its stickers were SVGs that browsers refuse, which left the editor, hovers, tables, figure tips, and the console without drawings.

## 0.3.2 (2026-11-29)

- Every save reaches the disk before slate reports it done, so a crash or hard reset right after saving leaves your file as you saved it, along with its local history.
- Your session (open tabs, folders, and settings) survives a hard reset: slate keeps a backup of it and restores from it when needed.
- Open tabs give memory back sooner after files are rewritten outside slate, for steadier sessions that run for days.
- Diff views (Compare with saved, Local history, and extensions' previews) give all their memory back when closed. Each one used to keep about a megabyte, so a long day of reviewing diffs ended with the window going blank and reloading itself.
- Point at a dot of a box, strip, or violin plot from viscose 0.2 to read its group, its value, and the sample it is, from the plot's `names`; with swarms and plots laid across the page too. The table panel's box plot answers the same way: point at a sample to read its name, group, and value.

## 0.3.1 (2026-11-06)

- slate stays steady through days of work with many tabs open. Files changed outside slate (by Claude or git) and Ctrl+hovering names from libraries used to pile up in memory until the window went blank and reloaded itself.
- Go to definition into libraries such as pandas and numpy answers sooner, and no longer takes 5-20 seconds now and then.
- The setting for glycan drawings now says that it covers tables too.

## 0.3.0 (2026-11-03)

Plots that know their glycans, drawn with viscose. The features below that name viscose need viscose 0.1.2 and the glycowork that draws with it; without them, slate works as it did.

- Point at a dot on a viscose figure in the console to read its values. On glycowork's volcano plots, a dot also shows its glycan as a sticker, and clicking it opens that glycan's row in the table. Clicking a row in the table lights up its dot on the plot.
- ▦ Cluster in the table view, where the project's Python has viscose, draws a clustered heatmap of each glycan's z-scores across the samples, in the console, as code you can change. Point at a cell to see its glycan as a sticker, its sample, and its value; click it to open that glycan's row; a selected row lights up across the heatmap. Any viscose heatmap in the console answers the same way, glycowork's `get_heatmap` among them.
- Clicking a table row shows a box plot per sample group, with every sample as a point, in place of the bars. Right-click it to copy it for a slide.
- A small chip in the corner of a viscose figure in the console opens the four palettes, and picking one redraws the figure in place, without running its code again.
- A Figure palette in the settings picks Lumen, Couture, Poster, or Aura for new viscose figures, glycowork's plots among them, without restarting the console.
- Right-click a viscose figure or an annotated glycowork plot in the console to save it as PDF, SVG, or PNG. Saving a figure from ▶ Analyze suggests the table's name and folder, and the "Saved" line in the console opens the folder when clicked.
- viscose figures in the console are vector images: sharper on high-DPI screens, and up to ten times faster to appear. Very large ones stay PNG. They are cut out as stickers, like matplotlib's.
- Hints and docstrings for viscose while typing, including `fig` and `ax` methods such as `ax.scatter(`.
- Hints no longer stall for up to half a second every 10 seconds when a project holds many data files, and a deleted module stops giving hints.
- `f().g(` no longer shows the hint of a function named `g` in the same file.
- Clicking an error in the status bar goes to that error, and F8 and Shift+F8 stay in the file, where they could jump to a style finding in another tab.
- Opening a file from a project whose style checker is a plain script no longer stops style checks for the other tabs. viscose's checker now works with slate, so viscose's files get their squiggles.

## 0.2.2 (2026-10-31)

- A GlycoDraw drawing shown in the console is a die-cut sticker on the dark background, instead of sitting on a white box.
- Markdown in the console draws the glycans written in its text as stickers, so `Markdown(f'{glycan} binds')` is enough; a drawing from `as_markdown()` becomes a sticker too, and glycans in `code` stay text.
- Plots in the console are cut out as stickers as well: rounded corners and a soft shadow.
- Point at a motif's name in a glycan's hover card, or in the table view's card, and the motif lights up in the drawing.
- Right-click any glycan drawing (in a hover, the table view, or next to a glycan in your code) to copy it as a sharp image for a slide.
- ▶ Analyze in the table view: glycowork's differential expression, its volcano plot and the top results in the console, in one click, as code you can change and run again.
- A pandas DataFrame in the console shows as a table, with its glycans drawn.
- glycowork's volcano plots and networks with SNFG drawings show sharp in the console, where they came out blank.
- slate starts its page without asking DNS for the computer's own name, which on some Macs kept the window blank; a page that does not load is now tried again up to three times.

## 0.2.1 (2026-10-31)

- Many open tabs no longer slow slate down: the tabs it restores are read the first time you look at them, so 29 tabs start as fast as one, with about 70 MB less memory and no 6 s of checking every file in the background.
- Ctrl+S saves every changed tab, as in PyCharm, not only the one in front.
- slate no longer opens to a blank window when it is reopened right after closing, while the old window is still shutting down (or anything else holds its port); and if the page ever fails to start, slate loads it again by itself.
- The full glycan drawing with linkages, in the hover and in the table view's row panel, is a die-cut sticker like the small one, instead of sitting on a white box.
- Ctrl+P's recent files no longer show their folder's name twice (glycowork\glycowork\glycowork\motif).
- The status bar names a tab's language as CSV, TSV, JSON or Markdown, rather than "plaintext".
- Escape closes a right-click menu, and the tab or file it belongs to is outlined while it is open.

## 0.2.0 (2026-10-27)

- slate now runs on Linux too, in a window made of GTK and WebKitGTK; README.md says what to install first. `python -m slate --install` adds it to the desktop's app menu and to a .py file's Open With.

## 0.1.6 (2026-10-26)

- slate no longer turns blank for good after a while with big files open (it happened most with change files being written while the Changes view was open): every answer from slate's Python side stayed in the window's memory until it ran out. Should the window's page ever crash again, it reloads by itself with your tabs.
- Moving the mouse into the editor no longer blanks it for a moment in a large window on a high-DPI screen: slate now gives the graphics card enough memory for the whole editor, and makes up for it elsewhere, so it uses slightly less memory than before.
- Settings (Ctrl+Alt+S) now lists all of slate's keys, with a Mac's keys on a Mac; the empty editor points there.
- Shift+Alt+L (show the current file in the tree) now also works when the tree or the console has the focus, not only the editor.
- The fold arrows in the gutter and the divider between sidebar and editor show only when the mouse rests there (or drags the divider), not when it passes over them.

## 0.1.5 (2026-10-24)

- slate's window shows slate's icon on the Windows taskbar instead of Python's, and a slate pinned to the taskbar is the slate that is running.
- .py files that open in slate show slate's own file icon in Explorer.
- Local history, as in PyCharm: every save keeps the version it replaced, including edits by git or Claude that you then saved over. Right-click a tab and choose Local history… to compare any of them with the text now and restore it.
- Compare with saved, in a tab's menu: its unsaved changes against the file on disk, with Revert to saved.
- Ctrl+Shift+Backspace goes to where you last changed something, and further back on each press, as in PyCharm.
- `TODO` and `FIXME` comments stand out in PyCharm's yellow-green.
- Ctrl+P lists recently closed files after the open tabs before you type.
- Menus group their items, diffs use calmer colours, and buttons show where the keyboard focus is.
- Style checks of large files are up to a third faster (CandyCrunch's prediction.py: 0.66 s → 0.43 s), and squiggles start 0.3 s after you stop typing instead of 0.4 s, as in PyCharm.
- Find in files is 20-50% faster for plain text: a search of glycowork and CandyCrunch that finds nothing takes 0.16 s instead of 0.29 s.
- slate starts about 50 ms sooner, and hands a double-clicked file to an open slate about 50 ms sooner.
- The session comes back faster at startup: the saved tabs are read while the window is still setting up (about 0.4 s sooner for eight tabs).
- Diff views (such as the Changes extension's) no longer have Python parse both files three times each in the background.
- The table view keeps the glycan column to about a third of the width, so the sample columns stay in view next to an open row.
- A minimised slate no longer checks its open files for outside changes every 2 seconds; it checks once when it is shown again.

## 0.1.4 (2026-10-24)

- Suggestions while you type a glycan in a string or a table cell: after `Gal(` the linkages Gal takes, after `Gal(b1-4)` the monosaccharides that follow it, and the monosaccharides that start a glycan or a branch, each with how often glycowork's glycans have it there, most common first.
- GlyTouCan IDs such as `G00031MO` get the drawing of their glycan, in scripts and tables, and a hover with the glycan and its card (glycowork 1.11.0 knows 189,228 IDs).
- ⊞ Table in the status bar shows a .csv, .tsv or .txt file as a table: aligned columns under a fixed header, glycans drawn, sorting by any column, a filter box, and a click on a row shows its glycan with the row's values as bars per sample group. Hovering a glycan in an abundance table shows its row's values as small bars too.
- Hovering a PMID or DOI shows the paper's title, authors, journal and year, with links to PubMed and doi.org; file names with a PMID (glycowork's datasets) show it in their tooltip. Only the identifier is sent, when you hover; it can be turned off in Settings.
- Ctrl+F (and Ctrl+H, replace) finds in the file in front wherever you are, e.g. in the folder tree or the console, where it used to do nothing or open a find box too small to see that then took your typing. It also no longer stops working for the rest of the session after an extension's diff view was closed.

## 0.1.3 (2026-10-24)

- Tabs wrap onto two rows at most; with more, both rows scroll sideways (the mouse wheel scrolls them too), as in PyCharm.
- The drawings next to glycans are GlycoDraw's die-cut stickers instead of drawings on a grey box (glycowork 1.10.1 or newer; older versions keep the box).
- Glycans on screen are drawn in about half the time: the larger drawing with linkages is made when you first hover over a glycan.
- The console shows Markdown as Jupyter does, glycans in the text included: `Markdown(f'binds {GlycoDraw(g).as_markdown()}')` from `IPython.display` (glycowork 1.11.1). `display()` shows several things from one cell, as in Jupyter.

## 0.1.2 (2026-10-24)

- Updates install a tested release: a new version is released only after slate passed its tests on Windows and macOS, so an update never brings work in progress.
- What changed: clicking "slate X is available" shows these notes before installing, and the first start after an update offers them once in the status bar.
- Glycans in tables: glycan cells in .csv, .tsv and .txt files get their SNFG drawing, coloured residues and hover card, as glycan strings in scripts do. Quoted cells may hold commas, and tables are never checked.
- glycowork, CandyCrunch, glycorender or glycontact installed with pip while slate is open now get hints and Ctrl+click within seconds, without restarting slate.

## 0.1.1 (2026-10-23)

- Back and forward: Ctrl+Alt+Left/Right (or Alt+Left/Right, or the mouse's side buttons) return to where you jumped from, as in PyCharm.
- File structure: Ctrl+F12 lists the file's classes and functions to jump to.
- Right-click a tab to close the others, the ones to its right or all unchanged ones, to copy its path, or to show it in the tree or Explorer.
- Right-click a file or folder in the tree to rename it (its open tabs follow) or to delete it to the Recycle Bin.
- Hints and Ctrl+click also reach pip-installed glycorender and glycontact, besides glycowork and CandyCrunch.
- Glycan drawings: prose in docstrings and f-strings are no longer drawn as glycans.
- The glycan hover card stays in view below the drawing.
- Faster: function hints after a pause (about 20 ms instead of up to half a second), less CPU while idle, and less memory after checking big files.
- The README has screenshots.

## 0.1.0 (2026-10-23)

The first version shared with the group.

- Glycans in the code: IUPAC-condensed strings get their SNFG drawing next to them, a hover card with mass, composition and motifs, warnings for glycans glycowork cannot read, and a motif search across the open folders.
- Signature hints and docstrings for the open projects and for glycowork and CandyCrunch; Ctrl+click goes to definitions in a few milliseconds.
- glycowork's style checks underlined as you type, with every file compiled for syntax errors.
- A Python console with figures, `# %%` cells, Ctrl+Enter and Shift+Enter to run code, and F5 to run the file.
- PyCharm's Darcula colours and JetBrains Mono, tabs from any number of projects, Ctrl+P and Ctrl+Shift+F across them.
- A settings panel (Ctrl+Alt+S) with a Python per project, and a daily check for updates.
- Installs as an app on Windows and macOS, opens .py files by double-click, and keeps to one window.
