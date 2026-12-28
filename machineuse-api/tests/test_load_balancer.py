"""Regression tests for placement affinity on lightly loaded clusters."""

from datetime import datetime
from unittest.mock import AsyncMock

import pytest

from machineuse.core.storage.base import NodeData
from machineuse.scheduling.load_balancer import LoadBalancer


def idle_node(node_id, zone):
    now = datetime.now()
    return NodeData(
        node_id=node_id,
        address=f"tcp://{node_id}:5555",
        capabilities={"max_instances": 10, "zone": zone},
        status="healthy",
        registered_at=now,
        last_heartbeat=now,
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize(
    "requirements", [{"preferred_node": "b"}, {"preferred_zone": "west"}]
)
async def test_idle_node_preferences(reverse, requirements):
    nodes = [idle_node("a", "east"), idle_node("b", "west")]
    if reverse:
        nodes.reverse()
    storage = AsyncMock()
    storage.list_nodes.return_value = nodes
    balancer = LoadBalancer(storage)
    assert await balancer.select_best_node(requirements) == "b"


@pytest.mark.asyncio
async def test_unpreferred_idle_node_has_normalised_score():
    balancer = LoadBalancer(AsyncMock())
    assert await balancer._calculate_node_score(idle_node("a", "east"), {}) == pytest.approx(100)
