"""Configuration management for Machineuse distributed system."""

import os
import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Union
from dataclasses import dataclass, field, fields
from enum import Enum

logger = logging.getLogger(__name__)


class ConfigError(ValueError):
    """A configuration file could not be loaded."""


class DeploymentMode(Enum):
    """Deployment modes for Machineuse."""
    SINGLE_NODE = "single_node"
    DISTRIBUTED = "distributed"
    CONTROL_PLANE = "control_plane"
    WORKER_NODE = "worker_node"


class StorageBackend(Enum):
    """Available storage backends."""
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"


class AnalyticsBackend(Enum):
    """Available analytics backends."""
    DUCKDB = "duckdb"
    POSTGRESQL = "postgresql"


@dataclass
class StorageConfig:
    """Storage configuration settings."""
    backend: StorageBackend = StorageBackend.SQLITE
    connection_string: str = ":memory:"
    distributed: bool = False
    max_connections: int = 20
    connection_timeout: int = 30


@dataclass
class AnalyticsConfig:
    """Analytics configuration settings."""
    backend: AnalyticsBackend = AnalyticsBackend.DUCKDB
    connection_string: str = ":memory:"
    retention_days: int = 30
    collection_interval: int = 60
    batch_size: int = 100


@dataclass
class MessagingConfig:
    """NNG messaging configuration."""
    control_plane_address: str = "tcp://127.0.0.1:5555"
    worker_heartbeat_interval: int = 30
    worker_timeout: int = 120
    message_timeout: int = 5000
    max_retries: int = 3


@dataclass
class ContainerConfig:
    """Container management configuration."""
    base_path: str = "/var/lib/machineuse"
    max_instances_per_node: int = 50
    default_cpu_cores: int = 2
    default_memory_mb: int = 2048
    default_disk_mb: int = 20480
    snapshot_compression: str = "gzip"
    snapshot_compression_level: int = 6


@dataclass
class SchedulingConfig:
    """Load balancing and scheduling configuration."""
    cpu_weight: float = 0.3
    memory_weight: float = 0.4
    disk_weight: float = 0.2
    network_weight: float = 0.1
    rebalance_threshold: int = 20
    reserve_cpu_percent: int = 10
    reserve_memory_percent: int = 15


@dataclass
class MonitoringConfig:
    """Monitoring and alerting configuration."""
    metrics_enabled: bool = True
    health_check_interval: int = 60
    alert_thresholds: Dict[str, float] = field(default_factory=lambda: {
        "cpu_warning": 80.0,
        "cpu_critical": 95.0,
        "memory_warning": 85.0,
        "memory_critical": 95.0,
        "disk_warning": 80.0,
        "disk_critical": 90.0
    })
    smtp_server: Optional[str] = None
    smtp_port: int = 587
    alert_recipients: list = field(default_factory=list)


@dataclass
class APIConfig:
    """API server configuration."""
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    cors_enabled: bool = True
    cors_origins: list = field(default_factory=lambda: ["*"])
    auth_enabled: bool = False
    session_secret: Optional[str] = None


@dataclass
class MachineUseConfig:
    """Complete configuration for Machineuse system."""
    deployment_mode: DeploymentMode = DeploymentMode.SINGLE_NODE
    node_id: Optional[str] = None

    # Component configurations
    storage: StorageConfig = field(default_factory=StorageConfig)
    analytics: AnalyticsConfig = field(default_factory=AnalyticsConfig)
    messaging: MessagingConfig = field(default_factory=MessagingConfig)
    containers: ContainerConfig = field(default_factory=ContainerConfig)
    scheduling: SchedulingConfig = field(default_factory=SchedulingConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)
    api: APIConfig = field(default_factory=APIConfig)

    # Additional settings
    log_level: str = "INFO"
    data_dir: str = "/var/lib/machineuse"
    config_file: Optional[str] = None

    @classmethod
    def from_file(cls, config_path: Union[str, Path]) -> "MachineUseConfig":
        """Load configuration from JSON file, raising ConfigError on invalid input."""
        config_path = Path(config_path)
        try:
            with config_path.open(encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ConfigError(f"{config_path}: {exc}") from exc

        def check_fields(value, model, section):
            if not isinstance(value, dict):
                raise ConfigError(f"{config_path}: {section} must be a JSON object")
            unknown = value.keys() - {item.name for item in fields(model)}
            if unknown:
                names = ", ".join(sorted(unknown))
                raise ConfigError(f"{config_path}: unknown {section} field(s): {names}")

        def parse_enum(enum_class, value, name):
            try:
                return enum_class(value)
            except (ValueError, TypeError) as exc:
                raise ConfigError(f"{config_path}: invalid value for {name}") from exc

        check_fields(data, cls, "configuration")
        config = cls()
        sections = {
            "storage": StorageConfig,
            "analytics": AnalyticsConfig,
            "messaging": MessagingConfig,
            "containers": ContainerConfig,
            "scheduling": SchedulingConfig,
            "monitoring": MonitoringConfig,
            "api": APIConfig,
        }
        for key, value in data.items():
            if key in sections:
                model = sections[key]
                check_fields(value, model, key)
                section_data = value.copy()
                if key == "storage" and "backend" in section_data:
                    section_data["backend"] = parse_enum(
                        StorageBackend, section_data["backend"], "storage.backend"
                    )
                if key == "analytics" and "backend" in section_data:
                    section_data["backend"] = parse_enum(
                        AnalyticsBackend, section_data["backend"], "analytics.backend"
                    )
                setattr(config, key, model(**section_data))
            elif key == "deployment_mode":
                config.deployment_mode = parse_enum(DeploymentMode, value, key)
            else:
                setattr(config, key, value)

        config.config_file = str(config_path)
        logger.info(f"Loaded configuration from {config_path}")
        return config

    @classmethod
    def from_env(cls) -> "MachineUseConfig":
        """Load configuration from environment variables."""
        config = cls()

        # Top-level configuration
        config.deployment_mode = DeploymentMode(os.getenv("MACHINEUSE_DEPLOYMENT_MODE", "single_node"))
        config.node_id = os.getenv("MACHINEUSE_NODE_ID")
        config.log_level = os.getenv("MACHINEUSE_LOG_LEVEL", "INFO")
        config.data_dir = os.getenv("MACHINEUSE_DATA_DIR", "/var/lib/machineuse")

        # Storage configuration
        config.storage.backend = StorageBackend(os.getenv("MACHINEUSE_STORAGE_BACKEND", "sqlite"))
        config.storage.connection_string = os.getenv("MACHINEUSE_STORAGE_CONNECTION", ":memory:")
        config.storage.distributed = os.getenv("MACHINEUSE_STORAGE_DISTRIBUTED", "false").lower() == "true"

        # Analytics configuration
        config.analytics.backend = AnalyticsBackend(os.getenv("MACHINEUSE_ANALYTICS_BACKEND", "duckdb"))
        config.analytics.connection_string = os.getenv("MACHINEUSE_ANALYTICS_CONNECTION", ":memory:")
        config.analytics.retention_days = int(os.getenv("MACHINEUSE_ANALYTICS_RETENTION_DAYS", "30"))

        # Messaging configuration
        config.messaging.control_plane_address = os.getenv("MACHINEUSE_CONTROL_PLANE_ADDRESS", "tcp://127.0.0.1:5555")
        config.messaging.worker_heartbeat_interval = int(os.getenv("MACHINEUSE_WORKER_HEARTBEAT_INTERVAL", "30"))

        # Container configuration
        config.containers.base_path = os.getenv("MACHINEUSE_CONTAINER_BASE_PATH", "/var/lib/machineuse")
        config.containers.max_instances_per_node = int(os.getenv("MACHINEUSE_MAX_INSTANCES_PER_NODE", "50"))

        # API configuration
        config.api.host = os.getenv("MACHINEUSE_API_HOST", "0.0.0.0")
        config.api.port = int(os.getenv("MACHINEUSE_API_PORT", "8000"))
        config.api.debug = os.getenv("MACHINEUSE_API_DEBUG", "false").lower() == "true"

        logger.info("Loaded configuration from environment variables")
        return config

    def to_file(self, config_path: Union[str, Path]) -> None:
        """Save configuration to JSON file."""
        config_path = Path(config_path)
        config_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            # Convert dataclass to dictionary
            data = {
                "deployment_mode": self.deployment_mode.value,
                "node_id": self.node_id,
                "log_level": self.log_level,
                "data_dir": self.data_dir,
                "storage": {
                    "backend": self.storage.backend.value,
                    "connection_string": self.storage.connection_string,
                    "distributed": self.storage.distributed,
                    "max_connections": self.storage.max_connections,
                    "connection_timeout": self.storage.connection_timeout
                },
                "analytics": {
                    "backend": self.analytics.backend.value,
                    "connection_string": self.analytics.connection_string,
                    "retention_days": self.analytics.retention_days,
                    "collection_interval": self.analytics.collection_interval,
                    "batch_size": self.analytics.batch_size
                },
                "messaging": {
                    "control_plane_address": self.messaging.control_plane_address,
                    "worker_heartbeat_interval": self.messaging.worker_heartbeat_interval,
                    "worker_timeout": self.messaging.worker_timeout,
                    "message_timeout": self.messaging.message_timeout,
                    "max_retries": self.messaging.max_retries
                },
                "containers": {
                    "base_path": self.containers.base_path,
                    "max_instances_per_node": self.containers.max_instances_per_node,
                    "default_cpu_cores": self.containers.default_cpu_cores,
                    "default_memory_mb": self.containers.default_memory_mb,
                    "default_disk_mb": self.containers.default_disk_mb,
                    "snapshot_compression": self.containers.snapshot_compression,
                    "snapshot_compression_level": self.containers.snapshot_compression_level
                },
                "scheduling": {
                    "cpu_weight": self.scheduling.cpu_weight,
                    "memory_weight": self.scheduling.memory_weight,
                    "disk_weight": self.scheduling.disk_weight,
                    "network_weight": self.scheduling.network_weight,
                    "rebalance_threshold": self.scheduling.rebalance_threshold,
                    "reserve_cpu_percent": self.scheduling.reserve_cpu_percent,
                    "reserve_memory_percent": self.scheduling.reserve_memory_percent
                },
                "monitoring": {
                    "metrics_enabled": self.monitoring.metrics_enabled,
                    "health_check_interval": self.monitoring.health_check_interval,
                    "alert_thresholds": self.monitoring.alert_thresholds,
                    "smtp_server": self.monitoring.smtp_server,
                    "smtp_port": self.monitoring.smtp_port,
                    "alert_recipients": self.monitoring.alert_recipients
                },
                "api": {
                    "host": self.api.host,
                    "port": self.api.port,
                    "debug": self.api.debug,
                    "cors_enabled": self.api.cors_enabled,
                    "cors_origins": self.api.cors_origins,
                    "auth_enabled": self.api.auth_enabled,
                    "session_secret": self.api.session_secret
                }
            }

            with open(config_path, 'w') as f:
                json.dump(data, f, indent=2)

            logger.info(f"Saved configuration to {config_path}")

        except Exception as e:
            logger.error(f"Failed to save config to {config_path}: {e}")

    def get_storage_provider(self):
        """Get storage provider based on configuration."""
        from .storage.base import StorageFactory
        return StorageFactory.create_storage(
            self.storage.backend.value,
            self.storage.connection_string,
            distributed=self.storage.distributed
        )

    def get_analytics_provider(self):
        """Get analytics provider based on configuration."""
        from .storage.base import StorageFactory
        return StorageFactory.create_analytics(
            self.analytics.backend.value,
            self.analytics.connection_string
        )

    def is_distributed(self) -> bool:
        """Check if running in distributed mode."""
        return self.deployment_mode in [DeploymentMode.DISTRIBUTED, DeploymentMode.CONTROL_PLANE, DeploymentMode.WORKER_NODE]

    def is_control_plane(self) -> bool:
        """Check if this node is a control plane."""
        return self.deployment_mode == DeploymentMode.CONTROL_PLANE

    def is_worker_node(self) -> bool:
        """Check if this node is a worker node."""
        return self.deployment_mode == DeploymentMode.WORKER_NODE

    def validate(self) -> list:
        """Validate configuration and return list of errors."""
        errors = []

        # Validate node ID for distributed modes
        if self.is_distributed() and not self.node_id:
            errors.append("node_id is required for distributed deployment modes")

        # Validate storage configuration
        if self.storage.backend == StorageBackend.POSTGRESQL and not self.storage.connection_string.startswith("postgresql://"):
            errors.append("PostgreSQL backend requires valid connection string")

        # Validate messaging configuration
        if not self.messaging.control_plane_address:
            errors.append("control_plane_address is required")

        # Validate paths
        try:
            Path(self.data_dir).mkdir(parents=True, exist_ok=True)
        except Exception:
            errors.append(f"Cannot create data directory: {self.data_dir}")

        try:
            Path(self.containers.base_path).mkdir(parents=True, exist_ok=True)
        except Exception:
            errors.append(f"Cannot create container directory: {self.containers.base_path}")

        return errors


# Predefined configuration templates
SINGLE_NODE_CONFIG = MachineUseConfig(
    deployment_mode=DeploymentMode.SINGLE_NODE,
    storage=StorageConfig(
        backend=StorageBackend.SQLITE,
        connection_string="sqlite:///data/machineuse.db"
    ),
    analytics=AnalyticsConfig(
        backend=AnalyticsBackend.DUCKDB,
        connection_string="data/analytics.duckdb"
    )
)

CONTROL_PLANE_CONFIG = MachineUseConfig(
    deployment_mode=DeploymentMode.CONTROL_PLANE,
    storage=StorageConfig(
        backend=StorageBackend.POSTGRESQL,
        distributed=True
    ),
    analytics=AnalyticsConfig(
        backend=AnalyticsBackend.POSTGRESQL
    )
)

WORKER_NODE_CONFIG = MachineUseConfig(
    deployment_mode=DeploymentMode.WORKER_NODE,
    storage=StorageConfig(
        backend=StorageBackend.SQLITE,
        connection_string="sqlite:///data/worker.db"
    ),
    analytics=AnalyticsConfig(
        backend=AnalyticsBackend.DUCKDB,
        connection_string="data/worker_analytics.duckdb"
    )
)


def load_config(config_path: Optional[str] = None) -> MachineUseConfig:
    """Load configuration from file or environment variables."""
    # Try loading from specified file
    if config_path:
        return MachineUseConfig.from_file(config_path)

    # Try loading from default locations
    default_paths = [
        "/etc/machineuse/config.json",
        "config.json",
        "machineuse.json"
    ]

    for path in default_paths:
        if Path(path).exists():
            return MachineUseConfig.from_file(path)

    # Fall back to environment variables
    return MachineUseConfig.from_env()


def create_config_template(mode: str, output_path: str) -> None:
    """Create configuration template file."""
    templates = {
        "single_node": SINGLE_NODE_CONFIG,
        "control_plane": CONTROL_PLANE_CONFIG,
        "worker_node": WORKER_NODE_CONFIG
    }

    if mode not in templates:
        raise ValueError(f"Unknown config template: {mode}")

    config = templates[mode]
    config.to_file(output_path)
    print(f"Created {mode} configuration template at {output_path}")