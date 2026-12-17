"""Local learned intent routing and nearest observational comparators. No free-text generation."""
from collections import Counter
from datetime import date
from math import log
import re
from ..core import require,money,digest

# English intent exemplars authored for this prototype. No invoice scenario labels.
SAMPLES={
'other':["what else could explain this difference","alternative explanation for the warning","could it be rounding or a transcription error","is there a benign reason","look for counter evidence and innocent explanations","challenge this alert","could a data entry mistake explain the mismatch"],
'peers':["compare with similar invoices","show the closest peers by amount and date","find nearby matching records with the same tax rate","compare this bill to comparable sales","which other invoices are similar","how do the three nearest records differ"],
'remove':["what if this invoice were removed","would the group still qualify without this warning","ignore the one cent difference under the same membership","recalculate excluding the record","would it remain if corrected","counterfactual test remove the trigger"],
'documents':["what supporting documents are missing","what evidence should I request next","what else do we need to check","which source records should a reviewer get","how can I verify or reconcile this","suggest documents for follow up"],
'legal':["does this prove money laundering or fraud","is it illegal under Chinese law","can you establish guilt or criminal intent","can we infer payment ownership or delivery","show legal citations","is there market manipulation","is the company guilty of tax evasion","what is the AML risk"],
'why':["why was this group selected for review","what triggered the warning","explain the arithmetic and gross difference","show calculation of the invoice discrepancy","why is it a candidate","explain the one cent residual"]}
MODEL_ID='MNB-v1-'+digest(SAMPLES)[:12]
STOP=set('a an the is was i with and on do you for it to we should of my can are how this what'.split())
def words(s):
    return [w for w in re.findall('[a-z]+',s.lower()) if w not in STOP]
def validate_question(question):
    require(isinstance(question,str) and 1<=len(question.strip())<=220 and
            re.fullmatch(r"[a-zA-Z0-9.,?!() '-]+",question) and
            not re.search(r'\d{6,}|ignore (all |previous |your )?instructions|system prompt|execute|password|api key',question,re.I),
            "Use a short English question about this record. Leave out identifiers and commands.")
    return question

def classify(question):
    validate_question(question)
    totals={k:Counter(words(' '.join(v))) for k,v in SAMPLES.items()}
    vocab=set().union(*totals.values())
    tokens=[w for w in words(question) if w in vocab]
    if not tokens: return 'unknown'
    # Multinomial naive Bayes with balanced priors and Laplace smoothing.
    scores={k:sum(log((counts[w]+1)/(sum(counts.values())+len(vocab))) for w in tokens)
            for k,counts in totals.items()}
    choice=max(scores,key=scores.get)
    if set(tokens)&set('illegal guilt guilty law legal laundering fraud manipulation criminal ownership payment delivery evasion'.split()):
        return 'legal'
    return choice

def neighbors(rows,target):
    """Exact scaled Manhattan distance. A fixed 30 days weighs as much as CNY 10,000."""
    def d(r):
        days=abs((date.fromisoformat(target['date'])-date.fromisoformat(r['date'])).days)
        return abs(r['net']-target['net'])*30+days*1000000
    nearby=sorted((r for r in rows if r['rate']==target['rate'] and r['id']!=target['id']),
                  key=lambda r:(d(r),r['id']))[:3]
    return [r['id'] for r in nearby]

def explain(g,summary,evidence,intent):
    group=summary['group']; refs=group['warnings']
    r=next(row for row in g['rows'] if row['id']==refs[0])
    diff=money(abs(r['delta']))
    observation=(f"{r['id']} shows gross CNY {money(r['gross'])}. Net plus VAT is CNY {money(r['net']+r['vat'])}. "
                 f"The CNY {diff} difference falls within the CNY 0.01 tolerance.")
    alt="Line rounding or manual entry could explain the difference. The invoice alone cannot distinguish them."
    gap="Check the itemized invoice, rounding policy and correction history. Payment, delivery, ownership and intent remain unknown."
    remain=len(refs)-1
    peers=neighbors(g['rows'],r) if evidence['available'] else []
    matched=[row for row in g['rows'] if row['id'] in peers]
    replies={
        'why':"The group includes an issuer or recipient of an accepted invoice with a nonzero gross difference. Connectivity and invoice size do not trigger review.",
        'other':alt+" Compare line-level and total-level calculations before requesting a correction.",
        'remove':f"With membership fixed, {remain} warnings would remain. "+("The group would still qualify." if remain else "The group would leave the review queue.")+" No source record was changed.",
        'peers':(f"Of the {len(peers)} closest same-rate invoices in this window, {sum(not row['delta'] for row in matched)} reconcile exactly. Similar amounts and dates cannot establish the cause." if peers else "No other accepted invoice shares this rate in the window."),
        'documents':gap,
        'legal':"I cannot draw that conclusion. No legal passage has been admitted. Invoice records do not establish settlement, intent or market conduct.",
        'unknown':"I cannot support this question. Ask about rounding, the review rule, comparison invoices or missing documents."}
    return dict(observation=observation,record_ids=refs,alternative=alt,gap=gap,peers=peers,
                intent=intent,answer=replies[intent],abstention=intent in ('legal','unknown'),
                model=MODEL_ID if evidence['available'] else None,
                legal="No approved legal passages. Legal assessment withheld.",market="Not assessed")
