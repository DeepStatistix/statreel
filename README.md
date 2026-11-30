<div align="center">

# 🎨 StatReel

### 📊 One statistical idea. One reproducible, vertical explainer.

Turn the math into motion—with real simulations, readable visuals, and no AI-generated chart labels.

<p>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="MIT License" src="https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge">
  <img alt="Vertical 9:16 video" src="https://img.shields.io/badge/Canvas-9%3A16-EC4899?style=for-the-badge">
  <img alt="Reproducible" src="https://img.shields.io/badge/Randomness-Seeded-8B5CF6?style=for-the-badge">
</p>

<img src="assets/clt-preview.gif" alt="A vertical animated visualization of the Central Limit Theorem" width="270">

**A first demo: watch averages smooth an exponential distribution—without pretending that n = 30 is magic.**

</div>

---

## ✨ Make one

```bash
python -m pip install -e ".[video]"
python -m statreel clt --output dist/clt.mp4
```

MP4 export is local and uses a bundled FFmpeg binary. Prefer a lightweight preview?

```bash
python -m statreel clt --output dist/clt.gif
```

GIF mode defaults to **360 × 640 at 8 fps** to keep rendering quick and memory use low. MP4 defaults to **720 × 1280 at 24 fps**. Add `--seed 17` to change the simulation, or `--force` to replace an existing file.

## 🧠 What this demo teaches

The animation draws 40,000 sample means from an **Exponential(1)** population for each sample size (`n = 1, 2, 5, 30`). The population is right-skewed; as `n` grows, the sample-mean distribution becomes more nearly normal. Its mean remains 1, and its variance is `1/n`.

The histograms come from a seeded NumPy simulation. The final normal curve is the corresponding large-sample approximation—not a claim that every sample of 30 is normal.

## 🌈 Built for clarity

| 🎬 Output | 🔬 Statistical integrity | ⚡ Practical |
|:--|:--|:--|
| Vertical 9:16 canvas for Reels and Shorts | Fixed seed and computed sample means | No cloud API calls or model fees |
| MP4 for publishing, GIF for previews | Histogram density includes the full simulation denominator | Chunked simulation bounds temporary memory |
| Captions and high-contrast color | Explicit caveat: “n = 30” is not a guarantee | NumPy + Pillow; optional video extra |

## 🚀 Roadmap

- [x] Central Limit Theorem: first reproducible vertical explainer
- [ ] Bias–variance trade-off
- [ ] Overfitting and regularization
- [ ] Cross-validation and data leakage
- [ ] Add reusable templates for new topics

## 🛠️ Run tests

```bash
python -m unittest discover -s tests -v
```

## 🤝 Contribute

Have a statistical idea that deserves a clear visual explanation? Open an issue with the concept, the key equation, and the misconception the animation should correct.

---

<div align="center">

**Built for curious learners. Powered by reproducible statistics.** 💙

</div>
