export default {
  "version": 1,
  "days": 30,
  "generated_at": "2026-12-10T08:00:00Z",
  "prices_as_of": "2026-12-10",
  "unpriced_models": [],
  "last_backup": "2026-12-09T10:00:00Z",
  "projects": [
    {
      "name": "alpha",
      "directories": ["-w-alpha"],
      "roots": ["/w/alpha"],
      "tokens": {"input": 100, "output": 200, "cache_read": 300, "cache_write_5m": 0, "cache_write_1h": 0},
      "cost_usd": 5.0,
      "subagent_cost_usd": 1.0,
      "advisor_cost_usd": 0.5,
      "memory_files": 3,
      "models": [
        {"model": "claude-sonnet-5-5", "tokens": {"input": 100, "output": 200, "cache_read": 300, "cache_write_5m": 0, "cache_write_1h": 0}, "cost_usd": 5.0}
      ],
      "days": [
        {"date": "2026-12-09", "tokens": {"input": 100, "output": 200, "cache_read": 300, "cache_write_5m": 0, "cache_write_1h": 0}, "cost_usd": 5.0}
      ],
      "sessions": [
        {"id": "s1", "date": "2026-12-09", "tokens": {"input": 100, "output": 200, "cache_read": 300, "cache_write_5m": 0, "cache_write_1h": 0}, "cost_usd": 5.0}
      ]
    },
    {
      "name": "beta",
      "directories": ["-w-beta"],
      "roots": ["/w/beta"],
      "tokens": {"input": 10, "output": 20, "cache_read": 30, "cache_write_5m": 0, "cache_write_1h": 0},
      "cost_usd": 12.0,
      "subagent_cost_usd": 0,
      "advisor_cost_usd": 0,
      "memory_files": 0,
      "models": [
        {"model": "claude-opus-5-5", "tokens": {"input": 10, "output": 20, "cache_read": 30, "cache_write_5m": 0, "cache_write_1h": 0}, "cost_usd": 12.0}
      ],
      "days": [
        {"date": "2026-12-08", "tokens": {"input": 10, "output": 20, "cache_read": 30, "cache_write_5m": 0, "cache_write_1h": 0}, "cost_usd": 12.0}
      ],
      "sessions": [
        {"id": "s2", "date": "2026-12-08", "tokens": {"input": 10, "output": 20, "cache_read": 30, "cache_write_5m": 0, "cache_write_1h": 0}, "cost_usd": 12.0}
      ]
    }
  ]
}
