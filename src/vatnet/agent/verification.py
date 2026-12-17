from .explanation import explain
from ..analytics.candidates import summarize_group
from ..evidence.retrieval import retrieve_evidence
from ..core import require,digest

def verify_explanation(data,graph,summary,evidence,claim,profile,run_id):
    """Reconcile a bounded rendering against source rows and independently check all sums."""
    group=summary['group']
    require(group['id'] in graph['candidates'] and group in graph['groups'])
    m=set(group['members'])
    window=[r for r in data['records'] if graph['start']<=r['date']<=graph['end']]
    require(window==graph['rows'] and data['manifest']['synthetic_only'])
    involved=[r for r in window if {r['s'],r['b']}&m]
    flagged=sorted(r['id'] for r in involved if abs(r['gross']-r['net']-r['vat'])==1)
    require(flagged and flagged==claim['record_ids']==group['warnings'])
    require(group['net']==sum(r['net'] for r in involved) and group['count']==len(involved))
    require(summary==summarize_group(graph,group) and sorted(r['id'] for r in involved)==summary['records'])
    require(evidence==retrieve_evidence(data,summary,profile) and not evidence['legal_citations'])
    if profile=='local':
        require(evidence['available'] and sorted(d['id'] for d in evidence['records'])==flagged)
    require(claim==explain(graph,summary,evidence,claim['intent']) and claim['gap'] and claim['alternative'])
    return dict(run_id=run_id,analysis_key=graph['key'],candidate_id=group['id'],
                status='VERIFIED_WITH_ABSTENTIONS' if evidence['available'] else 'DETERMINISTIC_ONLY',
                summary=summary,evidence=evidence,claim=claim)
