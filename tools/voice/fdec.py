# Qwen3 소리 풀기(코드→24 kHz)를 [T,C] 배치와 AMX 행렬 곱으로 다시 쓴 것. 결과는 공식 디코더와 같은 식.
import torch,torch.nn.functional as F,os
mk=torch.ops.mkldnn; HP=torch.float16 if torch.ops.mkldnn._is_mkldnn_fp16_supported() else torch.bfloat16
class Mat:
    def __init__(s,w,b=None): s.w=mk._reorder_linear_weight(w.to(HP).contiguous(),1024); s.b=b
    def __call__(s,x):
        y=mk._linear_pointwise(x.to(HP),s.w,None,'none',[],'').float(); return y if s.b is None else y.add_(s.b)
class Conv:
    def __init__(s,m):
        c=m.conv; w=c.weight.data; s.k,s.d=w.shape[2],c.dilation[0]; s.m=Mat(w.permute(0,2,1).reshape(w.shape[0],-1),c.bias.data)
    def __call__(s,x):  # [B,T,C]
        if s.k==1: return s.m(x)
        T=x.shape[1]; h=F.pad(x.to(HP),(0,0,(s.k-1)*s.d,0)); return s.m(torch.cat([h[:,i*s.d:i*s.d+T] for i in range(s.k)],-1))
class TConv:  # 커널 = 2×보폭(업샘플 블록) 또는 커널 = 보폭
    def __init__(s,m):
        c=m.conv; w=c.weight.data; s.s,s.k=c.stride[0],w.shape[2]; s.o=w.shape[1]; s.b=c.bias.data; n=s.k//s.s
        # y[t*s+j] = Σ_n x[t-n]·w[:,:,n*s+j]
        s.n=n; s.m=Mat(torch.cat([w[:,:,i*s.s:(i+1)*s.s].permute(2,1,0).reshape(-1,w.shape[0]) for i in range(n)],1))
    def __call__(s,x):
        B,T,C=x.shape
        if s.n==2: x=torch.cat((x,F.pad(x,(0,0,1,0))[:,:T]),-1)
        return s.m(x).view(B,T*s.s,s.o).add_(s.b)
class Snake:
    def __init__(s,m): s.a=2*torch.exp(m.alpha.data); s.c=.5/(torch.exp(m.beta.data)+1e-9)
    def __call__(s,x): return torch.addcmul(x+s.c,torch.mul(x,s.a).cos_(),s.c,value=-1)
class Dec:
    def __init__(s,d):
        s.d=d; s.pre=Conv(d.pre_conv); s.up=[(TConv(a),b,Conv1g(b)) for a,b in d.upsample]; D=d.decoder; s.first=Conv(D[0]); s.bl=[]
        for b in D[1:-2]:
            q=b.block; s.bl.append((Snake(q[0]),TConv(q[1]),[(Snake(u.act1),Conv(u.conv1),Snake(u.act2),Conv(u.conv2)) for u in q[2:]]))
        s.ls=Snake(D[-2]); s.lc=Conv(D[-1])
    def __call__(s,codes):
        h=s.pre(s.d.quantizer.decode(codes).transpose(1,2)); h=s.d.pre_transformer(inputs_embeds=h).last_hidden_state
        for t,b,g in s.up: h=g(t(h))
        x=s.first(h)
        for sn,t,us in s.bl:
            x=t(sn(x))
            for a,c,e,f in us: x=x.add_(f(e(c(a(x)))))
        return s.lc(s.ls(x))[...,0].clamp(-1,1)
class Conv1g:  # ConvNeXt 블록
    def __init__(s,b): s.b=b; s.p1=Mat(b.pwconv1.weight.data,b.pwconv1.bias.data); s.p2=Mat(b.pwconv2.weight.data,b.pwconv2.bias.data)
    def __call__(s,x):
        h=s.b.norm(s.b.dwconv(x.transpose(1,2)).transpose(1,2)); return x+s.b.gamma*s.p2(F.gelu(s.p1(h)))
