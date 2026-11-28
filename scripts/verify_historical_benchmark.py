#!/usr/bin/env python3
"""Verify aggregate historical benchmark evidence without graph calculations.

This checks saved arithmetic and source definitions. It does not validate the
historical implementation against subsequent fixes or select a final experiment.
"""
from pathlib import Path
import csv
import hashlib
import itertools
import json
import math
import statistics

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/recovered_20261128/benchmark'
OUT = ROOT / 'reviews/20261128/historical_benchmark_audit.json'


def read_json(name):
    return json.loads((DATA/name).read_text())


def read_csv(name):
    with (DATA/name).open(newline='') as f:
        return list(csv.DictReader(f))


def truth(value):
    return str(value).lower() in {'true', '1'}


def close(a, b):
    assert math.isclose(float(a), float(b), rel_tol=1e-11, abs_tol=1e-11), (a, b)


def percentile(a, p):
    a = sorted(a)
    x = (len(a)-1)*p
    lo, hi = math.floor(x), math.ceil(x)
    return a[lo] + (a[hi]-a[lo])*(x-lo)


def main():
    manifest = read_json('manifest.json')
    for entry in manifest['derived_files']:
        actual = hashlib.sha256((DATA/entry['file']).read_bytes()).hexdigest()
        assert actual == entry['sha256'], entry['file']
    report = {'source_commits': sorted({x['commit'] for x in manifest['sources'].values()}),
              'aggregate_file_hashes_verified': len(manifest['derived_files']),
              'scope': 'Saved result arithmetic and membership definitions only. No PPR or permutations.',
              'validity_status': 'Historical evidence awaiting a matched comparison under the selected corrected configuration.',
              'primary_550': {}, 'resampling': {}}

    for arm in ['full', 'ablation', 'mech']:
        rows = read_csv(f'cbb86aa_scores_{arm}.csv')
        metrics = read_json(f'cbb86aa_metrics_{arm}.json')
        m = metrics['metrics']
        assert len(rows) == len({r['concept_id'] for r in rows}) == 550
        assert sum(truth(r['in_chd_set']) for r in rows) == 18
        for r in rows:
            close(r['degree_norm'], float(r['direct'])/math.sqrt(int(r['member_gene_count'])))
        cond = sorted(rows, key=lambda r: (-float(r['degree_norm']), int(r['source_order'])))
        raw = sorted(rows, key=lambda r: (-float(r['direct_raw']), int(r['source_order'])))
        mean_cond = statistics.mean(i+1 for i,r in enumerate(cond) if truth(r['in_chd_set']))
        mean_raw = statistics.mean(i+1 for i,r in enumerate(raw) if truth(r['in_chd_set']))
        close(mean_cond, m['mean_rank_chd_cond'])
        close(mean_raw, m['mean_rank_chd_raw'])
        close(mean_raw-mean_cond, m['rank_improvement_cond_vs_raw'])
        for k in [10,20,50]:
            prec = sum(truth(r['in_chd_set']) for r in cond[:k])/k
            close(prec, m[f'top{k}_precision'])
            close(prec/(18/550), m[f'top{k}_enrichment_ratio'])
        report['primary_550'][arm] = {
            'scored': len(rows), 'reference': 18,
            'permutations': metrics['parameters']['n_permutations'],
            'recorded_p10': m['top10_precision'], 'recorded_enrichment10': m['top10_enrichment_ratio'],
            'mean_conditioned_degree_norm_rank': mean_cond, 'mean_raw_direct_rank': mean_raw,
            'recorded_rank_difference': mean_raw-mean_cond,
            'all_scores_zero': all(float(r['degree_norm']) == 0 for r in rows),
            'ranking_interpretation': 'Arbitrary tied order' if arm=='mech' else 'Observed score ranking'}

    baseline_rows = read_csv('cbb86aa_baseline_ranks.csv')
    report['historical_non_fisher_baselines'] = []
    for expected in read_json('cbb86aa_baseline_metrics.json')['methods']:
        rr = sorted((r for r in baseline_rows if r['method']==expected['method']),
                    key=lambda r:int(r['rank']))
        assert len(rr)==550 and [int(r['rank']) for r in rr]==list(range(1,551))
        rel = [int(truth(r['in_chd_set'])) for r in rr]
        assert sum(rel)==18
        hits = 0
        ap = 0.0
        for i,value in enumerate(rel,1):
            hits += value
            if value:
                ap += hits/i
        ap /= 18
        close(ap,expected['average_precision'])
        close(statistics.mean(i+1 for i,v in enumerate(rel) if v),expected['mean_ref_rank'])
        for k in [10,20,50]:
            close(sum(rel[:k])/k,expected[f'precision_at_{k}'])
            dcg = sum(v/math.log2(i+2) for i,v in enumerate(rel[:k]))
            ideal = sum(1/math.log2(i+2) for i in range(min(18,k)))
            close(dcg/ideal,expected[f'ndcg_at_{k}'])
        report['historical_non_fisher_baselines'].append({
            'method':expected['method'],'scored':550,'reference':18,
            'p10':expected['precision_at_10'],'average_precision':ap,
            'mean_reference_rank':expected['mean_ref_rank']})

    combinations = set(itertools.combinations(range(15),10))
    for short in ['cbb86aa','b5bb2f8']:
        rows = read_csv(f'{short}_resampling.csv')
        summary = read_json(f'{short}_resampling_summary.json')
        assert len(rows) == 3003
        assert {tuple(map(int,r['split_id'].split('-'))) for r in rows} == combinations
        assert sum(truth(r['is_original']) for r in rows) == 1
        original = next(r for r in rows if truth(r['is_original']))
        for key, expected in summary['metrics'].items():
            if not expected:
                continue
            a = [float(r[key]) for r in rows]
            actual = {'n':len(a),'mean':statistics.mean(a),'sd':statistics.stdev(a),
                      'min':min(a),'p25':percentile(a,.25),'median':statistics.median(a),
                      'p75':percentile(a,.75),'max':max(a)}
            for k,v in actual.items():
                close(v, expected[k])
        for key,v in summary['original_split'].items():
            if key!='split_id':
                close(original[key], v)
        for row in rows:
            close(row['bifo_enrich10'], float(row['bifo_p10'])/
                  (summary['chd_reference']/summary['pathway_universe']))
        robustness = {
            'bifo_p10_ge_0.5':sum(float(r['bifo_p10'])>=.5 for r in rows),
            'bifo_p10_ge_0.3':sum(float(r['bifo_p10'])>=.3 for r in rows),
            'rank_imp_positive':sum(float(r['rank_improvement'])>0 for r in rows),
            'bifo_beats_sf_ap':sum(float(r['bifo_ap'])>float(r['sf_ap']) for r in rows)}
        assert robustness==summary['robustness']
        report['resampling'][short] = {
            'partitions_verified':len(combinations),'scored':summary['pathway_universe'],
            'reference':summary['chd_reference'],'robustness':robustness,
            'bifo_p10_mean':summary['metrics']['bifo_p10']['mean'],
            'bifo_ap_mean':summary['metrics']['bifo_ap']['mean'],
            'fisher_ap_mean':summary['metrics']['sf_ap']['mean'],
            'primary_bifo_ap':float(original['bifo_ap']),
            'primary_fisher_ap':float(original['sf_ap']),
            'primary_rank_difference':float(original['rank_improvement']),
            'primary_ap_inclusive_percentile':100*sum(float(r['bifo_ap'])<=float(original['bifo_ap']) for r in rows)/len(rows)}

    definitions = read_json('experiment_definitions.json')
    members = read_csv('membership_universe.csv')
    primary = definitions['historical_primary']
    current = definitions['current_primary']
    name_ok = lambda r: not any(p in r['name'].upper() for p in primary['excluded_name_substrings'])
    primary_set = {r['concept_id'] for r in members if 8<=int(r['source_aware_merged_members'])<=300
                   and r['sab'] in primary['source_vocabulary'] and name_ok(r)}
    resampling_set = {r['concept_id'] for r in members if 8<=int(r['predicate_merged_members'])<=300}
    current_set = {r['concept_id'] for r in members if 3<=int(r['source_aware_raw_members'])<=300
                   and r['sab']=='MSIGDB' and name_ok(r)
                   and any(r['name'].startswith(p) for p in current['name_prefixes'])}
    assert len(members)==567 and (len(primary_set),len(resampling_set),len(current_set))==(550,563,32)
    for key, found in [('in_550_primary',primary_set),('in_563_resampling',resampling_set),('in_32_current',current_set)]:
        assert found == {r['concept_id'] for r in members if truth(r[key])}
    for name, ids, count_field in [('cbb86aa_scores_full.csv',primary_set,'source_aware_merged_members'),
                                  ('may6_scores_full.csv',current_set,'source_aware_raw_members')]:
        rows = read_csv(name)
        assert {r['concept_id'] for r in rows} == ids
        by_id = {r['concept_id']:r for r in members}
        assert all(int(r['member_gene_count'])==int(by_id[r['concept_id']][count_field]) for r in rows)
    report['universe_comparison'] = {
        'primary_550':len(primary_set),'resampling_563':len(resampling_set),'current_32':len(current_set),
        'extra_13':[r for r in members if r['concept_id'] in resampling_set-primary_set],
        'current_entries_outside_historical_550':sorted(current_set-primary_set),
        'eligible_references':{k:sum(truth(r['in_reference']) and r['concept_id'] in ids for r in members)
                               for k,ids in [('primary',primary_set),('resampling',resampling_set),('current',current_set)]}}
    report['identical_full_and_mechanistic_vectors'] = all(
        x['historical']==x['current'] for x in definitions['source_vector_git_blobs'].values())
    report['rank_comparison'] = definitions['rank_comparison']
    OUT.write_text(json.dumps(report,indent=2)+'\n')
    print(f'PASS: {len(manifest["derived_files"])} aggregate files; 3 historical arms; '
          'both 3,003-partition exports; 550/563/32 membership definitions.')
    print(f'Report: {OUT.relative_to(ROOT)}')


if __name__=='__main__':
    main()
