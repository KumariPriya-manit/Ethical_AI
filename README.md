# Responsible and Ethical Use of AI

A 53-slide lecture deck by Kumari Priya (CVPR Lab, IIT Patna). It opens with real cases where people trusted AI too much (a cloned voice at a bank, a wrong face match, a made-up court case, a deepfaked video call, a misread number plate) and a guessing game for the audience. It then works through one technical case study (GANs, KL and Jensen–Shannon divergence), covers failure cases with their papers (FGSM, PGD, physical attacks, broken defences, watermark removal, forged signatures, writer identification, movie-poster genres), turns to trust (human oversight, Grad-CAM, SHAP, t-SNE, LLM interpretability, and explainable models from IIT Patna papers on product reviews, diabetic retinopathy and industrial defect inspection), then covers responsibility (LLM-as-judge, JEV, jailbreaking and shuffle-based jailbreaks), and closes with the key takeaways, the CVPR Lab team and its collaborators.

## Open the slides

Open `index.html` in any browser. It loads its pictures and videos from the `media/` folder, so keep the two together. Videos that play by themselves are muted; the Singapore Police clip on slide 8 plays on click with sound.

| Key | Action |
| --- | --- |
| → / Space | Next slide |
| ← | Previous slide |
| N | Show or hide speaker notes |
| F | Full screen |

You can link to a single slide with `index.html#slide-12`. To get a PDF, use the browser's Print → Save as PDF; the print style puts one slide on each page.

To publish it with GitHub Pages: Settings → Pages → deploy from the `main` branch, root folder.

## Folders

- `index.html`: the presentation
- `media/`: every picture, typeset equation and video the slides use
- `figures/`: every computed chart and image used in the deck, plus `numbers.json` with the exact values quoted on the slides
- `code/make_figures.py`: reproduces the KL, JSD vs Wasserstein, FGSM, FGSM vs PGD, saliency sanity-check and SHAP figures
- `code/tsne_digits.py`: reproduces the t-SNE map
- `code/gan_olivetti_train.py`: trains the small GAN on the Olivetti faces whose samples and training run appear on the GAN slides (needs `jax`, `optax` and a clone of `lloydmeta/olivetti-png`)
- `code/gan_training_video.py`, `code/kl_animation.py`, `code/jsd_anim_*.py`: render the GAN-training, KL and Jensen–Shannon animations
- `code/animations/`: scripts for the newer animations and illustrations (data augmentation, the deepfake-detector and handwriting attacks, the FGSM explainer, the medical FGSM vs PGD charts, physical attacks and defences). `handwriting_attack/model.py` reproduces the 4 → 7 result (97.8% → 61.2% at ε = 0.16). The scripts read input files from the folders they were written in, so change the paths before running them.
- `code/animations/xai_and_papers/`: scripts for the animations on the explainability and paper slides (human in the loop, XAI taxonomy, JEV, LLM-as-judge, jailbreak chat with the harmful text blacked out, DES bars, product-review attention, watermark overwrite, movie-poster failures, the Grad-CAM hot spots on the retina figure). `dr_gradcam_agreement.py` reproduces the map-agreement numbers on slide 43 from the published figure. They need `common.py` beside them and read inputs from the folders they were written in.
- `slides-source/`: the slide HTML and shared CSS, one file per slide, if you want to edit a slide by hand

## Reproduce the figures

```bash
pip install numpy scipy scikit-learn matplotlib
python code/make_figures.py
python code/tsne_digits.py
```

The experiments use the scikit-learn 8×8 digits dataset (70/30 split, seed 0) and a multinomial logistic regression with 97.0% clean test accuracy. FGSM and PGD are L∞ attacks on pixels scaled to [0, 1]; PGD uses 20 steps, step size ε/4 and a random start. The SHAP example is a synthetic loan model with exact Shapley values over all 16 feature coalitions.

## Before you present

- Slides 52 and 53 (team and collaborators) follow the lab's GenAI & Agentic AI deck; check names and affiliations before each talk.
- Several slides quote news from 2024 to 2026. Check the dates and outcomes again closer to the talk.

## Main sources

Goodfellow et al., NeurIPS 2014 · Goodfellow, Shlens & Szegedy, ICLR 2015 · Madry et al., ICLR 2018 · Arjovsky, Chintala & Bottou, ICML 2017 · Selvaraju et al., ICCV 2017 · Lundberg & Lee, NeurIPS 2017 · van der Maaten & Hinton, JMLR 2008 · Adebayo et al., NeurIPS 2018 · Carlini et al., USENIX Security 2021 and 2023 · Buolamwini & Gebru, FAT* 2018 · Obermeyer et al., Science 2019 · Chouldechova, Big Data 2017 · Zheng et al., NeurIPS 2023 · Kirchenbauer et al., ICML 2023 · Wei et al., NeurIPS 2023 · Zou et al., 2023 · Liang et al., Patterns 2023 · Betley et al., Nature 2026 · Hubinger et al., 2024 · Frid-Adar et al., Neurocomputing 2018 · Ktena et al., Nature Medicine 2024 · Cohen, Luck & Honari, MICCAI 2018 · Shumailov et al., Nature 2024 · Hussain et al., WACV 2021 · Ma et al., Pattern Recognition 2021 · Finlayson et al., Science 2019 · Eykholt et al., CVPR 2018 · Sharif et al., CCS 2016 · Athalye et al., ICML 2018 · Carlini & Wagner, AISec 2017 · Cohen et al., ICML 2019 · Tao, Adak et al., IEEE TIM 2023 · Tao, Yan, Gong & Adak, IEEE TAI 2024 · Karkera, Adak et al., Neurocomputing 2024 · Nareti, Adak & Chattopadhyay, IEEE TCSS 2024 · Adak, Chattopadhyay & Saqib, IEEE TETCI 2025 · Ahn & Jung, NeurIPS 2025. Each slide's footer lists the sources for that slide.
