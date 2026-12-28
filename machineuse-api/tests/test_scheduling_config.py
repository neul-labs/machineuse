"""Check that the load balancer honors scheduling configuration."""

from datetime import datetime, timedelta
from unittest.mock import AsyncMock

import pytest

from machineuse.core.config import SchedulingConfig
from machineuse.core.storage.base import NodeData
from machineuse.scheduling.load_balancer import LoadBalancer


def node(node_id, instance_count, age=0):
    now = datetime.now()
    return NodeData(
        node_id=node_id,
        address=f"tcp://{node_id}:5555",
        capabilities={"max_instances": 10},
        status="healthy",
        registered_at=now,
        last_heartbeat=now - timedelta(seconds=age),
        instance_count=instance_count,
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("threshold,expected", [(5, 1), (20, 0)])
async def test_rebalance_threshold(threshold, expected):
    storage = AsyncMock()
    storage.list_nodes.return_value = [node("a", 3), node("b", 5)]
    storage.list_node_instances.return_value = []
    balancer = LoadBalancer(storage, scheduling=SchedulingConfig(rebalance_threshold=threshold))
    result = await balancer.balance_cluster()
    assert result["overloaded_nodes"] == expected
    assert result["underloaded_nodes"] == expected


def test_configured_weights_and_defaults():
    default = LoadBalancer(AsyncMock())
    assert default.weights == {"cpu": 0.3, "memory": 0.4, "disk": 0.2, "network": 0.1}
    assert default.rebalance_threshold == 20
    assert default.worker_timeout == 120
    custom = LoadBalancer(
        AsyncMock(), scheduling=SchedulingConfig(
            cpu_weight=0.1, memory_weight=0.2, disk_weight=0.3, network_weight=0.4
        )
    )
    assert custom.weights == {"cpu": 0.1, "memory": 0.2, "disk": 0.3, "network": 0.4}


def test_heartbeat_timeout():
    candidate = node("a", 0, age=60)
    assert LoadBalancer(AsyncMock())._is_node_responsive(candidate)
    assert not LoadBalancer(AsyncMock(), worker_timeout=30)._is_node_responsive(candidate)


@pytest.mark.asyncio
async def test_resource_weights_change_placement():
    a = node("a", 1)
    b = node("b", 1)
    a.current_load = {"cpu_percent": 0, "memory_percent": 80, "disk_percent": 0}
    b.current_load = {"cpu_percent": 80, "memory_percent": 0, "disk_percent": 0}
    storage = AsyncMock()
    storage.list_nodes.return_value = [a, b]
    cpu_focused = LoadBalancer(
        storage, scheduling=SchedulingConfig(cpu_weight=0.8, memory_weight=0.1, disk_weight=0.1)
    )
    memory_focused = LoadBalancer(
        storage, scheduling=SchedulingConfig(cpu_weight=0.1, memory_weight=0.8, disk_weight=0.1)
    )
    assert await cpu_focused.select_best_node({}) == "a"
    assert await memory_focused.select_best_node({}) == "b"
