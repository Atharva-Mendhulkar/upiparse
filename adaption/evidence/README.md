# Adaption Platform Evidence Checklist

Place screenshots in `adaption/evidence/` before final submission.

## 1. Visualize Screenshot (Required by Judges)
- **Dataset:** Unfixed `train_clean_v4` (or `upiparse-v4-hinglish-200`, ID `50042cba-8514-4880-afb4-99fc23eda743` / `upiparse-v4-targeted-350`, ID `c6ee8a6b-499f-420b-87f3-6537bd33cd02`)
- **Action:** Open Visualize on the unfixed `train_clean_v4` dataset and query: *"Which rows have a date that doesn't appear in the message?"* (surfacing the `2023-10-27` hallucinated-date bug).
- **Files to add:** `visualize_hallucinated_dates.png` (showing the query and linked rows).

## 2. Blueprint Screenshot (Required by Judges)
- **Local spec:** [../blueprint.md](../blueprint.md)
- **Action:** Screenshot the Blueprint rules configured on the Adaption dashboard for `upiparse`.
- **Files to add:** `blueprint_rules.png`.

## 3. AutoScientist & Dataset Run IDs
- **Training Datasets (`Invent a Dataset` / `Expand`):**
  - `upiparse-not-txn-400`: `06d71343-c4d3-431e-aa67-666a5db17324`
  - `upiparse-uncertain-200`: `187235a1-0cb3-4dd1-9857-fec52c5e82ac`
  - `upiparse-parsed-800`: `18850d93-2648-4ab8-8c44-8ebdca6510b1`
  - `upiparse-hi-expand-400`: `e991e8be-c13d-4023-992a-35add02ef90b`
  - `upiparse-v4-targeted-350`: `c6ee8a6b-499f-420b-87f3-6537bd33cd02`
  - `upiparse-v4-hinglish-200`: `50042cba-8514-4880-afb4-99fc23eda743`
  - `upiparse-v4-uncertain-150`: `0593e17c-987c-47e5-a335-dd4724870b72`
- **Dev Datasets:**
  - `upiparse-dev-en-260`: `db4a0653-230e-4ba2-b43f-936fb53034cd`
  - `upiparse-dev-unseen-60`: `1d53a7a5-5b14-43df-8a8f-03016d111759`
  - `upiparse-dev-hi-expand`: `0e026fbe-6b47-4c21-96a1-7212c19cc06a`
  - `upiparse-dev2-150`: `dc66de52-1029-4f2f-a1d0-a8c944e54716`
- **AutoScientist Experiments:**
  - `Clean-v1`: `28c09f3c-66ea-4b4e-803b-bbeac1747c21`
  - `Clean-v2`: `6abce9e6-56ca-45c8-8ed4-0bd1027cfea7`
  - `Clean-v3`: `5a9023cb-efce-4883-8b18-a0ad504c9e21`
  - `LC-25pct`: `bd1fe97c-c259-4f5d-89ee-9a1a2d14713a`
  - `LC-50pct`: `ae1b7acb-f8fe-42cc-9300-5539b0eef362`
  - **`v4-fixed Run A` (Selected Final Model):** `fec8edfb-d4d3-4a19-8043-8cad25302e1a`
  - `v4-fixed Run B` (3-iter AutoScientist): `4a2c101b-ce42-4418-b121-e61c85b12b35`
  - `v4-fixed s101` (seed replicate): `c34b84a5-3185-44ff-a56e-c2842c59a568`
  - `v4-fixed s202` (seed replicate): `1c877f7d-9be5-4e19-bf18-aeb3f32f14a8`
- **Files to add:** `autoscientist_runA.png`, `autoscientist_runB.png`, `credits_balance.png`.
