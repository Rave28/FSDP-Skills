"""Public synthetic cross-owner checks of actual helper handoffs; no field claim."""
import copy, hashlib, json, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];S=ROOT/'skills' if (ROOT/'skills').is_dir() else ROOT/'selected'
R='research-to-application-compiler';P='physical-prototyping-fabrication';C='procedural-craft-and-pattern-design';M='multi-format-deliverable-production';D='csv-data-summarizer'
def digest(b):return hashlib.sha256(b).hexdigest()
def anchor_hash(v):return digest(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def read(p):return json.loads(Path(p).read_text())
class ApplicationChain(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.t=Path(self.tmp.name)
    def write(self,n,v):p=self.t/n;p.write_text(json.dumps(v));return p
    def cmd(self,n,script,*args):return subprocess.run([sys.executable,'-B',str(S/n/script),*map(str,args)],capture_output=True,text=True)
    def run_json(self,n,script,*args):
        r=self.cmd(n,script,*args);self.assertEqual(r.returncode,0,r.stdout+'\n'+r.stderr);return json.loads(r.stdout)
    def instrument(self,now,cal):
        d=read(S/R/'examples/fiducial-wide-band.json');d['configuration']=now
        for row in d['readings']:row['configuration']=now
        d['expected_calibration_id']='cal-1';d['reference_calibration']={'id':'cal-1','configuration':cal,'unit':'mm','length_bounds':[39,41]}
        return self.run_json(R,'scripts/fiducial_instrument.py',self.write('measure.json',d))
    def test_design_revision_invalidates_only_affected_checks(self):
        old=self.run_json(P,'scripts/build_packet.py','build',S/P/'examples/paper-kit.json',self.t/'r1');new=self.run_json(P,'scripts/build_packet.py','build',S/P/'examples/paper-kit-r2.json',self.t/'r2')
        a=old['checks']['scale-check']['signature'];b=new['checks']['scale-check']['signature'];self.assertNotEqual(a,b)
        self.assertEqual(old['checks']['tag-check']['signature'],new['checks']['tag-check']['signature'])
        self.assertEqual(self.instrument(a,a)['status'],'UNRESOLVED_BAND')
        self.assertEqual(self.instrument(b,a)['status'],'RECALIBRATE_REQUIRED')
    def test_disturbance_epoch_invalidates_old_calibration(self):
        d=read(S/P/'examples/repair-campaign.json');a=self.run_json(P,'scripts/repair_campaign.py',self.write('campaign.json',d))['state_now']
        d['kits'][0]['protect']=[]
        for op in d['access']['operations']:
            if op['part']=='scale':op['absent']=['tag']
        d['horizon']=6;d['history']=[{'received':['S1'],'action':'replace/A/scale/S1','report':None}]
        b=self.run_json(P,'scripts/repair_campaign.py',self.write('repair.json',d))['state_now']
        self.assertEqual(a['installed']['A']['tag'],b['installed']['A']['tag']);self.assertNotEqual(a['check_bindings']['A/tag-check'],b['check_bindings']['A/tag-check'])
        self.assertEqual(b['checks']['A/tag-check'],'UNTESTED');self.assertEqual(self.instrument(b['check_bindings']['A/tag-check'],a['check_bindings']['A/tag-check'])['status'],'RECALIBRATE_REQUIRED')
    def test_inspection_packet_is_not_observed_data(self):
        dest=self.t/'kit';self.run_json(P,'scripts/build_packet.py','build',S/P/'examples/paper-kit.json',dest)
        schema=self.write('schema.json',{'key':['check_id'],'columns':{'check_id':{'kind':'identifier'},'result':{'kind':'category'}}})
        r=self.run_json(D,'analyze.py',dest/'INSPECTION.csv','--schema',schema,'--json');self.assertEqual(r['rows'],2);self.assertEqual(r['columns']['result']['missing'],2);self.assertEqual(r['columns']['result']['counts'],{})
    def test_unit_label_rejection_on_handoff(self):
        r=self.instrument('current','current');self.assertEqual(r['interval'],['3861/200','4141/200']);p=self.t/'bounds.csv';p.write_text('bound,value,unit\nlower,19.305,mm\nupper,20.705,mm\n')
        schema=self.write('unit-schema.json',{'columns':{'value':{'kind':'number','unit':'mm','unit_column':'unit'}},'key':['bound']})
        v=self.run_json(D,'analyze.py',p,'--schema',schema,'--json');self.assertEqual(v['columns']['value']['numeric']['min'],r['interval'][0]);self.assertEqual(v['columns']['value']['numeric']['max'],r['interval'][1])
        p.write_text(p.read_text().replace('upper,20.705,mm','upper,20.705,cm'));self.assertNotEqual(self.cmd(D,'analyze.py',p,'--schema',schema,'--json').returncode,0)
    def test_actual_export_parent_identity(self):
        src=S/C/'examples/ribbon-variants.json';dest=self.t/'pattern';p=self.cmd(C,'scripts/export_pattern.py',src,dest);self.assertEqual(p.returncode,0,p.stderr)
        m=read(dest/'export-manifest.json');ledger=read(dest/'pattern-ledger.json');self.assertEqual(m['source_sha256'],digest(src.read_bytes()));self.assertEqual(m['files']['pattern-ledger.json'],digest((dest/'pattern-ledger.json').read_bytes()))
        anchor={'state':'synthetic offered grammar','value':ledger['variants']['1']['cycle_lengths']};nodes=[{'id':'ledger','format':'json','reads':['cycles'],'shows':['cycles'],'parents':[],'required':True},{'id':'pattern','format':'svg','reads':['cycles'],'shows':[],'parents':['ledger'],'required':True}]
        contract=self.write('contract.json',{'anchors':{'cycles':anchor},'nodes':nodes});receipt={'ledger':{'sha256':m['files']['pattern-ledger.json'],'inputs':{'cycles':anchor_hash(anchor)},'parents':{},'observations':{'cycles':{'value':anchor,'locator':'pattern-ledger.json variants.1.cycle_lengths'}}},'pattern':{'sha256':m['files']['ribbon-1-loops.svg'],'inputs':{'cycles':anchor_hash(anchor)},'parents':{'ledger':m['files']['pattern-ledger.json']},'observations':{}}}
        self.assertEqual(self.run_json(M,'scripts/production.py','audit',contract,self.write('receipts.json',receipt))['status'],'DECLARED_HANDOFFS_MATCH')
        # A revised actual parent byte snapshot can preserve the same claim value.
        revised=(dest/'pattern-ledger.json').read_bytes()+b'\n';self.assertEqual(json.loads(revised),ledger);receipt['ledger']['sha256']=digest(revised)
        self.assertEqual(self.run_json(M,'scripts/production.py','audit',contract,self.write('receipts.json',receipt))['nodes']['pattern']['status'],'STALE_INPUT')
if __name__=='__main__':unittest.main()
