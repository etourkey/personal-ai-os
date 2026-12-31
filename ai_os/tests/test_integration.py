from pathlib import Path
from fastapi.testclient import TestClient
from gui.backend.server import create_app
from ai_os.os_kernel import AIOperatingSystem
from multi_agent.coordinator import Coordinator
from ai_os.model import Model
import pytest
import json
import subprocess
import sys
import os

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv("PAIOS_STORAGE",str(tmp_path))
    monkeypatch.delenv("PAIOS_MODEL_ENDPOINT",raising=False)
    monkeypatch.delenv("OPENAI_API_KEY",raising=False)
    return TestClient(create_app())

def test_dashboard_and_assets(client):
    assert client.get("/").status_code==200
    assert "A mindful workspace" in client.get("/").text
    assert "Personal AI OS Dashboard" in client.get("/archive.html").text
    assert "Multi-Agent Control Room" in client.get("/agents.html").text
    assert client.get("/common.js").status_code==200
    assert client.get("/workspace.js").status_code==200
    assert client.get("/health").json()=={"status":"ready","model_configured":False}
    assert client.get("/",headers={"host":"evil.test"}).status_code==400
    assert client.post("/snapshot",headers={"origin":"http://evil.test"}).status_code==403

def test_state_restart_and_snapshot(client,tmp_path):
    assert client.post("/memory",json={"text":"example","emotion_score":0.5,"importance":0.8}).status_code==200
    assert client.post("/identity",json={"trait":"example trait","category":"preferences"}).status_code==200
    assert client.post("/goals",json={"text":"ship"}).status_code==200
    goal=client.get("/goals").json()[0]
    assert client.patch("/goals/"+goal["id"],json={"status":"active","progress":40}).status_code==200
    snapshot=client.post("/snapshot").json()["snapshot_id"]
    memory=client.get("/memory").json()[0]
    assert client.delete("/memory/"+memory["id"]).status_code==200
    assert client.get("/memory").json()==[]
    assert client.post("/rollback/"+snapshot).status_code==200
    k=AIOperatingSystem(tmp_path)
    assert k.show_memories()[0]["text"]=="example"
    assert k.show_goals()[0]["progress"]==40
    assert k.show_identity()["preferences"]==["example trait"]
    assert "MEMORY_DELETE" in "\n".join(client.get("/audit").json()["lines"])
    assert k.rollback_snapshot("../memory")=="Snapshot not found."

def test_agent_pipeline_review_pause_resume(client,tmp_path):
    r=client.post("/agents/run",json={"query":"remember: I like chess"}).json()
    assert r["status"]=="completed"
    assert len(r["outputs"])==6
    assert {x["mode"] for x in r["outputs"]}=={"offline"}
    assert len({x["output"] for x in r["outputs"]})==6
    assert client.get("/memory").json()==[]
    p=r["proposals"][0]["id"]
    assert client.post("/agents/proposals/"+p,json={"approve":True}).status_code==200
    assert client.get("/memory").json()[0]["text"]=="I like chess"
    assert client.post("/agents/proposals/"+p,json={"approve":True}).status_code==400
    client.post("/agents/pause")
    assert client.post("/agents/run",json={"query":"help"}).json()["status"]=="paused"
    client.post("/agents/override",json={"message":"Focus on local data"})
    assert client.get("/agents/state").json()["override"]=="Focus on local data"
    client.post("/agents/resume")
    r=client.post("/agents/run",json={"query":"help","agent_name":"Analyst"}).json()
    assert "Focus on local data" in r["outputs"][0]["output"]
    assert len(Coordinator(tmp_path).state()["history"])==2

def test_invalid_inputs_and_refusal(client):
    assert client.post("/agents/run",json={"query":"hi","agent_name":"not real"}).status_code==400
    assert client.post("/agents/run",json={"query":"hi","use_model":True}).status_code==400
    assert client.post("/identity",json={"trait":"x","category":"bad"}).status_code==400
    assert client.post("/memory",json={"text":" ","importance":0.5,"emotion_score":0.5}).status_code==400
    r=client.post("/agents/run",json={"query":"goal: Build"}).json()
    assert client.post("/agents/proposals/"+r["proposals"][0]["id"],json={"approve":False}).status_code==200
    assert client.get("/goals").json()==[]

def test_model_adapter_no_secret_forwarding_and_context(monkeypatch,client):
    monkeypatch.setenv("PAIOS_MODEL_ENDPOINT","http://127.0.0.1:1234/v1/chat/completions")
    monkeypatch.setenv("OPENAI_API_KEY","not-for-custom-endpoint")
    assert Model().key is None
    calls=[]
    def fake(self,role,payload,**kwargs):
        calls.append(payload)
        return {"answer":"done","proposals":[]} if kwargs.get("json_response") else "Role output"
    monkeypatch.setattr(Model,"complete",fake)
    client.post("/memory",json={"text":"private fact","emotion_score":0.5,"importance":0.8})
    r=client.post("/agents/run",json={"query":"help","use_model":True}).json()
    assert r["status"]=="completed"
    assert all("private fact" not in json.dumps(c) for c in calls)
    calls.clear()
    client.post("/agents/run",json={"query":"help","use_model":True,"share_context":True})
    assert all("private fact" in json.dumps(c) for c in calls)

def test_cli_entrypoint(tmp_path):
    env=dict(os.environ,PAIOS_STORAGE=str(tmp_path))
    result=subprocess.run([sys.executable,"-m","ai_os.main"],input="/remember chess\n\n\n/show memory\n/exit\n",text=True,capture_output=True,env=env,check=True)
    assert "Stored memory" in result.stdout
    assert AIOperatingSystem(tmp_path).show_memories()[0]["text"]=="chess"

def test_voice_workspace_conversation_and_consent(client,monkeypatch):
    r=client.post("/conversation",json={"message":"Remember that I enjoy chess"})
    assert r.status_code==200 and r.json()["focus"]=="review"
    assert client.get("/memory").json()==[]
    proposal=client.get("/agents/state").json()["proposals"][0]
    assert client.post("/agents/proposals/"+proposal["id"],json={"approve":True}).status_code==200
    assert client.get("/memory").json()[0]["text"]=="I enjoy chess"
    assert client.post("/conversation",json={"message":"show memories"}).json()["focus"]=="memory"
    assert client.post("/conversation",json={"message":"What should I do?"}).json()["mode"]=="local"
    monkeypatch.setenv("PAIOS_MODEL_ENDPOINT","http://127.0.0.1:1234/v1/chat/completions")
    calls=[]
    def reply(self,role,payload,**kwargs):
        calls.append(payload)
        return "reply"
    monkeypatch.setattr(Model,"complete",reply)
    assert client.post("/conversation",json={"message":"hello","use_model":True}).json()["reply"]=="reply"
    assert "saved_context" not in calls[-1]
    assert client.post("/conversation",json={"message":"hello","use_model":True,"share_context":True}).json()["reply"]=="reply"
    assert "saved_context" in calls[-1]
