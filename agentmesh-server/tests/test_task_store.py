import pytest
from datetime import datetime, timezone
import time
from agentmesh_server.a2a.task_store import TaskStore, Task

def test_task_lifecycle_completed():
    store = TaskStore()
    
    # 1. Create task (submitted)
    task = store.create(from_agent_id="agent-1", to_agent_id="agent-2", input="Find the capital of France.")
    
    assert task.status == "submitted"
    assert task.from_agent_id == "agent-1"
    assert task.to_agent_id == "agent-2"
    assert task.input == "Find the capital of France."
    assert task.output is None
    assert task.error is None
    
    initial_updated_at = task.updated_at
    
    # Let time pass slightly to ensure updated_at is different
    time.sleep(0.01)
    
    # 2. Update status to working
    store.update_status(task.id, status="working")
    
    updated_task = store.get(task.id)
    assert updated_task is not None
    assert updated_task.status == "working"
    assert updated_task.updated_at > initial_updated_at
    
    working_updated_at = updated_task.updated_at
    
    time.sleep(0.01)
    
    # 3. Update status to completed
    store.update_status(task.id, status="completed", output="Paris")
    
    completed_task = store.get(task.id)
    assert completed_task is not None
    assert completed_task.status == "completed"
    assert completed_task.output == "Paris"
    assert completed_task.updated_at > working_updated_at

def test_task_lifecycle_failed():
    store = TaskStore()
    
    # 1. Create task
    task = store.create(from_agent_id="agent-1", to_agent_id="agent-3", input="Divide by zero.")
    initial_updated_at = task.updated_at
    
    time.sleep(0.01)
    
    # 2. Update to working
    store.update_status(task.id, status="working")
    working_task = store.get(task.id)
    working_updated_at = working_task.updated_at
    
    time.sleep(0.01)
    
    # 3. Update to failed
    store.update_status(task.id, status="failed", error="ZeroDivisionError")
    
    failed_task = store.get(task.id)
    assert failed_task is not None
    assert failed_task.status == "failed"
    assert failed_task.error == "ZeroDivisionError"
    assert failed_task.updated_at > working_updated_at

def test_get_nonexistent_task():
    store = TaskStore()
    assert store.get("non-existent-id") is None

def test_update_nonexistent_task_does_not_raise():
    store = TaskStore()
    # Should silently return
    store.update_status("non-existent-id", status="working")
