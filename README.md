# UTBP Project — 2D Heat Diffusion

A complete assignment implementation with a Python finite-difference solver, four required experiments, automated tests, a bilingual browser application, generated plots/CSV files, and a PDF report.

**Web application (after GitHub Pages is enabled):** https://abdolmalekgh.github.io/UTBP-Project/  
**Persian documentation:** [README.fa.md](README.fa.md)

## Numerical model

The temperature field uses the explicit five-point finite-difference stencil:

```
T[i,j]_(n+1) = T[i,j]_n + λ * (
 T[i-1,j]_n + T[i+1,j]_n + T[i,j-1]_n + T[i,j+1]_n - 4*T[i,j]_n
)
```

| Setting | Required baseline |
|---|---:|
| Grid | 50 × 50 |
| Initial temperature | 20 °C |
| Central hot square | 5 × 5 at 100 °C |
| Zero-based hot-square indices | rows 23–27, columns 23–27 |
| Fixed boundary | 20 °C |
| Diffusion parameter | λ = 0.20 |
| Minimum run length | 500 steps |

For this explicit 2D scheme with equal spacing, the stable range used by the program is 0 < λ ≤ 0.25. Each update reads the previous grid and writes to a separate array. Boundary cells are fixed at 20 °C after every step.

## Python

Python 3.10+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/main.py
python -m unittest discover -s tests -v
```

The default command runs the four experiments for 500 steps and creates PNG plots and CSV summaries in `results/`. Use `python src/main.py --help` to see the command-line options.

## Browser application

Open `web/index.html` in a modern browser, or use the Pages URL above once published. The browser version implements the same stencil in JavaScript. It needs no terminal, Python installation, server, API key or external JavaScript library.

Features include Persian/English language switching, RTL layout, adjustable grid/λ/hot-square/step settings, single-step and playback controls, heatmap and metrics, the four assignment experiments, and PNG/CSV downloads.

## Required experiments

1. **Time:** inspect the field at steps 1, 100, 300 and 500.
2. **λ:** compare 0.05, 0.10, 0.20 and 0.24.
3. **Hot-region size:** compare 3×3, 5×5 and 9×9.
4. **Grid size:** compare 30×30 and 50×50, including run time.

GitHub Actions runs the tests, regenerates all four result images/CSV files and builds the Persian PDF report.

## Layout

```text
UTBP-Project/
├── .github/workflows/       # Pages deployment and build/test workflows
├── docs/WEB_APP.md
├── report/                  # Markdown, HTML source and generated PDF report
├── results/                 # Four PNG figures and CSV data
├── src/main.py
├── tests/test_simulation.py
├── web/                     # HTML, CSS and JavaScript browser app
├── README.md
└── README.fa.md
```

## Publish with GitHub Pages

In the repository, open **Settings → Pages → Build and deployment**, choose **GitHub Actions** as the source, and save. The included workflow deploys the `web/` directory whenever it changes on `main`. GitHub Pages is static hosting, so calculations are performed in JavaScript in the browser rather than by running Python on the Pages server.

## License

MIT — see [LICENSE](LICENSE).
