from prometheus_client import Counter, Histogram

audit_stage_duration_seconds = Histogram(
    "audit_stage_duration_seconds",
    "Duration of audit stages in seconds",
    labelnames=("stage",),
)

worker_job_total = Counter(
    "worker_job_total",
    "Count of worker jobs by queue and status",
    labelnames=("queue_name", "status"),
)

