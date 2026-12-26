---
name: opentelemetry
description: OpenTelemetry instrumentation and collector pipelines — traces, metrics and logs, semantic conventions, sampling, and OTLP transport to your backend. Use when instrumenting an app, deploying otelcol agents or collectors, or debugging missing telemetry.
---

# OpenTelemetry

OTEL standardizes how telemetry is produced (SDKs, semantic
conventions) and moved (OTLP to a collector, then to backends like
Tempo/Jaeger for traces, Prometheus for metrics, Loki/Elasticsearch
for logs). Instrument once, stay backend-portable.

## The three signals, used honestly

- **Traces** answer "where did this request spend time" — one
  request tree with spans per operation.
- **Metrics** answer "how much / how often" over time — aggregations
  with low-cardinality labels only.
- **Logs** answer "what exactly happened" — structured events with
  trace/span IDs correlated into the trace view.

A span attribute that would be a metric label is usually a mistake:
high-cardinality values (user IDs, raw URLs) belong in traces/logs,
never as metric labels (see the `prometheus` skill on cardinality).

## Instrumentation

- Prefer auto-instrumentation for frameworks; manual spans only at
  boundaries you own (jobs, external calls, hot loops).
- Semantic conventions: `service.name`, `service.namespace`,
  `deployment.environment` as resource attributes on every signal —
  dashboards and alert routing key off these.
- Context propagation (W3C traceparent) across every hop you control;
  a trace that breaks at your API gateway is debugging with a blindfold.

## Collector architecture

- **Agent per host/app**: receives OTLP (gRPC 4317 / HTTP 4318),
  batches, adds host/resource attributes (hostname, env, box name),
  forwards. 
- **Gateway/central collector**: receives from agents, applies
  sampling/routing, exports to backends. Authenticate agent→gateway
  (basic auth header); verify the header is non-empty after rendering
  secrets — an empty `Authorization: Basic ` gets a 401 and the data
  is *dropped*, presenting as mysteriously stale metrics.
- Default receiver binds can be loopback-only (Tempo's OTLP receivers
  default to 127.0.0.1) — a central collector getting connection
  refused usually means an unconfigured bind address, set it explicitly.
- Enable the collector's own self-metrics and scrape them; an
  unmonitored pipeline fails silently by design (it drops what it
  can't deliver and keeps accepting).

## Sampling

- Head sampling (SDK decision at span start): simple, cheap, loses the
  interesting slow/error traces randomly.
- Tail sampling (collector, post-hoc): keep errors and slow traces,
  sample the healthy flood. Needs the collector to see whole traces.
- Start head-based (e.g. 10% + always-keep-errors if your SDK allows),
  move to tail when volume forces the question.

## Logs through OTLP (Loki-flavored lessons)

- Loki 3.x speaks OTLP natively; use the OTLP HTTP exporter into it
  rather than loki-specific exporters that may be removed.
- OTLP attributes arrive as structured metadata by default. Only
  promote low-cardinality resource attributes (service, env, host)
  to stream/index labels via explicit config; everything else stays
  metadata queried with line filters, never stream selectors.
- Set identity (service/env/host) via the collector's resource
  processor on the agent, AND as datapoint attributes when the
  metrics backend needs them as labels — missing either means fresh
  series with no labels or logs with no stream to select.

## Backend portability

Keep the SDK + OTLP contract stable and treat backends as replaceable:
traces to Tempo/Jaeger/a vendor, metrics to Prometheus, logs to
Loki/Elasticsearch. Switching backends should be a collector config
change, never a re-instrumentation project.
