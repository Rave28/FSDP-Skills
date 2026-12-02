"""Independent stdlib readback for the restricted score.py export, not a general MIDI parser."""
import json, struct, sys, tempfile, unittest
from fractions import Fraction
from pathlib import Path
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import score
ROOT=Path(__file__).resolve().parents[1]


def read_restricted_midi(raw):
    # Only the format-1, explicit-status, constant-tempo subset produced by score.py.
    if raw[:4]!=b'MThd' or len(raw)<14: raise ValueError('invalid header')
    size,fmt,ntracks,ticks=struct.unpack('>IHHH',raw[4:14])
    if size!=6 or fmt!=1 or ticks!=480: raise ValueError('unsupported header')
    p=14; tracks=[]; tempos=[]
    for _ in range(ntracks):
        if raw[p:p+4]!=b'MTrk' or p+8>len(raw): raise ValueError('missing track')
        size=int.from_bytes(raw[p+4:p+8],'big'); p+=8
        end=p+size
        if end>len(raw): raise ValueError('truncated track')
        tick=0; notes=[]; ended=False
        def vlq():
            nonlocal p
            v=0
            for i in range(4):
                if p>=end: raise ValueError('truncated vlq')
                x=raw[p];p+=1;v=(v<<7)|(x&127)
                if not x&128:return v
            raise ValueError('oversize vlq')
        while p<end:
            tick+=vlq()
            if p>=end:raise ValueError('missing status')
            st=raw[p];p+=1
            if st==255:
                if p>=end:raise ValueError('missing meta type')
                kind=raw[p];p+=1;length=vlq()
                if p+length>end:raise ValueError('truncated meta')
                value=raw[p:p+length];p+=length
                if kind==0x51:
                    if length!=3 or tick!=0:raise ValueError('unsupported tempo')
                    tempos.append(int.from_bytes(value,'big'))
                elif kind==0x2f:
                    if length or p!=end:raise ValueError('invalid end of track')
                    ended=True
            elif st&0xf0 in (0x80,0x90):
                if p+2>end:raise ValueError('truncated note')
                key,vel=raw[p:p+2];p+=2
                notes.append((tick,'on' if st&0xf0==0x90 and vel else 'off',key))
            elif st&0xf0==0xc0:
                if p>=end:raise ValueError('truncated program')
                p+=1
            else:raise ValueError('unsupported status')
        if not ended:raise ValueError('missing end of track')
        tracks.append({'end_tick':tick,'notes':notes})
    if p!=len(raw) or len(tempos)!=1 or not tempos[0]:raise ValueError('invalid closure')
    return {'ticks_per_quarter':ticks,'tempo_us_per_quarter':tempos[0],'tracks':tracks}


def check_exports(data,out):
    model=score.validate(data)
    score.export(data,out)
    xml=ET.parse(Path(out)/'score.musicxml').getroot(); midi=read_restricted_midi((Path(out)/'score.mid').read_bytes())
    assert xml.tag=='score-partwise' and len(xml.findall('part'))==len(model['parts'])
    assert len(midi['tracks'])==len(model['parts'])+1
    assert midi['tempo_us_per_quarter']==round(Fraction(60000000,model['tempo']))
    total=model['bars']*model['length']
    for part,xpart,track in zip(model['parts'],xml.findall('part'),midi['tracks'][1:]):
        expected=[];pos=0
        assert len(xpart.findall('measure'))==len(part['measures'])
        for bar,measure in zip(part['measures'],xpart.findall('measure')):
            notes=measure.findall('note');assert len(notes)==len(bar)
            for (pitch,duration),note in zip(bar,notes):
                assert int(note.findtext('duration'))==duration*8
                assert (note.find('rest') is not None)==(pitch is None)
                ticks=int(duration*480)
                if pitch is not None:
                    step,alter,octave,key=score.pitch(pitch)
                    assert note.findtext('pitch/step')==step
                    assert int(note.findtext('pitch/alter','0'))==alter
                    assert int(note.findtext('pitch/octave'))==octave
                    expected.extend([(pos,'on',key),(pos+ticks,'off',key)])
                pos+=ticks
        assert track['notes']==expected and track['end_tick']==pos==total*480
    return Fraction(total*midi['tempo_us_per_quarter'],1000)


def original_cue():
    # Authored neutral two-note motif with explicit final silence, no borrowed melody.
    return {'title':'Two marks and a silence','meter':[4,4],'tempo':120,'parts':[{'name':'Cue','range':[48,84],'clef':'G','program':0,'velocity':60,'measures':[[['C4','1'],['E4','1'],[None,'2']]]}]}


class ExportClock(unittest.TestCase):
    def test_original_examples_independent_readback(self):
        for name in ('theme','lantern','shadow'):
            with tempfile.TemporaryDirectory() as d:
                data=json.loads((ROOT/'examples'/f'{name}.json').read_text()); self.assertGreater(check_exports(data,d),0)
    def test_trailing_silence_is_part_of_cue(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(check_exports(original_cue(),d),2000)
            r=read_restricted_midi((Path(d)/'score.mid').read_bytes())['tracks'][1]
            self.assertEqual(r['notes'][-1][0],960); self.assertEqual(r['end_tick'],1920)
    def test_encoded_clock_is_not_exact_unrounded_tempo(self):
        data=original_cue();data['tempo']=88
        with tempfile.TemporaryDirectory() as d:
            ms=check_exports(data,d)
        self.assertEqual(ms,Fraction(340909,125));self.assertNotEqual(ms,Fraction(240000,88))
        self.assertGreater(ms,2727);self.assertLessEqual(ms,2728)
    def test_truncated_export_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            score.export(original_cue(),d); raw=(Path(d)/'score.mid').read_bytes()
        with self.assertRaises(ValueError):read_restricted_midi(raw[:-1])

if __name__=='__main__':unittest.main()
