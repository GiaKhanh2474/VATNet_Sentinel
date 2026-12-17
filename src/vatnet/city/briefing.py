"""Record-linked plain language, possible alternatives and document checks."""
import time
from ..core import require,money
from .patterns import TITLES,explainable_rows,day

PLAY={
'loop':(
    'Circular invoicing',
    'Several sales may describe the same goods. One possibility is that paperwork has created apparent turnover without separate deliveries. A VAT carousel would also require evidence about tax declarations and remittance that this file does not contain.',
    'A return, buyback, equipment rental or reused lot code can create a similar route.',
    ['Confirm that the lot code identifies the same physical batch across sellers. Compare product serials and quantities.',
     'Match each leg to a dispatch note and a receiving record. Check the return leg first.',
     'Look for a buyback agreement, credit note or return authorization. Record which transfer remains unexplained.'],
    'For each leg, request the original order, dispatch and receipt records, plus any return or buyback agreement.',
    'If separate deliveries or a documented return explain the route, record the reconciliation. If a leg remains unsupported, identify it for an authorized second review.'),
'repeat':(
    'Possible duplicate billing',
    'One obligation may have been billed more than once. Two invoice numbers alone cannot show that the buyer paid twice or claimed a duplicate credit.',
    'The second entry could replace a cancelled invoice, cover another delivery, or represent an agreed instalment.',
    ['Check original invoice numbers, cancellation messages, credit notes and the reissue history.',
     'Compare order lines, service periods and proof of receipt for each charge.',
     'Ask the authorized reviewer to check whether both charges remain outstanding or were posted against the same obligation.'],
    'Request the source invoices, purchase order, delivery confirmations and correction history for both charges.',
    'Document a valid replacement or separate obligation if found. If both entries still refer to one obligation, send the matched pair for an independent reconciliation.'),
'price':(
    'Possible overbilling or underbilling',
    'The invoice and the supplied contract price imply different values. One possibility is a misstated trade value. A contract reference can be outdated, and this comparison cannot establish a market price.',
    'An amended price, freight, tiered discount, currency conversion or different unit of measure may explain the gap.',
    ['Check currency, unit size, quantity and whether both prices exclude VAT.',
     'Match the invoice date to the signed price schedule, amendments, discounts and freight terms.',
     'Recalculate the expected amount and document the remaining difference after agreed adjustments.'],
    'Request the effective price schedule, amendments, item specifications and an itemized invoice.',
    'If the signed terms reconcile the amount, record the adjustment. Otherwise ask a pricing specialist to verify the remaining gap.'),
'short':(
    'Possible billing for undelivered units',
    'The recorded receipt covers at most half the invoiced quantity. Overstated volume is one explanation. A receipt entry alone cannot establish what actually arrived.',
    'Partial deliveries, delayed receipt entry, rejection or an agreed advance invoice can leave a temporary shortfall.',
    ['Check whether the receipt is final and covers the same item, package size and order line.',
     'Match open deliveries, acceptance certificates, returns and credit notes to the billed quantity.',
     'Reconcile outstanding units with the agreed delivery schedule and note the date of the last check.'],
    'Request the order, itemized delivery schedule, signed receipts and any partial acceptance or return records.',
    'If completion is pending, set a follow-up date in the approved case process. If a final shortfall remains, refer the quantity reconciliation for review.'),
'new':(
    'Possible use of a short-lived invoicing company',
    'A new company issuing many invoices to several buyers may warrant a capacity check. Registration age and volume cannot establish whether the business has staff, stock or genuine customers.',
    'A spin-off, migrated customer book or pre-existing contracts may account for a rapid launch.',
    ['Confirm the registration date and whether business operations predate incorporation.',
     'Select early and late invoices and match them to orders, acceptance or delivery evidence.',
     'Compare documented capacity and any transferred contracts with the timing and volume of work.'],
    'Request registration details, business transfer agreements and a sample of orders with evidence of fulfilment.',
    'Document any commercial basis for the early volume. Refer only specific unresolved capacity or delivery questions for authorized review.'),
'relay':(
    'Possible pass-through invoicing',
    'Different intermediaries repeatedly appear between the same endpoints. A chain may add invoices without adding a commercial service. The two-step paths alone do not establish common ownership or movement of money.',
    'A distributor rotation, freight consolidation, regional agency agreement or subcontracting can explain the changes.',
    ['Verify that each pair of records refers to the same product and lot across both sellers.',
     'Identify the contracted role of each intermediary, including custody, transport, warranty or financing.',
     'Compare the first and last routes to dated agreements and verify who acknowledged delivery.'],
    'Request the distribution agreements and custody or service records for the three displayed routes.',
    'Document each supported commercial role. If one remains unclear, ask a second reviewer to compare that route with the others.'),
'cent':(
    'Invoice arithmetic check',
    'This small difference is useful for reconciling records. A single cent gives no basis for inferring criminal conduct.',
    'Line-by-line rounding, a transcription error or an export conversion can produce this difference.',
    ['Recalculate net plus VAT and compare it with the original invoice total.',
     'Check how line amounts were rounded and whether the export rounded again.',
     'Look for an adjustment or corrected invoice and record any unresolved difference.'],
    'Request the original itemized invoice, rounding policy and any correction note.',
    'If rounding explains the difference, document it. Send unresolved arithmetic discrepancies to the data owner for correction.'),
}
STATUS={'open':'Not checked','matched':'Consistent','missing':'Unavailable','conflict':'Still inconsistent'}
def detail(w,key):
    if not key:return None
    card=w.patterns.cards[key];kind=card['kind'];ctx=card['context']
    require(w.selected in card['groups'])
    with w.connection() as db:
        rows=explainable_rows(w,db,card['seqs'])
        a=rows[0];last=rows[-1]
        amount=lambda val:w.meta['currency']+' '+money(val)
        require(len(rows)==len(set(card['seqs'])))
        facts=[];label='Source invoices';basis=''
        if kind in ('loop','repeat'):
            require(all((x['lot'],x['item'],x['qty'])==(a['lot'],a['item'],a['qty']) for x in rows))
            facts=[['Lot',a['lot']],['Item',a['item']],['Units per invoice',f"{a['qty']:,}"]]
        if kind=='loop':
            span=day(last['date'])-day(a['date'])
            require(3<=len(rows)<=12 and len({x['s'] for x in rows})==len(rows) and last['b']==a['s'] and span<=30)
            require(all(x['b']==y['s'] and x['date']<y['date'] for x,y in zip(rows,rows[1:])))
            obs=f"{a['s']} billed {a['b']} for {a['qty']:,} units. {span} days later, {last['s']} billed {a['s']} for the same item, quantity and lot. The invoice trail links {len(rows)} companies."
            basis='The complete set of matching rows forms one closed route with 3–12 distinct sellers on increasing dates within 30 days.'
            label='Follow the lot in date order'
        elif kind=='repeat':
            require(len(rows)==2 and a['s']==last['s'] and a['b']==last['b'] and a['net']==last['net'] and 0<=day(last['date'])-day(a['date'])<=30)
            obs=f"{a['s']} billed {a['b']} twice for {amount(a['net'])} net each time. The item, quantity and lot reference match."
            basis='Two different invoice IDs share the seller, buyer, lot, item, quantity and net amount within 30 days. The first matching pair is shown.'
            label='Compare the two charges'
        elif kind=='price':
            base=a['unit']*a['qty'];gap=a['net']-base
            require(base>0 and 4*abs(gap)>=base)
            obs=f"{a['qty']:,} units at {amount(a['unit'])} give {amount(base)} before VAT. {a['s']} invoiced {amount(a['net'])}, {abs(gap)*100/base:.1f}% {'above' if gap>0 else 'below'} that value."
            basis='The absolute gap reaches 25% of quantity times the supplied contract unit price. The comparison uses pre-tax amounts.'
            facts=[['Contract total',amount(base)],['Invoice net',amount(a['net'])],['Signed gap',amount(gap)]]
        elif kind=='short':
            require(a['qty']>0 and 0<=a['ack']*2<=a['qty'])
            obs=f"{a['s']} billed {a['b']} for {a['qty']:,} units. The file records {a['ack']:,} acknowledged units, leaving {a['qty']-a['ack']:,} to reconcile."
            basis='Acknowledged units are half the invoiced quantity or less. A blank receipt field never counts as zero.'
            facts=[['Billed',str(a['qty'])],['Acknowledged',str(a['ack'])],['Gap',str(a['qty']-a['ack'])]]
        elif kind=='new':
            count,buyers,net=db.execute("""select count(*),count(distinct b),sum(net) from ledger where reason is null
                and s=? and dt between ? and ? and dt>=? and dt<=date(?, '+59 days')""",
                 (w.bycode[a['s']],*w.dates,a['registered'],a['registered'])).fetchone()
            require(count==ctx['count'] and buyers==ctx['buyers'] and money(net)==ctx['net'] and count>=20 and buyers>=3)
            obs=f"{a['s']} registered on {a['registered']}. This window contains {count:,} invoices to {buyers:,} buyers in the first 60 days, totaling {amount(net)} before VAT."
            basis='The seller issued at least 20 invoices to at least three buyers during days 1–60, including its registration date. Only the current window is counted.'
            facts=[['Invoices',str(count)],['Buyers',str(buyers)],['Invoiced net',amount(net)]]
            label='First three and last invoice in this count'
        elif kind=='relay':
            require(len(rows)==6 and ctx['middles']>=3 and ctx['span']>=30 and len({x['b'] for x in rows[::2]})==3)
            for x,y in zip(rows[::2],rows[1::2]):
                require(x['s']==a['s'] and x['b']==y['s'] and y['b']==last['b'] and 0<day(y['date'])-day(x['date'])<=7)
                require((x['lot'],x['item'],x['qty'])==(y['lot'],y['item'],y['qty']))
            obs=f"Invoice routes link {a['s']} to {last['b']} through {ctx['middles']} different middle companies. The first appearances of these intermediaries span {ctx['span']} days."
            basis='At least three intermediaries each connect the same endpoints for three or more lots. Each second bill follows within seven days. First appearances span at least 30 days.'
            facts=[['First seller',a['s']],['Intermediaries',str(ctx['middles'])],['Last buyer',last['b']]]
            label='Three example routes, two invoices each'
        else:
            require(kind=='cent' and a['gross']-a['net']-a['vat']==a['delta'] and abs(a['delta'])==1)
            obs=f"{a['id']} records {amount(a['gross'])} gross. Net plus VAT is {amount(a['net']+a['vat'])}. The difference is {amount(a['delta'])}."
            basis='The recorded total minus net and VAT is exactly one cent above or below zero.'
            facts=[['Net plus VAT',amount(a['net']+a['vat'])],['Recorded gross',amount(a['gross'])],['Signed gap',amount(a['delta'])]]
        motif,meaning,alternative,steps,request,next_review=PLAY[kind]
        notes=[]
        if kind in ['loop','repeat','relay','short','price']:
            blanks=sum(x.get('ack') is None for x in rows)
            if blanks:notes.append(f"Receipt quantities are missing on {blanks} of {len(rows)} displayed invoices. Missing data cannot establish non-delivery.")
        if any(w.gid[w.bycode[x[k]]]!=w.selected for x in rows for k in ('s','b')):
            notes.append('The trail crosses a group boundary. Group totals cover only invoices involving this group. The trail follows the linked records further.')
        return dict(key=key,kind=kind,title=TITLES[kind],observation=obs,basis=basis,facts=facts,context=ctx,
           trace=rows,trace_label=label,motif=motif,meaning=meaning,alternative=alternative,steps=steps,
           request=request,next=next_review,limits=notes,group=w.selected)

def next_action(g,checks):
    if not g:return 'No case selected. Check the available fields and date range.'
    for idx,st in enumerate(checks):
        if st=='open':return g['steps'][idx]
    if 'conflict' in checks:return 'Describe the remaining inconsistency and seek an authorized second review. Keep the source references with the note.'
    if 'missing' in checks:return 'Record what remains unavailable and request it through your approved process. Leave the explanation open.'
    return 'Record how the documents reconcile the signal. A reviewer can close this example and retain the explanation.'

