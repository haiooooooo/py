# Jerome Powell Press Release Q&A Toolkit

This repository contains a self-contained Python module that demonstrates how to analyze Federal Reserve press conference transcripts from 2018–2023. The code focuses on lightweight implementations that can run without external services while still covering the requested coursework tasks:

- Sentiment analysis (overall and sentence-level)
- Topic modeling
- Named entity recognition
- Time-series correlation between text tone and market data
- Quote mining and behavioral analysis
- Quantile regression utilities
- Media sentiment comparison
- Network analysis for speakers
- Social/tech event classification and bot detection
- Synthetic journalist text generation with emoji-aware sentiment
- A small reinforcement-learning-style environment for market movement prediction
- Predictive modeling utilities and moving-average positivity tracking

The script uses a small sample dataset stored in `data/sample_transcripts.json` to make the pipeline runnable immediately. Replace that file with real FOMC transcripts and market data to run the same analyses on the full dataset.

## Quick start

1. Ensure Python 3.10+ is available.
2. Install optional dependencies (none are strictly required because the implementation relies on the standard library).
3. Run the sample pipeline:

```bash
python powell_analysis.py
```

This prints a compact report showing sentiment scores, topic keywords, quote mining, media tone summaries, and a simulated reinforcement-learning reward trace.

## Customizing for your dataset

- Replace `data/sample_transcripts.json` with your own JSON list of transcript records. Each entry should include at least: `date`, `speaker`, `text`, `market_reaction` ("up"/"down"/"neutral"), and `sp500_change` (numeric change for correlation).
- Extend the keyword lists in `powell_analysis.py` (for sentiment, rumors, or ticker detection) to better fit your research questions.
- The `MarketMovementEnv` class in `powell_analysis.py` shows how to reward predictions: `+3` for a correct direction, `-1` for neutral, and `-2` for incorrect predictions.

## Files

- `powell_analysis.py`: Core analysis functions and the executable sample pipeline.
- `data/sample_transcripts.json`: Minimal dataset used by the demo run.

Feel free to adapt or extend the module to satisfy the specific rubric items for your assignment.
