#!/bin/bash
# Runs on the M1, once: turns the weights from the makers into the files that pixal3d.cpp reads. docs/hybrid.md says what has to be there first.
cd ~/ai3d; W=$HOME/ai3d/weights
venv/bin/python - <<'P'
import torch, json, os
from safetensors.torch import load_file, save_file
W=os.path.expanduser('~/ai3d/weights')
d=load_file(f'{W}/dinov3/model.safetensors'); o={'cls_token':d['embeddings.cls_token'],'reg_token':d['embeddings.register_tokens'],'patch_embed.proj.weight':d['embeddings.patch_embeddings.weight'],'patch_embed.proj.bias':d['embeddings.patch_embeddings.bias']}
for i in range(24):
    a,b=f'layer.{i}.',f'blocks.{i}.'; q=a+'attention.'
    o[b+'attn.qkv.weight']=torch.cat([d[q+x+'_proj.weight'] for x in 'qkv'])
    o[b+'attn.qkv.bias']=torch.cat([d.get(q+x+'_proj.bias',torch.zeros(1024)) for x in 'qkv'])
    for t in ('weight','bias'):
        o[b+'attn.proj.'+t]=d[q+'o_proj.'+t]; o[b+'mlp.fc1.'+t]=d[a+'mlp.up_proj.'+t]; o[b+'mlp.fc2.'+t]=d[a+'mlp.down_proj.'+t]
        o[b+'norm1.'+t]=d[a+'norm1.'+t]; o[b+'norm2.'+t]=d[a+'norm2.'+t]
    o[b+'gamma_1']=d[a+'layer_scale1.lambda1']; o[b+'gamma_2']=d[a+'layer_scale2.lambda1']
os.makedirs(f'{W}/dinov3-port',exist_ok=True); save_file({k:v.contiguous() for k,v in o.items()},f'{W}/dinov3-port/model.safetensors'); json.dump({'from':'facebook/dinov3-vitl16-pretrain-lvd1689m'},open(f'{W}/dinov3-port/config.json','w'))
n=torch.load(f'{W}/naf/naf_release.pth',map_location='cpu',weights_only=True); save_file({k:v.contiguous() for k,v in n.items()},f'{W}/naf/naf.safetensors'); json.dump({},open(f'{W}/naf/naf.json','w'))
P
export TRELLIS_MODELS=$W/pixal3d TRELLIS_GGUF_OUT=$W/pixal3d-gguf TRELLIS_DINOV3_CKPT=$W/dinov3-port TRELLIS_NAF_CKPT=$W/naf/naf TRELLIS_SS_DEC_CKPT=$W/pixal3d/ckpts/ss_dec_conv3d_16l8_fp16
nice -n 15 venv/bin/python pixal3d.cpp/tools/convert.py dinov3 pixal3d_naf ss_dec shape_dec tex_dec pixal3d_ss_flow_mv pixal3d_shape_flow_512_mv pixal3d_shape_flow_1024_mv pixal3d_tex_flow_1024_mv
ls -la $W/pixal3d-gguf; echo CONVERT-DONE
