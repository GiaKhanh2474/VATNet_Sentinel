import re
import unicodedata
from ..core import uid,now,require

def decision(action,text,ack,snapshot,history):
    require(action in ('REQUEST_MORE_EVIDENCE','CLOSE_REVIEW') and ack is True,
            "Choose a decision and acknowledge the evidence limits.")
    require(isinstance(text,str) and 1<=len(text)<=4096 and len(re.findall('[A-Za-z]',text))>=4,
            "Enter a meaningful English rationale, up to 4,096 characters.")
    value=unicodedata.normalize('NFC',text.strip())
    require(not re.search(r'[<>@\x00-\x08\x0b-\x1f]|https?://|\d{7,}|\+\d[\d -]{7,}|\bguilty\b|confirmed (?:fraud|crime)|laundering confirmed|criminal company',value,re.I),
            "Remove contact data, markup and allegations. Keep the rationale limited to the fictional records.")
    return dict(id=uid(),version=len(history)+1,prior=history[-1]['id'] if history else None,at=now(),
                snapshot=snapshot,action=action,rationale=value)
