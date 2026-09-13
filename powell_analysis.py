"""
Lightweight analysis toolkit for Jerome Powell press conference transcripts.
All functionality is contained in this single file to simplify coursework
submission and to avoid heavyweight third-party dependencies.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple
import json
import math
import random
import re
import statistics

POSITIVE_WORDS = {
    "strong", "resilience", "optimistic", "growth", "improvement", "confidence", "committed",
    "anchored", "balanced", "supportive", "progress", "positive", "up", "stronger", "stability",
}
NEGATIVE_WORDS = {
    "weak", "concern", "risk", "uncertain", "down", "lagged", "volatility", "unfounded", "restrictive",
    "decline", "negative", "fear", "worry", "slowdown", "miss", "deficit",
}
STOP_WORDS = {
    "the", "and", "of", "to", "in", "a", "we", "is", "on", "for", "are", "as", "that", "our", "this",
    "will", "be", "with", "by", "it", "an", "at", "from", "about", "should", "were", "their",
}
RUMOR_KEYWORDS = {"rumor", "rumors", "unfounded", "speculation"}
TECH_TICKERS = {"AAPL", "MSFT", "GOOG", "AMZN", "META", "NVDA"}
PUBLICATION_DEFAULT = "Wire"


@dataclass
class Transcript:
    date: str
    speaker: str
    text: str
    publication: str = PUBLICATION_DEFAULT
    market_reaction: str | None = None  # "up" | "down" | "neutral"
    sp500_change: float | None = None


@dataclass
class SentimentResult:
    transcript: Transcript
    sentence_scores: List[float]
    overall: float


@dataclass
class TopicSummary:
    keywords: List[str]
    coverage: float


@dataclass
class QuantileRegressionResult:
    quantile: float
    slope: float
    intercept: float


class MarketMovementEnv:
    """Minimal reinforcement-learning style environment for market direction.

    Reward scheme:
    - +3 for correct directional prediction
    - -1 if the true move is neutral
    - -2 for an incorrect direction
    """

    def __init__(self, transcripts: Sequence[Transcript]):
        self.transcripts = list(transcripts)
        self.index = 0
        self.last_state: Transcript | None = None

    def reset(self) -> Transcript:
        self.index = 0
        self.last_state = self.transcripts[0]
        return self.last_state

    def step(self, prediction: str) -> Tuple[Transcript | None, int, bool]:
        if self.last_state is None:
            raise RuntimeError("Call reset() before step().")
        actual = self.last_state.market_reaction or "neutral"
        reward = compute_reward(prediction, actual)
        self.index += 1
        done = self.index >= len(self.transcripts)
        self.last_state = None if done else self.transcripts[self.index]
        return self.last_state, reward, done


# --------------------------- Data utilities ---------------------------------

def load_transcripts(path: str | Path) -> List[Transcript]:
    path = Path(path)
    raw = json.loads(path.read_text())
    return [
        Transcript(
            date=item.get("date", ""),
            speaker=item.get("speaker", ""),
            text=item.get("text", ""),
            publication=item.get("publication", PUBLICATION_DEFAULT),
            market_reaction=item.get("market_reaction"),
            sp500_change=item.get("sp500_change"),
        )
        for item in raw
    ]


# --------------------------- Text helpers -----------------------------------

def sentence_tokenize(text: str) -> List[str]:
    segments = re.split(r"(?<=[.!?])\s+", text.strip())
    return [seg.strip() for seg in segments if seg.strip()]


def normalize_word(word: str) -> str:
    return re.sub(r"[^a-zA-Z]", "", word).lower()


# --------------------------- Sentiment analysis ------------------------------

def score_sentence(sentence: str) -> float:
    tokens = [normalize_word(tok) for tok in sentence.split()]
    pos = sum(tok in POSITIVE_WORDS for tok in tokens)
    neg = sum(tok in NEGATIVE_WORDS for tok in tokens)
    length = max(len(tokens), 1)
    return (pos - neg) / length


def analyze_sentiment(transcripts: Iterable[Transcript]) -> List[SentimentResult]:
    results: List[SentimentResult] = []
    for transcript in transcripts:
        sentences = sentence_tokenize(transcript.text)
        scores = [score_sentence(sent) for sent in sentences]
        overall = statistics.mean(scores) if scores else 0.0
        results.append(SentimentResult(transcript, scores, overall))
    return results


def emoji_for_score(score: float) -> str:
    if score > 0.1:
        return "📈"
    if score < -0.1:
        return "📉"
    return "➖"


# --------------------------- Topic modeling ----------------------------------

def build_term_frequencies(texts: Iterable[str]) -> Dict[str, int]:
    freq: Dict[str, int] = {}
    for text in texts:
        for raw in text.lower().split():
            token = normalize_word(raw)
            if not token or token in STOP_WORDS:
                continue
            freq[token] = freq.get(token, 0) + 1
    return freq


def extract_topics(transcripts: Iterable[Transcript], k: int = 3, keywords_per_topic: int = 4) -> List[TopicSummary]:
    freq = build_term_frequencies(tr.text for tr in transcripts)
    sorted_terms = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
    topics: List[TopicSummary] = []
    chunk_size = max(len(sorted_terms) // k, 1)
    total_tokens = sum(freq.values()) or 1
    for i in range(k):
        chunk = sorted_terms[i * chunk_size : (i + 1) * chunk_size]
        keywords = [term for term, _ in chunk[:keywords_per_topic]]
        coverage = sum(count for _, count in chunk) / total_tokens
        topics.append(TopicSummary(keywords, coverage))
    return topics


# --------------------------- Named entities ----------------------------------

def extract_entities(text: str) -> List[str]:
    candidates = re.findall(r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", text)
    return sorted(set(candidates))


# --------------------------- Time-series and statistics ----------------------

def pearson_correlation(xs: Sequence[float], ys: Sequence[float]) -> float:
    if len(xs) != len(ys) or not xs:
        return 0.0
    mean_x = statistics.mean(xs)
    mean_y = statistics.mean(ys)
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mean_x) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - mean_y) ** 2 for y in ys))
    if den_x == 0 or den_y == 0:
        return 0.0
    return num / (den_x * den_y)


def correlate_sentiment_and_market(results: List[SentimentResult]) -> float:
    sentiment = [res.overall for res in results if res.transcript.sp500_change is not None]
    market = [res.transcript.sp500_change for res in results if res.transcript.sp500_change is not None]
    return pearson_correlation(sentiment, market)


def run_quantile_regression(xs: Sequence[float], ys: Sequence[float], quantile: float = 0.5) -> QuantileRegressionResult:
    if not xs or len(xs) != len(ys):
        return QuantileRegressionResult(quantile, 0.0, 0.0)
    pairs = sorted(zip(xs, ys), key=lambda p: p[0])
    cutoff = max(int(len(pairs) * quantile), 1)
    subset = pairs[:cutoff]
    mean_x = statistics.mean(p[0] for p in subset)
    mean_y = statistics.mean(p[1] for p in subset)
    num = sum((x - mean_x) * (y - mean_y) for x, y in subset)
    den = sum((x - mean_x) ** 2 for x, _ in subset)
    slope = num / den if den else 0.0
    intercept = mean_y - slope * mean_x
    return QuantileRegressionResult(quantile, slope, intercept)


# --------------------------- Media & network analysis ------------------------

def summarize_media_tone(results: List[SentimentResult]) -> Dict[str, float]:
    grouped: Dict[str, List[float]] = {}
    for res in results:
        grouped.setdefault(res.transcript.publication, []).append(res.overall)
    return {pub: statistics.mean(scores) for pub, scores in grouped.items()}


def build_speaker_network(transcripts: Iterable[Transcript]) -> Dict[str, Dict[str, int]]:
    adjacency: Dict[str, Dict[str, int]] = {}
    day_buckets: Dict[str, List[str]] = {}
    for tr in transcripts:
        day_buckets.setdefault(tr.date, []).append(tr.speaker)
    for speakers in day_buckets.values():
        unique = list(dict.fromkeys(speakers))
        for i, speaker in enumerate(unique):
            for other in unique[i + 1 :]:
                adjacency.setdefault(speaker, {}).setdefault(other, 0)
                adjacency.setdefault(other, {}).setdefault(speaker, 0)
                adjacency[speaker][other] += 1
                adjacency[other][speaker] += 1
    return adjacency


# --------------------------- Behavioral & social analysis --------------------

def mine_quotes(text: str) -> List[str]:
    quoted = re.findall(r'"([^"]+)"', text)
    if quoted:
        return quoted
    sentences = sentence_tokenize(text)
    return [s for s in sentences if "rumor" in s.lower() or "said" in s.lower()]


def detect_rumors(text: str) -> List[str]:
    sentences = sentence_tokenize(text)
    return [s for s in sentences if any(keyword in s.lower() for keyword in RUMOR_KEYWORDS)]


def classify_stock_event(text: str) -> str:
    tokens = {normalize_word(tok).upper() for tok in text.split()}
    tickers = tokens & TECH_TICKERS
    if tickers:
        return "tech_stock_event"
    if "stock" in tokens or "equity" in tokens:
        return "general_equity"
    return "macro_commentary"


def detect_bots(messages: Iterable[str]) -> List[str]:
    flagged = []
    for msg in messages:
        score = 0
        score += msg.count("http")
        score += msg.count("!!!")
        if len(msg) < 25:
            score += 1
        if any(token.upper() in TECH_TICKERS for token in msg.split()):
            score += 1
        if score >= 2:
            flagged.append(msg)
    return flagged


def synthesize_journalist(transcript: Transcript, target_sentiment: float) -> str:
    direction = "supportive" if target_sentiment > 0 else "critical"
    emoji = emoji_for_score(target_sentiment)
    lead = f"{transcript.date}: {transcript.speaker} delivered a {direction} tone."
    detail = f"Markets reacted {transcript.market_reaction or 'muted'}; reporters cited {len(transcript.text.split())} words of commentary."
    return f"{lead} {detail} Sentiment marker {emoji}."


def compute_reward(prediction: str, actual: str) -> int:
    if actual == "neutral":
        return -1
    if prediction == actual:
        return 3
    return -2


# --------------------------- Predictive modeling -----------------------------

def text_to_features(text: str) -> Dict[str, float]:
    tokens = [normalize_word(tok) for tok in text.split() if normalize_word(tok)]
    pos = sum(tok in POSITIVE_WORDS for tok in tokens)
    neg = sum(tok in NEGATIVE_WORDS for tok in tokens)
    rumor = any(tok in RUMOR_KEYWORDS for tok in tokens)
    return {
        "length": len(tokens),
        "pos": pos,
        "neg": neg,
        "rumor": 1.0 if rumor else 0.0,
    }


def predict_market_reaction(transcript: Transcript) -> str:
    features = text_to_features(transcript.text)
    weight = 0.02 * features["length"] + 0.8 * features["pos"] - 0.9 * features["neg"] - 0.5 * features["rumor"]
    if weight > 1.5:
        return "up"
    if weight < -1.0:
        return "down"
    return "neutral"


def moving_average_sentiment(results: Sequence[SentimentResult], window: int = 2) -> List[float]:
    scores = [res.overall for res in results]
    ma: List[float] = []
    for i in range(len(scores)):
        start = max(0, i - window + 1)
        segment = scores[start : i + 1]
        ma.append(statistics.mean(segment))
    return ma


def compare_tone_to_reaction(results: Sequence[SentimentResult]) -> List[Tuple[str, float, str]]:
    return [
        (res.transcript.date, res.overall, res.transcript.market_reaction or "unknown")
        for res in results
    ]


# --------------------------- Demo run ----------------------------------------

def demo_run() -> None:
    data_path = Path("data/sample_transcripts.json")
    transcripts = load_transcripts(data_path)
    sentiments = analyze_sentiment(transcripts)
    topics = extract_topics(transcripts)
    corr = correlate_sentiment_and_market(sentiments)
    media = summarize_media_tone(sentiments)
    network = build_speaker_network(transcripts)
    quantile_result = run_quantile_regression(
        [res.overall for res in sentiments],
        [tr.sp500_change or 0.0 for tr in transcripts],
        quantile=0.5,
    )

    print("Sentiment (sentence-level):")
    for res in sentiments:
        label = emoji_for_score(res.overall)
        print(f"- {res.transcript.date} {label} overall={res.overall:.3f} sentences={res.sentence_scores}")
    print()

    print("Topic keywords:")
    for idx, topic in enumerate(topics, 1):
        print(f"  Topic {idx}: {', '.join(topic.keywords)} (coverage {topic.coverage:.2%})")
    print()

    print("Named entities from first transcript:")
    print(extract_entities(transcripts[0].text))
    print()

    print("Quote or rumor mining:")
    for tr in transcripts:
        print(f"- {tr.date}: {mine_quotes(tr.text)}")
    print()

    print("Rumor sentences:")
    for tr in transcripts:
        detected = detect_rumors(tr.text)
        if detected:
            print(f"- {tr.date}: {detected}")
    print()

    print("Media tone (average sentiment):")
    for pub, score in media.items():
        print(f"  {pub}: {score:.3f}")
    print()

    print("Speaker network:")
    print(network)
    print()

    print("Correlation between sentiment and S&P 500 change: {:.3f}".format(corr))
    print(f"Median quantile regression slope={quantile_result.slope:.3f} intercept={quantile_result.intercept:.3f}")
    print()

    print("Stock event classification:")
    for tr in transcripts:
        print(f"- {tr.date}: {classify_stock_event(tr.text)}")
    print()

    print("Bot detection sample:")
    bots = detect_bots([
        "Buy AAPL now!!! http://spam",
        "Thoughtful long-form analysis of policy",
        "NVDA to the moon!",
    ])
    print(bots)
    print()

    print("Synthetic journalist leads:")
    for res in sentiments:
        print(synthesize_journalist(res.transcript, res.overall))
    print()

    print("Moving average sentiment:")
    print(moving_average_sentiment(sentiments))
    print()

    print("Tone vs reaction rows:")
    for row in compare_tone_to_reaction(sentiments):
        print(row)
    print()

    print("Reinforcement learning style loop:")
    env = MarketMovementEnv(transcripts)
    state = env.reset()
    done = False
    rewards = []
    while not done:
        prediction = predict_market_reaction(state)
        state, reward, done = env.step(prediction)
        rewards.append(reward)
    print(f"Rewards across transcripts: {rewards} (total {sum(rewards)})")


if __name__ == "__main__":
    demo_run()
