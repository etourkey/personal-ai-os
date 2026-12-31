"""Persist agent control state, run history and human review proposals."""
from __future__ import annotations
import json
from dataclasses import asdict
from pathlib import Path
from uuid import uuid4
from ai_os.storage import write_json, STATE_LOCK

class AgentStateStore:
    def __init__(self, storage_path: Path):
        self.storage_path=storage_path
        with STATE_LOCK:
            if not storage_path.exists():
                self.write_state({"paused":False,"override":"","history":[],"proposals":[]})

    def read_state(self):
        with STATE_LOCK:
            raw=json.loads(self.storage_path.read_text(encoding="utf-8"))
            return {"paused":raw.get("paused",False),"override":raw.get("override",""),
                    "history":raw.get("history",[]),"proposals":raw.get("proposals",[])}

    def write_state(self,state):
        with STATE_LOCK:
            write_json(self.storage_path,state)

    def append_run(self,run_id,query,responses,synthesis,status,proposals):
        validated=[]
        if not isinstance(proposals,list) or len(proposals)>10:
            raise ValueError("Invalid proposal batch")
        for item in proposals:
            if not isinstance(item,dict) or set(item)!={"action","text","reason"}:
                raise ValueError("Invalid agent proposal")
            if item["action"] not in ("memory.add","identity.add","goal.add"):
                raise ValueError("Unsupported agent proposal")
            if not all(isinstance(item[k],str) and 0<len(item[k].strip())<=10000 for k in ("text","reason")):
                raise ValueError("Invalid proposal text or reason")
            validated.append(dict(item,id=str(uuid4()),run_id=run_id,status="pending"))
        with STATE_LOCK:
            state=self.read_state()
            state["history"].append({"run_id":run_id,"query":query,
                "responses":[asdict(r) for r in responses],"synthesis":synthesis,"status":status})
            state["proposals"].extend(validated)
            self.write_state(state)
        return validated

    def set_paused(self,paused):
        with STATE_LOCK:
            state=self.read_state()
            state["paused"]=paused
            self.write_state(state)

    def set_override(self,message):
        with STATE_LOCK:
            state=self.read_state()
            state["override"]=message
            state["paused"]=True
            self.write_state(state)

    def resolve(self,proposal_id,approve,kernel):
        with STATE_LOCK:
            state=self.read_state()
            proposal=next((p for p in state["proposals"] if p["id"]==proposal_id),None)
            if not proposal or proposal["status"]!="pending":
                raise ValueError("Proposal not found or already resolved")
            if approve:
                text=proposal["text"]
                # Only these explicit capabilities are exposed; no arbitrary actions.
                if proposal["action"]=="memory.add":
                    kernel.memory.add_memory(text,0.5,0.5,entry_id=proposal_id)
                elif proposal["action"]=="identity.add":
                    kernel.identity.update_identity(text,change_id=proposal_id)
                elif proposal["action"]=="goal.add":
                    kernel.goals.add_goal(text,goal_id=proposal_id)
                else:
                    raise ValueError("Unsupported proposal action")
            proposal["status"]="approved" if approve else "rejected"
            self.write_state(state)
            kernel.audit.log("PROPOSAL_RESOLVED",{"id":proposal_id,"status":proposal["status"]})
            return proposal
