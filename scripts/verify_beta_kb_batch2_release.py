"""Read-only Batch-2 release verification; no policy regeneration or model calls."""
import asyncio
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from backend.retrieval.alpha_corpus import PROJECT_ROOT, load_approved_alpha_retriever
from knowledge_base.processing import build_qinghe_b8
from knowledge_base.processing.check_beta_policy_handoff import check as check_handoff
from scripts.check_beta_blocked_isolation import run_isolation_check

async def verify():
    root = PROJECT_ROOT
    folder = root / 'knowledge_base/processed/alpha/approved'
    manifest = json.loads((folder / 'manifest.json').read_bytes())
    expected = {'competition', 'innovation', 'scholarship', 'college-scholarship', 'xinghuo', 'recommendation', 'retest', 'qinghe-r3', 'qinghe-r4'}
    assert manifest['release_batch'] == 'beta-batch-2'
    assert manifest['authorized_by'] == '项目组长' and manifest['released_on'] == '2026-12-05'
    assert (manifest['enabled_packages'], manifest['human_approved_packages'], manifest['total_chunks']) == (9, 9, 514)
    assert {e['key'] for e in manifest['packages']} == expected and len(manifest['packages']) == 9
    assert {p.name for p in folder.glob('*.json')} == {'manifest.json', *(k+'.json' for k in expected)}
    checks = []
    for e in manifest['packages']:
        path = root / e['package']; source = root / e['source_pending_package']
        raw = json.loads(path.read_bytes()); original = json.loads(source.read_bytes())
        assert sha256(path.read_bytes()).hexdigest() == e['package_sha256']
        assert original['metadata']['retrieval_status'] == 'blocked'
        changed = deepcopy(original); changed['metadata']['retrieval_status'] = 'enabled'
        assert raw == changed and raw['metadata']['temporal_notes']['human_approved'] is True
        assert len(raw['chunks']) == e['chunk_count']
        if e['key'].startswith('qinghe-'):
            category = e['key'][-2:].upper()
            assert build_qinghe_b8.verify_technical_content(category, original) == 'passed'
            assert sha256(source.read_bytes()).hexdigest() == e['source_pending_sha256']
            assert raw['metadata']['timeliness_verification_status'] == ('expired' if category == 'R3' else 'historical')
            if category == 'R3': assert raw['metadata']['deadline_on'] == '2026-10-31'
        checks.append({'key':e['key'],'sha256':e['package_sha256'],'chunks':e['chunk_count'],'only_retrieval_status_changed':True})
    old = json.loads((root/'knowledge_base/processed/alpha/pending-review/beta-2026-11-23/qinghe.json').read_bytes())
    assert old['metadata']['retrieval_status'] == 'blocked' and old['metadata']['temporal_notes']['human_approved'] is False
    retriever, report = await load_approved_alpha_retriever(corpus_dir=folder,file_root=root,allow_missing=False)
    assert len(report.loaded_packages)==9 and report.total_indexed_chunks==514 and not report.skipped_packages
    assert all(r.status.value=='indexed' and not r.warnings for r in report.index_results)
    for category in ('实验室与科研团队','研究方向与公开介绍'):
        metas = retriever.list_document_metadata(business_direction_code='COLLEGE_RESOURCES',category_name=category)
        assert len(metas)==1
        assert len(retriever.list_parsed_chunks(record_code=metas[0].record_code,version_no=metas[0].version_no))==24
    return {'release_batch':'beta-batch-2','packages':9,'chunks':514,'package_checks':checks,
            'isolation':await run_isolation_check(),'handoff':await check_handoff(),
            'unresolved':['R3 D4 deadline query remains refused; source revision/review not completed'],
            'verification_kind':'real local loader and source checks; not a live Qwen run'}

if __name__ == '__main__':
    print(json.dumps(asyncio.run(verify()),ensure_ascii=False,indent=2))
