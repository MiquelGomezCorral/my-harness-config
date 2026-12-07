# LaTeX Formatting

### Images
```latex
\begin{figure}[H]
    \centering
    \includegraphics[width=0.5\linewidth]{images/example.png}
    \caption{Example caption.}
    \label{fig:example}
\end{figure}
```

### Tables
```latex
\begin{table}[H]
\centering
\caption{Example table.}
\label{tab:example}
\renewcommand{\arraystretch}{1.2}
\begin{tabular}{@{}lrr@{}}
\toprule
\textbf{Column A} & \textbf{Column B} & \textbf{Column C} \\ \midrule
Value 1           & 100               & 200               \\
Value 2           & 300               & 400               \\ \bottomrule
\end{tabular}
\end{table}
```

### Plots
Use `pgfplots` with `groupplot` for multi-panel figures. Ensure proper labels, legends, and captions.

### Bibliography
Use `@online` for web references, `@article` for papers, `@book` for books. Keep consistent formatting.

```latex
@online{example,
    author       = {{Author}},
    title        = {Title},
    year         = {2026},
    url          = {https://example.com},
    urldate      = {2026-01-01}
}
```

### Marked-changes PDF
After a large edit pass, give the reader a PDF with the changes marked: removed text red and struck
out, added text blue and underlined. Keep a copy of the `.tex` from before the pass as the base.

```sh
latexdiff --type=UNDERLINE --math-markup=whole --graphics-markup=none \
  --config "PICTUREENV=(?:picture|DIFnomarkup|tikzpicture|lstlisting|tabular|tabularx|table|figure|longtable)[\w\d*@]*" \
  old.tex new.tex > diff.tex
```

- Build `diff.tex` with the document's own build command in a scratch copy of its folder (class,
  images, bibliography), never in the source folder.
- Tables, figures, TikZ pictures and listings stay unmarked on purpose: marks inside them break the
  build. Say so next to the link.
- Project macros that must stay whole go in `--exclude-safecmd=<name,name>`.
- A moved section shows as removed in one place and added in the other.
- To show only later edits, diff against a copy saved after the pass instead of the first base.
