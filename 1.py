#!/usr/bin/env python3
import json
from pathlib import Path
from statistics import mean

ROOT = '/home/dyh/github_work/CS527JBR-Team-5'

def load(rel):
    with open(f'{ROOT}/{rel}', 'r', encoding='utf-8') as f:
        return json.load(f)

def summarize_m1():
    entities = load('milestone1/issue_entities.json')
    status = load('milestone3/inefficiency_patterns.json')
    rows = []
    for model, cases in entities.items():
        for case, ents in cases.items():
            st = status.get(model, {}).get(case, {}).get('Status', 'unknown')
            rows.append({'model': model, 'case': case, 'entity_count': len(ents), 'status': st})

    out = {}
    for model in sorted(set(r['model'] for r in rows)):
        mr = [r for r in rows if r['model'] == model]
        res = [r['entity_count'] for r in mr if r['status'] == 'resolved']
        un = [r['entity_count'] for r in mr if r['status'] == 'unresolved']
        out[model] = {
            'resolved_n': len(res),
            'resolved_avg_entity_count': round(mean(res), 2) if res else None,
            'unresolved_n': len(un),
            'unresolved_avg_entity_count': round(mean(un), 2) if un else None,
            'top_high_entity_unresolved': sorted(
                [r for r in mr if r['status'] == 'unresolved'],
                key=lambda x: x['entity_count'],
                reverse=True,
            )[:3],
            'sample_resolved': sorted(
                [r for r in mr if r['status'] == 'resolved'], key=lambda x: x['entity_count']
            )[:2],
        }
    return out

def summarize_m2():
    tool_use = load('milestone2/count_tool_use.json')
    loc_nav = load('milestone2/locate_navigation.json')

    out = {}
    for model in tool_use:
        totals = {'view': 0, 'create': 0, 'str_replace': 0, 'insert': 0, 'undo_edit': 0}
        for _, stats in tool_use[model].items():
            for k in totals:
                totals[k] += stats.get(k, 0)

        loc_lengths = [len(v) for v in loc_nav[model].values()]
        out[model] = {
            'tool_totals': totals,
            'avg_localization_steps_per_case': round(mean(loc_lengths), 2),
            'max_localization_steps': max(loc_lengths),
        }
    return out

def summarize_m3():
    # uses README-stated aggregate values for resolved/unresolved comparisons
    return {
        'resolved_vs_unresolved': {
            'NodeCount': [20.20, 28.67],
            'TempEdgeCount': [22.80, 37.60],
            'LoopCount': [3.20, 13.13],
            'AvgLoopLength': [3.90, 4.39],
        },
        'pattern_summary': {
            'abandonment_pct': [0, 20],
            'flip_flop_pct': [80, 40],
        },
    }

def summarize_m4():
    pc = load('milestone4/plan_compliance.json')
    out = {}
    for model, cases in pc.items():
        vals = list(cases.values())
        out[model] = {
            'n_tasks': len(vals),
            'HasValidation': sum(1 for v in vals if v['HasValidation']),
            'SubmitWithoutValidationViolation': sum(1 for v in vals if v['SubmitWithoutValidationViolation']),
            'PatchBeforeLocalizationViolation': sum(1 for v in vals if v['PatchBeforeLocalizationViolation']),
        }
    return out

if __name__ == '__main__':
    summary = {
        'm1': summarize_m1(),
        'm2': summarize_m2(),
        'm3': summarize_m3(),
        'm4': summarize_m4(),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
