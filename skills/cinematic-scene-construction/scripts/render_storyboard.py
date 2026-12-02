"""Write HTML or subtitle text to stdout, with no external media fetch."""
import sys
from pathlib import Path
from scene_cut import solve,render_html,render_srt
from input_util import loads,need
if __name__=='__main__':
    try:
        need(len(sys.argv) in (2,3),'usage: render_storyboard.py input.json [cut_id_for_srt]')
        r=solve(loads(Path(sys.argv[1]).read_text(encoding='utf-8')))
        print(render_html(r) if len(sys.argv)==2 else render_srt(r['cuts'][sys.argv[2]]),end='\n')
    except (ValueError,KeyError,TypeError,OSError) as e:
        print('INVALID_INPUT: '+str(e),file=sys.stderr);sys.exit(2)
