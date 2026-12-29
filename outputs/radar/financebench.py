"""Exact dense BGE search. CPU / ONNX. No ANN, metadata filter, keyword stage or reranking."""
import os, sys, argparse, json, time, hashlib
from pathlib import Path
import bge_data as source
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
MODELS={
'en':('BAAI/bge-small-en-v1.5','5c38ec7c405ec4b44b94cc5a9bb96e735b38267a','828e1496d7fabb79cfa4dcd84fa38625c0d3d21da474a00f08db0f559940cf35','d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66','Represent this sentence for searching relevant passages: '),
'zh':('Xenova/bge-small-zh-v1.5','75c43b069aac4d136ba6bc1122f995fedcfd2781','69a0b846f4f116b5e6aabf9546ea6754d02264f3211a13a1bd69b31b8040749a','48cea5d44424912a6fd1ea647bf4fe50b55ab8b1e5879c3275f80e339e8fae26','为这个句子生成表示以用于检索相关文章：')}
LANG={'sec':'zh','cal':'zh','video':'zh','fb':'en','fa':'en'}
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest()
class Encoder:
    def __init__(self,lang,folder,threads):
        repo,rev,modelsha,toksha,self.prompt=MODELS[lang]
        self.lang=lang;self.folder=folder
        url='https://huggingface.co/'+repo+'/resolve/'+rev+'/'
        for f,link,sha in [('tokenizer.json','tokenizer.json',toksha),('model.onnx','onnx/model.onnx',modelsha)]:
            source.checked(folder/lang/f,url+link,sha)
        self.tok=Tokenizer.from_file(str(folder/lang/'tokenizer.json'))
        self.tok.no_padding();self.tok.no_truncation()
        assert tuple(self.tok.token_to_id(z) for z in ['[PAD]','[CLS]','[SEP]'])==(0,101,102)
        opts=ort.SessionOptions();opts.intra_op_num_threads=threads;opts.inter_op_num_threads=1
        self.model=ort.InferenceSession(str(folder/lang/'model.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
    def encode(self,texts,isquery,cacheable=True):
        fingerprint=digest([MODELS[self.lang],448,64,isquery,texts])
        path=self.folder/(fingerprint+'.npz')
        if cacheable and path.is_file():
            with np.load(path,allow_pickle=False) as z:return z['vec'],z['starts']
        sequences=[];starts=[]
        for text in texts:
            ids=self.tok.encode((self.prompt if isquery else '')+text,add_special_tokens=False).ids
            if not ids:raise ValueError('empty text')
            if isquery and len(ids)>510:raise ValueError('问题超过 510 个词元，请缩短。')
            starts.append(len(sequences))
            limit=510 if isquery else 448
            for a in range(0,len(ids),limit-64):
                sequences.append([101]+ids[a:a+limit]+[102])
                if a+limit>=len(ids):break
        order=sorted(range(len(sequences)),key=lambda i:len(sequences[i]))
        result=[];inputs={v.name for v in self.model.get_inputs()}
        for i in range(0,len(order),12):
            batch=[sequences[j] for j in order[i:i+12]]
            data=np.zeros((len(batch),max(map(len,batch))),dtype=np.int64);mask=np.zeros_like(data)
            for j,seq in enumerate(batch):data[j,:len(seq)]=seq;mask[j,:len(seq)]=1
            feed={'input_ids':data,'attention_mask':mask,'token_type_ids':np.zeros_like(data)}
            output=self.model.run(['last_hidden_state'],{k:v for k,v in feed.items() if k in inputs})[0][:,0,:].copy()
            result.append(output)
        vec=np.concatenate(result,axis=0)[np.argsort(order)]
        vec=vec/np.linalg.norm(vec,axis=1,keepdims=True)
        starts=np.asarray(starts,dtype=np.int64)
        assert np.allclose(np.linalg.norm(vec,axis=1),1,atol=1e-5)
        if cacheable:np.savez_compressed(path,vec=vec,starts=starts)
        return vec,starts

def exact(encoder,question_texts,candidate_texts,cache_queries=True):
    # Candidate identity, date and gold labels are not available to the scoring function.
    C,starts=encoder.encode(candidate_texts,False)
    Q,qs=encoder.encode(question_texts,True,cache_queries)
    assert len(qs)==len(Q) and len(starts)==len(candidate_texts)
    score=Q@C.T
    assert np.isfinite(score).all() and score.shape==(len(Q),len(C))
    # Use the strongest chunk per document, with all document tokens covered.
    merged=np.maximum.reduceat(score,starts,axis=1)
    assert merged.shape==(len(question_texts),len(candidate_texts))
    # Check every computed dot product against separate double-precision arithmetic.
    audit=float(np.max(np.abs(score-np.einsum('ik,jk->ij',Q.astype('float64'),C.astype('float64'),optimize=False))))
    assert audit<2e-5
    return merged,dict(dimension=Q.shape[1],chunks=len(C),pairs=merged.size,dots=score.size,err=audit,chunk_counts=np.diff(np.append(starts,len(C))).tolist())
def run(key,enc,cache,query=None):
    bank,items=source.get(key,cache)
    if query:items=[{'id':'custom','text':query}]
    scores,stats=exact(enc,[x['text']for x in items],[x['text']for x in bank],cache_queries=not bool(query))
    if query:
        return [dict(rank=i+1,score=float(scores[0,j]),id=bank[j]['id'],text=bank[j]['text'][:220],url=bank[j].get('url','')) for i,j in enumerate(np.argsort(-scores[0],kind='stable'))]
    # Full-precision scores are retained in candidate order. No third-party page content here.
    public=lambda rows:rows if key in ('sec','cal','video') else [{k:v for k,v in t.items() if k!='text'}for t in rows]
    repo,revision,modelsha,toksha,prompt=MODELS[enc.lang]
    return dict(id=key,model=repo,rev=revision,modelsha=modelsha,tokenizersha=toksha,prompt=prompt,
        corpus_hash=digest(bank),query_hash=digest(items),bank=public(bank),items=public(items),
        stats=stats,scores=scores.tolist())
if __name__=='__main__':
    cmd=argparse.ArgumentParser()
    cmd.add_argument('--cache',type=Path,required=True)
    cmd.add_argument('--out',type=Path,help='Full scores JSON or custom search results')
    cmd.add_argument('--query',help='Free-form question. English for fb/fa, Chinese for sec/video.')
    cmd.add_argument('--pool',choices=list(LANG))
    cmd.add_argument('--threads',type=int,default=max(1,min(os.cpu_count() or 2,6)))
    args=cmd.parse_args()
    if args.query is not None and (not args.pool or not args.query.strip()):cmd.error('请指定 --pool 和非空问题')
    if not args.query and not args.out:cmd.error('请用 --out 指定独立结果路径')
    encs={};data={}
    for pool in ([args.pool] if args.pool else ['sec','cal','video','fb','fa']):
        lang=LANG[pool]
        if lang not in encs:encs[lang]=Encoder(lang,args.cache,args.threads)
        res=run(pool,encs[lang],args.cache,args.query)
        if args.query:
            data=res
            print('已逐条计算',len(data),'条候选，显示前五名')
            for t in data[:5]:print(t['rank'],round(t['score'],5),t['id'],t['text'],t['url'])
        else:
            data[pool]=res
            print(pool,len(res['items']),len(res['bank']),res['stats']['pairs'],res['stats']['dots'],res['stats']['err'],flush=True)
    if args.out:args.out.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')


