import os
from pathlib import Path
import tempfile
os.environ['JERU_DATA']=tempfile.mkdtemp(prefix='jeru-test-')
from fastapi.testclient import TestClient
from app.server import app

def test_health_and_origin_guard():
    with TestClient(app) as client:
        assert client.get('/api/health').status_code==200
        assert client.get('/api/health',headers={'Host':'evil.invalid'}).status_code==403
        assert client.post('/api/settings',json={},headers={'Origin':'https://evil.invalid'}).status_code==403
        assert client.get('/').status_code==200
        assert client.get('/api/takes/missing').status_code==404

def test_reject_invalid_upload_without_queueing():
    # Reuse application without restarting its one-process worker executor.
    client=TestClient(app)
    assert client.post('/api/takes',files={'file':('test.exe',b'x')}).status_code==415
    assert client.post('/api/takes',files={'file':('test.mp4',b'')}).status_code==422
    assert client.post('/api/takes',files={'file':('test.mp4',b'x')},data={'options':'{"crop":[0,0,5,1]}'}).status_code==422
    assert client.post('/api/takes',files={'file':('test.mp4',b'x')},data={'options':'{"fps":500}'}).status_code==422
    assert client.post('/api/takes',files={'file':('test.mp4',b'x')},data={'options':'[]'}).status_code==422
