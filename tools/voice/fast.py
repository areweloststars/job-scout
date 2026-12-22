# Qwen3-TTS CustomVoice(Sohee) CPU 묶음 생성: 줄마다 자리가 비면 다음 글을 바로 채워 넣는다(continuous batching).
# 모델 코드(qwen_tts/core/models/modeling_qwen3_tts.py)의 talker와 code predictor를 정적 캐시로 다시 쓴 것. 값은 같은 가중치에서 온다.
import json,sys,time,os,torch,torch.nn.functional as F
from safetensors.torch import load_file
mk=torch.ops.mkldnn
class Lin:
    def __init__(s,w,b=None,B=32): s.w=mk._reorder_linear_weight(w.contiguous(),B); s.b=b
    def __call__(s,x): return mk._linear_pointwise(x,s.w,s.b,'none',[],'')
def rms(x,w,eps=1e-6):
    f=x.float(); return (f*torch.rsqrt(f.pow(2).mean(-1,keepdim=True)+eps)).to(x.dtype)*w
def rot(x): a,b=x.chunk(2,-1); return torch.cat((-b,a),-1)
class Stack:  # Qwen3 층들(정적 KV 캐시)
    def __init__(s,sd,pre,n,B,T,heads=16,kv=8,hd=128,theta=1e6):
        s.n,s.B,s.T,s.h,s.kv,s.hd=n,B,T,heads,kv,hd; g=lambda k: sd[f'{pre}.{k}']
        s.L=[]
        for i in range(n):
            p=f'layers.{i}.'; s.L.append({k:Lin(g(p+f'self_attn.{k}_proj.weight'),B=B) for k in 'qkvo'}|{'gate':Lin(g(p+'mlp.gate_proj.weight'),B=B),'up':Lin(g(p+'mlp.up_proj.weight'),B=B),'down':Lin(g(p+'mlp.down_proj.weight'),B=B),
              'qn':g(p+'self_attn.q_norm.weight'),'kn':g(p+'self_attn.k_norm.weight'),'n1':g(p+'input_layernorm.weight'),'n2':g(p+'post_attention_layernorm.weight')})
        s.norm=g('norm.weight')
        inv=1.0/(theta**(torch.arange(0,hd,2).float()/hd)); t=torch.arange(T).float()[:,None]*inv[None]; e=torch.cat((t,t),-1); s.cos=e.cos().bfloat16(); s.sin=e.sin().bfloat16()
        s.K=torch.zeros(n,B,kv,T,hd,dtype=torch.bfloat16); s.V=torch.zeros_like(s.K)
    def run(s,x,rows,pos,mask,Tc):  # x [b,t,d], pos [b,t] 자리 번호, mask [b,1,t,Tc]
        b,t,_=x.shape; c=s.cos[pos][:,None]; sn=s.sin[pos][:,None]; one=t==1 and b==s.B
        r=torch.arange(b)[:,None].expand(b,t) if rows is None else rows[:,None].expand(b,t)
        for i,l in enumerate(s.L):
            h=rms(x,l['n1'])
            q=rms(l['q'](h).view(b,t,s.h,s.hd),l['qn']).transpose(1,2); k=rms(l['k'](h).view(b,t,s.kv,s.hd),l['kn']).transpose(1,2); v=l['v'](h).view(b,t,s.kv,s.hd).transpose(1,2)
            q=q*c+rot(q)*sn; k=k*c+rot(k)*sn
            K,V=s.K[i],s.V[i]; K[r,:,pos]=k.transpose(1,2); V[r,:,pos]=v.transpose(1,2)
            if rows is None: Kc,Vc=K[:,:,:Tc],V[:,:,:Tc]
            else: Kc,Vc=K[rows,:,:Tc],V[rows,:,:Tc]
            g=s.h//s.kv; q=q.reshape(b,s.kv,g*t,s.hd)  # 질의 머리 둘이 KV 머리 하나를 함께 쓴다
            m=mask if t==1 else mask.repeat(1,1,g,1)
            a=F.scaled_dot_product_attention(q,Kc,Vc,attn_mask=m)
            a=a.reshape(b,s.h,t,s.hd).transpose(1,2).reshape(b,t,s.h*s.hd)
            x=x+l['o'](a); h=rms(x,l['n2']); x=x+l['down'](F.silu(l['gate'](h))*l['up'](h))
        return rms(x,s.norm)
def pick(lg,temp,topk,gen):
    lg=lg.float()/temp; v,i=lg.topk(topk,-1); return i.gather(-1,torch.multinomial(F.softmax(v,-1),1,generator=gen))[:,0]
class TTS:
    def __init__(s,path,B=32,T=700,seed=1):
        torch.set_num_threads(int(os.environ.get('TH','4'))); s.B,s.T=B,T; s.cfg=json.load(open(path+'/config.json')); t=s.cfg['talker_config']; s.t=t
        sd={k:v.bfloat16() for k,v in load_file(path+'/model.safetensors').items()}; s.D=t['hidden_size']
        s.talk=Stack(sd,'talker.model',t['num_hidden_layers'],B,T); s.cp=Stack(sd,'talker.code_predictor.model',5,B,17)
        s.E0=sd['talker.model.codec_embedding.weight']; s.Et=sd['talker.model.text_embedding.weight']; s.Ei=[sd[f'talker.code_predictor.model.codec_embedding.{i}.weight'] for i in range(15)]
        s.head=Lin(sd['talker.codec_head.weight'],B=B); s.lm=[Lin(sd[f'talker.code_predictor.lm_head.{i}.weight'],B=B) for i in range(15)]
        k='talker.code_predictor.small_to_mtp_projection.weight'; s.proj=Lin(sd[k],sd[k.replace('weight','bias')],B=B) if k in sd else (lambda x:x)
        s.tp=[sd[f'talker.text_projection.linear_fc{i}.{w}'] for i in (1,2) for w in ('weight','bias')]
        from transformers import AutoTokenizer; s.tok=AutoTokenizer.from_pretrained(path,fix_mistral_regex=True); s.gen=torch.Generator().manual_seed(seed)
        c=s.cfg; s.bos,s.eos,s.pad=s.text(torch.tensor([c['tts_bos_token_id'],c['tts_eos_token_id'],c['tts_pad_token_id']]))
        s.cm=torch.ones(2,2,dtype=torch.bool).tril(); del sd; import gc; gc.collect()
    def text(s,ids): w1,b1,w2,b2=s.tp; return F.linear(F.silu(F.linear(s.Et[ids],w1,b1)),w2,b2)
    def prompt(s,text,spk,lang,instruct):  # 공식 코드의 non_streaming_mode=True 자리와 같은 입력
        t=s.t; ids=s.tok(f'<|im_start|>assistant\n{text}<|im_end|>\n<|im_start|>assistant\n',return_tensors='pt').input_ids[0]
        pre=torch.tensor([t['codec_think_id'],t['codec_think_bos_id'],t['codec_language_id'][lang],t['codec_think_eos_id'],t['spk_id'][spk],t['codec_pad_id']])
        P=[]
        if instruct: P.append(s.text(s.tok(f'<|im_start|>user\n{instruct}<|im_end|>\n',return_tensors='pt').input_ids[0]))
        P.append(s.text(ids[:3])); a=s.E0[pre]; P.append(torch.cat((s.pad.expand(len(pre)-1,-1),s.bos[None]))+a)
        body=torch.cat((s.text(ids[3:-5]),s.eos[None])); P.append(body+s.E0[t['codec_pad_id']]); P.append((s.pad+s.E0[t['codec_bos_id']])[None])
        return torch.cat(P)
    @torch.inference_mode()
    def many(s,items,spk='sohee',lang='korean',instruct=None,temp=.9,topk=50,stemp=.9,rep=1.05,on=None,maxr=None):
        # items: [(이름, 글)] → on(이름, 코드 [T,16], 끝났는지)
        B,T,t=s.B,s.T,s.t; q=list(items)[::-1]; eos=t['codec_eos_token_id']; V=t['vocab_size']; allow=torch.zeros(V,dtype=torch.bool); allow[:V-1024]=True; allow[eos]=True
        name=[None]*B; ln=torch.zeros(B,dtype=torch.long); H=torch.zeros(B,s.D,dtype=torch.bfloat16); LG=torch.zeros(B,V); seen=torch.zeros(B,V,dtype=torch.bool); st=torch.zeros(B,dtype=torch.long); lim=torch.zeros(B,dtype=torch.long); out=[[] for _ in range(B)]
        grid=torch.arange(T); steps=0; t0=time.time(); tot=0
        def load(i):
            if not q: name[i]=None; return
            z=q.pop(); nm,tx=z[:2]; p=s.prompt(tx,spk,lang,z[2] if len(z)>2 else instruct); n=len(p); pos=torch.arange(n)[None]
            m=torch.ones(n,n,dtype=torch.bool).tril()[None,None]
            h=s.talk.run(p[None],torch.tensor([i]),pos,m,n)[:,-1]; H[i]=h[0]; LG[i]=s.head(h)[0].float(); seen[i]=False; st[i]=0; ln[i]=n; name[i]=nm; out[i]=[]; lim[i]=min(T-n-2,int((maxr or 9)*len(tx))+40)
        for i in range(B): load(i)
        while any(n is not None for n in name):
            live=torch.tensor([n is not None for n in name])
            lg=LG.clone(); lg=torch.where(seen,torch.where(lg<0,lg*rep,lg/rep),lg); lg[:,~allow]=-1e9; lg[st<2,eos]=-1e9
            c0=pick(lg,temp,topk,s.gen); done=(c0==eos)|(st>=lim)
            for i in torch.nonzero(done&live)[:,0].tolist():
                while True:
                    ok=bool(c0[i]==eos); on(name[i],torch.stack(out[i]),ok); tot+=len(out[i]); load(i)
                    break
                if name[i] is not None:
                    l=LG[i:i+1].clone(); l[:,~allow]=-1e9; l[:,eos]=-1e9; c0[i]=pick(l,temp,topk,s.gen)[0]
            live=torch.tensor([n is not None for n in name])
            if not live.any(): break
            c0=torch.where(live,c0,torch.zeros_like(c0)); seen[torch.arange(B),c0]=True
            e0=s.E0[c0]; x=s.proj(torch.stack((H,e0),1)); codes=[c0]; pos=torch.arange(2)[None].expand(B,2)
            h=s.cp.run(x,None,pos,s.cm[None,None].expand(B,1,2,2),2)[:,-1]; emb=e0.float()
            for j in range(15):
                c=pick(s.lm[j](h),stemp,topk,s.gen); codes.append(c); e=s.Ei[j][c]; emb=emb+e.float()
                if j<14: h=s.cp.run(s.proj(e)[:,None],None,torch.full((B,1),j+2),torch.ones(B,1,1,j+3,dtype=torch.bool),j+3)[:,-1]
            cs=torch.stack(codes,1)
            for i in range(B):
                if live[i]: out[i].append(cs[i])
            x=(emb.bfloat16()+s.pad)[:,None]; Tc=int(ln.max())+1; pos=ln[:,None].clone()
            m=(grid[:Tc][None]<=ln[:,None])[:,None,None]
            h=s.talk.run(x,None,pos,m,Tc)[:,-1]; H=h; LG=s.head(h).float(); ln=ln+live.long(); st=st+1; steps+=1
            if steps%100==0: print(f'걸음 {steps} {time.time()-t0:.0f}초 끝난 소리 {tot*.08:.0f}초 남은 글 {len(q)}',flush=True)
        return time.time()-t0,tot*.08
