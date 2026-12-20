"""Optional local Windows/CUDA narration adapter for CosyVoice-300M."""
import argparse,sys,os,shutil,json,tempfile
from pathlib import Path
from demo import check, ff, FF

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("project",type=Path)
parser.add_argument("output",type=Path)
parser.add_argument("--runtime",required=True,type=Path)
parser.add_argument("--reference",required=True,type=Path)
parser.add_argument("--transcript",required=True,type=Path)
opt=parser.parse_args()
R=opt.runtime.resolve()
M=R/"models"
ref=opt.reference.resolve()
prompt=opt.transcript.read_text("utf-8-sig").strip()
spec=json.loads(opt.project.read_text("utf-8-sig"))
out=opt.output.resolve()
check(prompt and ref.is_file() and not out.exists(),"请检查参考音频、逐字稿和新输出目录")
check((M/'CosyVoice-300M/cosyvoice.yaml').is_file(),"需要已有的 CosyVoice-300M 环境")
check(shutil.which(FF),"请先配置 FFmpeg")
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',
                  OMP_NUM_THREADS='4',NUMBA_NUM_THREADS='4',TOKENIZERS_PARALLELISM='false',
                  PATH=str(Path(shutil.which(FF)).parent)+os.pathsep+os.environ['PATH'])
import torch,numpy as np, soundfile as sf,re,random,logging
from hyperpyyaml import load_hyperpyyaml
sys.path[:0]=[str(R/'CosyVoice-main'),str(next(R.glob('Matcha-TTS-*/')))]
from cosyvoice.cli.model import CosyVoiceModel
from cosyvoice.cli.frontend import CosyVoiceFrontEnd
torch.set_num_threads(4)
logging.getLogger().setLevel(logging.WARNING)
modeldir=M/'CosyVoice-300M'
cfg=(modeldir/'cosyvoice.yaml').read_text('utf-8')
# Only construct inference modules. No training datasets or remote frontends.
params=load_hyperpyyaml('sample_rate: 22050\nget_tokenizer:'+cfg.split('get_tokenizer:',1)[1].split('allowed_special:')[0]+'feat_extractor:'+cfg.split('feat_extractor:',1)[1].split('compute_fbank:')[0])

check(torch.cuda.is_available(),'此可选适配器需要 CUDA')
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'ref.wav'
    ff('-i',ref,'-af','highpass=f=70,lowpass=f=10400,aresample=22050','-ac',1,path)
    front=CosyVoiceFrontEnd(params['get_tokenizer'],params['feat_extractor'],str(modeldir/'campplus.onnx'),str(modeldir/'speech_tokenizer_v1.onnx'))
    conditioning=front.frontend_zero_shot('你好。',prompt,str(path),22050,'')
front.spk2info['speaker']=conditioning
del front.speech_tokenizer_session,front.campplus_session
import gc
gc.collect()
print('reference encoded',flush=True)
torch.set_default_dtype(torch.float32)
params=load_hyperpyyaml(cfg.split('# processor functions')[0])
torch.set_default_dtype(torch.float32)
print('constructed')
model=CosyVoiceModel(params['llm'],params['flow'],params['hift'],fp16=False)
for name in ('llm','flow','hift'):
    print(name,flush=True)
    module=getattr(model,name)
    weights=torch.load(modeldir/(name+'.pt'),map_location='cpu',weights_only=True,mmap=True)
    module.load_state_dict({k.replace('generator.',''):v for k,v in weights.items()},assign=True)
    del weights
    module.float()
    module.to('cuda').eval()
sr=22050
print('CosyVoice zero-shot ready',flush=True)
def synth(line,seed):
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    speech=line
    args=front.frontend_zero_shot(speech,prompt,'',sr,'speaker')
    wav=np.concatenate([x['tts_speech'].squeeze().numpy() for x in model.tts(**args)])
    if len(wav)<sr*.4 or not np.isfinite(wav).all():return None
    active=np.flatnonzero(abs(wav)>max(.0015,.022*abs(wav).max()))
    if len(active)<200: return None
    wav=wav[max(0,active[0]-1600):active[-1]+3000].copy()
    wav[:200]*=np.linspace(0,1,200);wav[-200:]*=np.linspace(1,0,200)
    wav*=min(.87/max(abs(wav)),.112/(np.mean(wav**2)**.5))
    return wav

out.mkdir(parents=True)
for i,scene in enumerate(spec['scenes']):
    scene['source']=str((opt.project.parent/scene['source']).resolve())
    if scene.get('audio'):
        scene['audio']=str((opt.project.parent/scene['audio']).resolve())
        continue
    for seed in (288,417,921):
        wav=synth(scene.get('say') or scene['text'],seed+i)
        if wav is not None: break
    check(wav is not None, f'第 {i+1} 段未生成有效语音，请检查参考音频和逐字稿，或改用现成旁白。')
    scene['audio']=f'{i+1:03d}.wav'
    sf.write(out/scene['audio'],wav,sr)
(out/'project.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2),'utf8')
print(out/'project.json')
