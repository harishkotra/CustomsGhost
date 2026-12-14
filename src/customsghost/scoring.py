"""Evaluation-only adapters to the pinned upstream TIDE scorers."""
from .generation import upstream

DETERMINISTIC = ("temporal_mcq", "event_sorting", "perturbation_detection")


def evidence_score(record, trace):
    gold = set(record.get("clause_text_ids") or ())
    if not gold:
        return {"gold_evidence_count": 0, "gold_evidence_recall": None, "gold_evidence_hit": None}
    ids = {item["source"]["clause_id"] for item in trace["evidence"]}
    found = gold & ids
    return {"gold_evidence_count": len(gold), "gold_evidence_recall": len(found) / len(gold),
            "gold_evidence_hit": bool(found)}


def score(task, record, raw, judge_models=(), explanation=None):
    upstream_eval, council, rubric = upstream()
    value, details = None, {}
    if task == "temporal_mcq":
        parsed = upstream_eval.parse_choice_index(raw, len(record["options"]))
        value = float(parsed == record["answer_index"])
        details = {"parsed": parsed, "format_failure": parsed is None}
    elif task == "event_sorting":
        events = record["events_shuffled"]
        truth = upstream_eval.map_ground_truth_order(events, record["answer_ordered"])
        if truth is None:
            return None, {"ground_truth_mapping_failed": True}
        parsed, method = upstream_eval.parse_event_order(raw, events)
        if parsed is None and judge_models:
            parsed = council.extract_event_order(judge_models[0].judge_call, events, raw)
            if parsed is not None:
                method = "judge_assisted"
        value = float(parsed == truth)
        details = {"parsed": parsed, "method": method, "format_failure": parsed is None}
        if parsed is not None:
            details["kendall_tau"], details["pairwise_accuracy"] = upstream_eval.order_agreement_metrics(parsed, truth)
    elif task == "perturbation_detection":
        parsed = upstream_eval.parse_verdict(raw)
        incorrect = parsed == "INCORRECT"
        value = float(parsed is not None and incorrect == record["is_perturbed"])
        details = {"parsed": parsed, "format_failure": parsed is None}
        if judge_models and incorrect:
            if record["is_perturbed"]:
                details["explanation_score"], details["explanation_scoring"] = _council_score(
                    "perturbation_explanation", record, explanation or "", judge_models,
                )
            else:
                details["explanation_score"] = 0.0
    elif judge_models:
        return _council_score(task, record, raw, judge_models)
    return value, details



def strict_tide_score(value, details):
    """The published TIDE strict table counts only full-credit answers."""
    if value is not None:
        details["partial_rubric_score"] = value
        return float(value == 1.0)
    return None


def _council_score(task, record, raw, models):
    upstream_eval, council, rubric = upstream()
    if not raw.strip():
        return 0.0, {"empty_answer": True}
    plan = rubric.prepare_gt(task, record)
    if task == "perturbation_explanation":
        context = record["statement"]
        extra = {key: record.get(key) for key in ("perturbed_fact", "correct_fact")}
        anchor = None
    else:
        _, context = upstream_eval.FREE_TEXT_PROMPTS[task](record)
        extra = {"conflict": record.get("conflict")} if task == "context_misalignment" else None
        anchor = upstream_eval._judge_anchor(task, record, plan)
    result = council.judge_atoms(
        [(model.model, model.judge_call) for model in models],
        question=record["question"], ground_truth=record["answer"], model_answer=raw,
        task_type=task, gt_dates=plan.gt_dates, context=context, anchor=anchor,
        required_granularity=plan.required_granularity, extra_gt=extra,
    )
    if result.atoms is None:
        return None, {"judge_error": result.error, "judge_errors": result.judge_errors}
    matches = rubric.combine_matches(
        plan.gt_dates, rubric.normalize_dates(raw, include_bare_years=True), result.atoms, plan.required_granularity,
    )
    compute = rubric.score_perturbation_explanation if task == "perturbation_explanation" else rubric.score_base
    scored = compute(plan.gt_dates, matches, result.atoms)
    return scored.final_score, {**scored.to_record_fields(), "judge_votes": result.per_judge_atoms}
