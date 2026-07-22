from opentelemetry import trace, metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.resources import Resource

class TelemetryManager:
    def __init__(self, service_name: str, endpoint: str, enabled: bool = True):
        self.enabled = enabled
        self.service_name = service_name
        self.endpoint = endpoint

        if self.enabled:
            resource = Resource.create({"service.name": self.service_name})

            # Setup Tracing
            trace_provider = TracerProvider(resource=resource)
            span_processor = BatchSpanProcessor(
                OTLPSpanExporter(endpoint=self.endpoint, insecure=True)
            )
            trace_provider.add_span_processor(span_processor)
            trace.set_tracer_provider(trace_provider)
            self.tracer = trace.get_tracer(self.service_name)

            # Setup Metrics
            metric_reader = PeriodicExportingMetricReader(
                OTLPMetricExporter(endpoint=self.endpoint, insecure=True)
            )
            meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
            metrics.set_meter_provider(meter_provider)
            self.meter = metrics.get_meter(self.service_name)

            # Define Common Instruments
            self.eval_counter = self.meter.create_counter(
                "evaluations_total", description="Total document evaluations executed"
            )
            self.eval_duration = self.meter.create_histogram(
                "evaluation_duration_seconds", description="Duration of document evaluation"
            )
        else:
            self.tracer = None
            self.meter = None

    def get_tracer(self):
        return self.tracer if self.enabled else trace.get_tracer("noop")