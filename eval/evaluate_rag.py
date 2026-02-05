# eval/evaluate_rag.py

from pathlib import Path
from rouge_score import rouge_scorer
from src.search import RAGSearch
from eval.evaluation_data import EVAL_DATA

# Project root (eval/ -> parent -> project root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _normalize_path(p: str) -> Path:
    """Resolve to absolute path for comparison."""
    return Path(p).resolve()


def recall_at_k(retrieved_sources, relevant_sources, project_root: Path):
    """Compare sources using resolved paths so relative and absolute paths match."""
    retrieved = {_normalize_path(s) for s in retrieved_sources if s}
    relevant = {(project_root / s).resolve() for s in relevant_sources}
    return int(bool(retrieved & relevant))


def evaluate_rag(top_k=5):
    rag = RAGSearch()

    recall_scores = []
    rouge_scores = []

    scorer = rouge_scorer.RougeScorer(
        ["rouge1", "rouge2", "rougeL"],
        use_stemmer=True
    )

    for item in EVAL_DATA:
        question = item["question"]
        ground_truth = item["ground_truth_answer"]
        relevant_sources = item["relevant_sources"]

        results = rag.vectorstore.query(question, top_k=top_k)
        retrieved_sources = [r["metadata"].get("source") for r in results]

        recall = recall_at_k(retrieved_sources, relevant_sources, PROJECT_ROOT)
        recall_scores.append(recall)

        if recall == 1:
            generated_answer = rag.search_and_summarize(question, top_k=top_k)
            scores = scorer.score(ground_truth, generated_answer)

            rouge_scores.append({
                "rouge1": scores["rouge1"].fmeasure,
                "rouge2": scores["rouge2"].fmeasure,
                "rougeL": scores["rougeL"].fmeasure,
            })
        else:
            rouge_scores.append({
                "rouge1": 0.0,
                "rouge2": 0.0,
                "rougeL": 0.0,
            })

    avg_recall = sum(recall_scores) / len(recall_scores)
    avg_rouge = {
        k: sum(r[k] for r in rouge_scores) / len(rouge_scores)
        for k in ["rouge1", "rouge2", "rougeL"]
    }

    print("\n===== RAG EVALUATION RESULTS =====")
    print(f"Recall@{top_k}: {avg_recall:.3f}")
    print(f"ROUGE-1: {avg_rouge['rouge1']:.3f}")
    print(f"ROUGE-2: {avg_rouge['rouge2']:.3f}")
    print(f"ROUGE-L: {avg_rouge['rougeL']:.3f}")
    print("=================================\n")


if __name__ == "__main__":
    evaluate_rag(top_k=5)
