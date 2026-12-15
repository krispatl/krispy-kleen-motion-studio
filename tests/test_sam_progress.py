import json
from unittest.mock import patch
from app.sam_worker import write_progress


def test_locked_progress_file_does_not_abort_and_next_frame_recovers(tmp_path):
    marker=tmp_path/'sam-progress.json'
    assert write_progress(marker,.1,'frame 1')
    with patch('app.sam_worker.os.replace',side_effect=PermissionError(5,'Access is denied')):
        assert not write_progress(marker,.2,'frame 2')
    assert json.loads(marker.read_text())['message']=='frame 1'
    assert write_progress(marker,.3,'frame 3')
    assert json.loads(marker.read_text())=={'progress':.3,'message':'frame 3'}


def test_progress_write_failure_is_advisory(tmp_path):
    assert not write_progress(tmp_path/'missing'/'sam-progress.json',.1,'frame 1')
