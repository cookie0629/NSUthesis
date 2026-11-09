"""Create a standalone, source-blinded local annotation page from a saved pool.

This utility is outside the frozen retrieval code. It never creates grades.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: python reports/tools/generate_annotation_html.py <formal_run_dir>")
    directory = Path(sys.argv[1]).resolve()
    pool_path = directory / "blinded_pool.jsonl"
    manifest = json.loads((directory / "pool_manifest.json").read_text(encoding="utf-8"))
    from hashlib import sha256
    digest = sha256(pool_path.read_bytes()).hexdigest()
    if digest != manifest["pool_sha256"]:
        raise ValueError("Pool hash mismatch")
    rows = [json.loads(line) for line in pool_path.read_text(encoding="utf-8").splitlines()]
    safe_json = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OCCT 盲化相关性标注</title>
<style>
*{box-sizing:border-box}body{font:16px/1.55 system-ui,"Microsoft YaHei",sans-serif;background:#f5f7fb;color:#1c2938;margin:0}
header{background:#173f6a;color:white;padding:18px 24px}header h1{margin:0;font-size:24px}header p{margin:5px 0 0;color:#d6e5f6}
main{max-width:1100px;margin:24px auto;padding:0 16px}.bar,.card{background:white;border:1px solid #dbe3ec;border-radius:12px;padding:18px;margin:14px 0;box-shadow:0 2px 8px #1232}
.bar{display:flex;gap:12px;align-items:center;flex-wrap:wrap}button,select,input,textarea{font:inherit}button{background:#e6eef7;color:#123b61;border:1px solid #b8cee3;border-radius:8px;padding:8px 12px;cursor:pointer}button:hover{background:#d4e5f6}button.primary{background:#1765a2;color:#fff;border-color:#1765a2}button.grade.active{background:#1765a2;color:#fff}button.grade{min-width:82px}
label{font-weight:600}input,select,textarea{border:1px solid #a8b8c9;border-radius:7px;padding:8px;background:white}textarea{width:100%;min-height:90px;margin-top:7px}#reviewer{min-width:230px}.meta{color:#586b7d;font-size:14px}#text{white-space:pre-wrap;background:#f8fafc;border-left:4px solid #4d80af;padding:15px;max-height:360px;overflow:auto}#question{font-size:20px;font-weight:700;margin:8px 0}#need{background:#f0f5fb;padding:11px;border-radius:7px}.gradebar{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}a{color:#12609c;overflow-wrap:anywhere}.warn{color:#8d4c00}progress{width:230px;height:16px}
</style></head><body><header><h1>OCCT 盲化相关性标注</h1><p>仅显示问题、证据需求和来源原文；不显示检索组别。评分：2 = 直接关键证据，1 = 部分帮助，0 = 不相关。</p></header>
<main><div class="bar"><label for="reviewer">标注者</label><input id="reviewer" placeholder="填写你的姓名或稳定代号"><label for="questionSelect">题目</label><select id="questionSelect"></select><span id="position"></span><progress id="progress"></progress><span id="progressText"></span></div>
<div class="card"><div class="meta" id="qid"></div><div id="question"></div><div id="need"></div></div>
<div class="card"><div class="meta" id="cid"></div><h2 id="source"></h2><a id="locator" target="_blank" rel="noopener noreferrer"></a><div id="text"></div></div>
<div class="card"><strong>你的判断</strong><div class="gradebar"><button class="grade" data-grade="0">0 不相关</button><button class="grade" data-grade="1">1 部分帮助</button><button class="grade" data-grade="2">2 关键证据</button></div><label for="rationale">依据</label><textarea id="rationale" placeholder="请写此片段为何支持或不支持题目的证据需求"></textarea><p class="meta" id="savedAt"></p></div>
<div class="bar"><button id="prev">上一条</button><button id="next">下一条</button><button id="nextPending">下一条未完成</button><button id="saveDraft">导出当前进度 JSONL</button><button class="primary" id="exportFinal">检查并导出完整标签</button><label for="importFile">导入上次进度</label><input type="file" id="importFile" accept=".jsonl,.txt"><span class="warn" id="message"></span></div>
<p class="meta">浏览器会在本机保存进度；请定期导出 JSONL 备份。导出的完整文件用于 <code>python -m nurbs_knowledge score --run-dir ... --labels ...</code>。自动程序不会替你填写分数。</p></main>
<script id="pool-data" type="application/json">__POOL__</script>
<script>
const pool=JSON.parse(document.getElementById('pool-data').textContent);
const poolHash='__HASH__'; const storageKey='nurbs-labels-'+poolHash;
let labels={}; try{labels=JSON.parse(localStorage.getItem(storageKey)||'{}')}catch(e){labels={}}
let position=0; const el=id=>document.getElementById(id); const key=r=>r.query_id+'|'+r.chunk_id;
const questions=[...new Set(pool.map(r=>r.query_id))];
for(const q of questions){const o=document.createElement('option');o.value=q;o.textContent=q;el('questionSelect').append(o)}
function persist(){localStorage.setItem(storageKey,JSON.stringify(labels))}
function saveRationale(){const r=pool[position],k=key(r);if(labels[k]){labels[k].rationale=el('rationale').value;persist();updateProgress()}}
function updateProgress(){const done=pool.filter(r=>{const x=labels[key(r)];return x&&[0,1,2].includes(x.grade)&&x.rationale.trim()&&x.annotator.trim()&&x.reviewed_at}).length;
el('progress').max=pool.length;el('progress').value=done;el('progressText').textContent=done+'/'+pool.length+' 完整';}
function show(i){saveRationale();position=Math.max(0,Math.min(pool.length-1,i));const r=pool[position],x=labels[key(r)]||{};
el('qid').textContent=r.query_id+' · 盲化顺序 '+r.blind_order;el('question').textContent=r.question;el('need').textContent='证据需求：'+r.evidence_need;
el('cid').textContent='片段 '+r.chunk_id;el('source').textContent=r.source_title;el('locator').href=r.locator;el('locator').textContent=r.locator;
el('text').textContent=r.text;el('rationale').value=x.rationale||'';el('savedAt').textContent=x.reviewed_at?'判定记录时间：'+x.reviewed_at:'';
for(const b of document.querySelectorAll('.grade'))b.classList.toggle('active',Number(b.dataset.grade)===x.grade);
el('position').textContent=(position+1)+' / '+pool.length;el('questionSelect').value=r.query_id;el('message').textContent='';updateProgress()}
for(const b of document.querySelectorAll('.grade'))b.onclick=()=>{const reviewer=el('reviewer').value.trim();if(!reviewer){el('message').textContent='先填写标注者';return}
const r=pool[position];labels[key(r)]={query_id:r.query_id,chunk_id:r.chunk_id,grade:Number(b.dataset.grade),rationale:el('rationale').value,annotator:reviewer,reviewed_at:new Date().toISOString()};persist();show(position)};
el('rationale').addEventListener('input',saveRationale);el('reviewer').addEventListener('change',()=>localStorage.setItem(storageKey+'-reviewer',el('reviewer').value));
el('prev').onclick=()=>show(position-1);el('next').onclick=()=>show(position+1);
el('nextPending').onclick=()=>{for(let j=1;j<=pool.length;j++){const i=(position+j)%pool.length,x=labels[key(pool[i])];if(!x||![0,1,2].includes(x.grade)||!x.rationale.trim()){show(i);return}}el('message').textContent='全部条目已填写分数和依据'};
el('questionSelect').onchange=e=>show(pool.findIndex(r=>r.query_id===e.target.value));
function exportRows(complete){saveRationale();const rows=pool.map(r=>labels[key(r)]||{query_id:r.query_id,chunk_id:r.chunk_id,grade:null,rationale:'',annotator:'',reviewed_at:''});
if(complete){const missing=rows.filter(x=>![0,1,2].includes(x.grade)||!x.rationale.trim()||!x.annotator.trim()||!x.reviewed_at);if(missing.length){el('message').textContent='还有 '+missing.length+' 条未完成；请先继续标注';return}}
const blob=new Blob([rows.map(x=>JSON.stringify(x)).join('\n')+'\n'],{type:'application/jsonl;charset=utf-8'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=complete?'human_judgments_complete.jsonl':'human_judgments_draft.jsonl';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
el('saveDraft').onclick=()=>exportRows(false);el('exportFinal').onclick=()=>exportRows(true);
el('importFile').onchange=async e=>{const file=e.target.files[0];if(!file)return;let imported=0;for(const line of (await file.text()).split(/\r?\n/)){if(!line.trim())continue;const x=JSON.parse(line);if(pool.some(r=>r.query_id===x.query_id&&r.chunk_id===x.chunk_id)){labels[x.query_id+'|'+x.chunk_id]=x;imported++}}persist();show(position);el('message').textContent='已导入 '+imported+' 条记录'};
el('reviewer').value=localStorage.getItem(storageKey+'-reviewer')||'';show(0);
</script></body></html>'''
    html = html.replace("__POOL__", safe_json).replace("__HASH__", digest)
    target = directory / "annotation.html"
    target.write_text(html, encoding="utf-8")
    print(f"{target} ({len(rows)} blind items)")


if __name__ == "__main__":
    main()
