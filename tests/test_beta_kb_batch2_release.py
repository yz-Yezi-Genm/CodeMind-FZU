import asyncio
import pytest
from scripts.verify_beta_kb_batch2_release import verify

def test_current_batch2_release():
    result = asyncio.run(verify())
    assert (result['packages'], result['chunks']) == (9, 514)
    assert result['isolation']['pending_enabled_packages'] == 0
    assert result['isolation']['approved_s4_hits'] > 0
