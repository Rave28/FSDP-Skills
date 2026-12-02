"""Project only the declared display view. Never export internal review metadata."""
import hashlib,json
from collection import solve
from input_util import cli

def export(d):
    full=solve(d)
    # No full-catalog digest, count, restricted IDs, or internal review in this object.
    view={'schema':'collection-display-preview-v1','context':full['context'],'display_preview':full['display_preview'],'authority':'PREVIEW_ONLY_NOT_PUBLICATION','scope':'Declared eligible labels and media locators only; no authentication, legal reuse grant, actual publication or comprehensive privacy guarantee.'}
    view['display_sha256']=hashlib.sha256(json.dumps(view,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
    return view
if __name__=='__main__':cli(export)
