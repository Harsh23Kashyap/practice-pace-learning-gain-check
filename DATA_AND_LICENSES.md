# Data and licenses

| Item | Source | Version | License | How it is used here |
|---|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | this repository | as committed | MIT (LICENSE) | analysis, checks and site |
| Paper | https://arxiv.org/abs/2311.01934 | arXiv v1 | arXiv distribution license | read and cited; not redistributed |
| Released study data and code | https://github.com/hcmlab/does-difficulty-matter | da6fac3f7bde3f630ea386dd634e46acf707f30b | no license file | kept in private storage; not copied into this repository. The site and results/ hold only group-level statistics (cluster and time-group sizes, means, test statistics); no per-participant rows |
| Python dependencies | PyPI, pinned in environment/uv.lock | numpy 2.3.5, pandas 2.3.3, scipy 1.16.3, scikit-learn 1.7.2, kneed 0.8.5, pytest 8.4.2 | BSD-style for numpy, pandas, scipy, scikit-learn and kneed (from each package's metadata or license file); MIT for pytest | installed at setup, not shipped |
| Site build tools | npm | Vite 7, TypeScript 5.9 | MIT | dev dependencies, not shipped in website/dist/ |

To rerun, fetch the released data yourself (environment/README.md, step 3) and respect its terms: with no license file, reuse rights are not granted by the authors.
