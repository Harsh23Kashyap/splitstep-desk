# Source and reading ledger

Accessed 8 December 2026. Private identity/contact acquisitions and full downloaded papers are excluded from the public derivative.

| Source | Version and actual coverage | Boundary |
| --- | --- | --- |
| [Publisher landing page](https://openaccess.thecvf.com/content/WACV2026/html/Thamizharasan_Mean-Shift_Distillation_for_Diffusion_Mode_Seeking_WACV_2026_paper.html) | WACV 2026, pp. 6537–6546; full page read | Final publisher author order used; selected paper is not claimed to be the author's latest work |
| [Main paper](https://openaccess.thecvf.com/content/WACV2026/papers/Thamizharasan_Mean-Shift_Distillation_for_Diffusion_Mode_Seeking_WACV_2026_paper.pdf) | All 10 pages / 640 extracted lines through EOF; all rendered pages inspected; equations 1–16, five figures and four tables | SHA256 2be79ab7e9c0ecf6ff9cce192c3d6135e8028d742da7f251c0c62765c3b6db6d; not redistributed |
| [Supplement](https://openaccess.thecvf.com/content/WACV2026/supplemental/Thamizharasan_Mean-Shift_Distillation_for_WACV_2026_supplemental.pdf) | All four pages / 202 extracted lines through EOF; all rendered pages inspected; A–F, derivation, prompts, licenses and four figures, including two algorithms | SHA256 eec7583d9cb0808eafb0f738b696b418011bdc6181cced661918bc1f5c29cdcb; literal LaTeX in parts of the supplied derivation retained as rendered |
| [Project page](https://vikastmz.github.io/MSD/) | Full extracted page read, including toy explanation and linked repository | Videos were not watched and animated media were not treated as execution evidence |
| [Repository](https://github.com/vikasTmz/MSD_WACV26/tree/e32939d7e08969708d348625709a581cb0807a9c) | Commit e32939d7e08969708d348625709a581cb0807a9c; complete nontruncated tree has one blob, README.md, 764 bytes; entire README read | No implementation, dataset, environment or license file. No upstream code was available or executed. The README badge text differs from its actual arXiv target; publisher links control paper identity |

The eight final-paper authors are Vikas Thamizharasan, Nikitas Chatzis, Iliyan Georgiev, Matthew Fisher, Evangelos Kalogerakis, Difan Liu, Nanxuan Zhao and Michal Lukáč. Older project/homepage order is not substituted for the publisher's order. No arXiv PDF was acquired or asserted identical to the final version.

The paper derives a mean-shift proxy through a Gaussian-product expectation. Alignment with the original density is a limiting bandwidth statement. Equations 14–15 provide the kernel contraction and sequential split motivating this companion. High-dimensional experiments add guidance and inversion/noise-scaling heuristics; integration error is acknowledged explicitly. This study defines h = −Δt > 0 and contraction exp(−h/λ²), rather than conflating every score/noise/kernel notation in the paper.

Reported paper results remain distinct from our measurements: Table 4 gives MSD FID 114.12 versus SDS 198.90, VSD 130.22 (printed “VDS” in that table) and SDI 166.16, using DDIM samples as the reference set. Toy results include low recall despite high precision; Table 3 reports higher efficiency for SDI than MSD in its listed cases. Text-to-3D comparisons are qualitative. None of these benchmarks was reproduced here.

The public companion uses original code and authored Gaussian configurations. It tests autonomous affine flows with exact density and kernel substeps, a favorable simplification that isolates splitting error. Symmetric splitting and closed-form Gaussian products are established numerical analysis. No new integrator, general theorem, trained model behavior or image-quality improvement is claimed.

The supplement lists Apache 2.0, MIT and CC BY-NC-SA 4.0 licenses for third-party assets. Those notices do not license absent authors' code. No such assets are bundled or executed; see NOTICE.md for the public derivative's attribution boundary.
