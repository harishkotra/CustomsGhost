"""Estimate the three-arm full-release run. This script makes zero provider requests."""
import json

from customsghost.corpus import load_tasks, public_question
from customsghost.generation import task_prompt, upstream
from customsghost.official_council import RATES
from customsghost.retrieval import token_count
from customsghost.scoring import DETERMINISTIC
from customsghost.split import selection

ARMS = 3
EVIDENCE_TOKENS = 2048
ASSUMED_ANSWER_OUTPUT = 275
ASSUMED_JUDGE_OUTPUT = 800


def main():
    tasks = load_tasks()
    original, council, rubric = upstream()
    items = list(selection("release", tasks))
    answer_prompts = judge_prompts = answer_input = judge_input = 0
    for task, i in items:
        item = tasks[task][i]
        prompt, _ = task_prompt(task, public_question(item), {"evidence": []})
        answer_prompts += 1
        answer_input += token_count(prompt) + EVIDENCE_TOKENS + 32
        is_perturbed = task == "perturbation_detection" and item["is_perturbed"]
        if task == "perturbation_detection":
            # Conservative explanation generation count: every statement could receive INCORRECT.
            prompt, _ = task_prompt(task, public_question(item), {"evidence": []}, explanation=True)
            answer_prompts += 1
            answer_input += token_count(prompt) + EVIDENCE_TOKENS + 32
        if task in DETERMINISTIC and not is_perturbed:
            continue
        plan = rubric.prepare_gt(task, item)
        aux = None
        if is_perturbed:
            judge_task, context, anchor = "perturbation_explanation", item["statement"], None
            aux = {key: item.get(key) for key in ("perturbed_fact", "correct_fact")}
        else:
            judge_task = task
            _, context = original.FREE_TEXT_PROMPTS[task](item)
            anchor = original._judge_anchor(task, item, plan)
            if task == "context_misalignment":
                aux = {"conflict": item.get("conflict")}
        text = council.build_atom_prompt(item["question"], item["answer"], "", judge_task, plan.gt_dates,
                                         context, anchor, plan.required_granularity, aux)
        judge_prompts += 1
        judge_input += token_count(text) + ASSUMED_ANSWER_OUTPUT + 128
    lines = {}
    for name, rates in RATES.items():
        generation = name == "openai/gpt-5.2"
        total_input = (answer_input if generation else judge_input) * ARMS
        requests = (answer_prompts if generation else judge_prompts) * ARMS
        output = ASSUMED_ANSWER_OUTPUT if generation else ASSUMED_JUDGE_OUTPUT
        dollars = (total_input * rates[0] + requests * output * rates[1]) / 1_000_000
        lines[name] = {"requests_before_repair_or_retry": requests, "estimated_input_tokens": total_input,
                       "assumed_output_tokens_per_request": output, "estimated_usd": round(dollars, 2)}
    print(json.dumps({"release_items": len(items), "matched_arms": ARMS, "base_answers": len(items) * ARMS,
                      "provider_estimates": lines, "total_usd": sum(x["estimated_usd"] for x in lines.values())}, indent=2))


if __name__ == "__main__":
    main()
