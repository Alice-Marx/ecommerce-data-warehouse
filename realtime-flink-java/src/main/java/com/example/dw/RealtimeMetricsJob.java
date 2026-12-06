package com.example.dw;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.flink.api.common.eventtime.WatermarkStrategy;
import org.apache.flink.api.common.functions.AggregateFunction;
import org.apache.flink.api.common.serialization.DeserializationSchema;
import org.apache.flink.api.common.state.ValueState;
import org.apache.flink.api.common.state.ValueStateDescriptor;
import org.apache.flink.api.common.typeinfo.TypeInformation;
import org.apache.flink.api.common.typeinfo.Types;
import org.apache.flink.configuration.Configuration;
import org.apache.flink.connector.base.DeliveryGuarantee;
import org.apache.flink.connector.kafka.sink.KafkaRecordSerializationSchema;
import org.apache.flink.connector.kafka.sink.KafkaRecordSerializationSchema.KafkaSinkContext;
import org.apache.flink.connector.kafka.sink.KafkaSink;
import org.apache.flink.connector.kafka.source.KafkaSource;
import org.apache.flink.connector.kafka.source.enumerator.initializer.OffsetsInitializer;
import org.apache.flink.connector.kafka.source.reader.deserializer.KafkaRecordDeserializationSchema;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.apache.flink.streaming.api.functions.KeyedProcessFunction;
import org.apache.flink.streaming.api.functions.windowing.ProcessWindowFunction;
import org.apache.flink.streaming.api.windowing.assigners.TumblingEventTimeWindows;
import org.apache.flink.streaming.api.windowing.time.Time;
import org.apache.flink.streaming.api.windowing.windows.TimeWindow;
import org.apache.flink.util.Collector;
import org.apache.kafka.clients.producer.ProducerRecord;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;

public class RealtimeMetricsJob {

    public static class EventDeserializer implements DeserializationSchema<OrderEvent> {
        private final ObjectMapper objectMapper = new ObjectMapper();

        @Override
        public OrderEvent deserialize(byte[] message) throws IOException {
            return objectMapper.readValue(message, OrderEvent.class);
        }

        @Override
        public TypeInformation<OrderEvent> getProducedType() {
            return TypeInformation.of(OrderEvent.class);
        }

        @Override
        public boolean isEndOfStream(OrderEvent nextElement) {
            return false;
        }
    }

    public static class MetricsAccumulator {
        public long viewCount;
        public long cartCount;
        public long orderCount;
        public long payCount;
        public double payAmount;
    }

    public static class MetricsAggregate implements AggregateFunction<OrderEvent, MetricsAccumulator, MetricsAccumulator> {
        @Override
        public MetricsAccumulator createAccumulator() {
            return new MetricsAccumulator();
        }

        @Override
        public MetricsAccumulator add(OrderEvent event, MetricsAccumulator accumulator) {
            if ("view".equalsIgnoreCase(event.getEventType())) {
                accumulator.viewCount++;
            } else if ("cart".equalsIgnoreCase(event.getEventType())) {
                accumulator.cartCount++;
            } else if ("order".equalsIgnoreCase(event.getEventType())) {
                accumulator.orderCount++;
            } else if ("pay".equalsIgnoreCase(event.getEventType())) {
                accumulator.payCount++;
                accumulator.payAmount += event.getAmount();
            }
            return accumulator;
        }

        @Override
        public MetricsAccumulator getResult(MetricsAccumulator accumulator) {
            return accumulator;
        }

        @Override
        public MetricsAccumulator merge(MetricsAccumulator a, MetricsAccumulator b) {
            a.viewCount += b.viewCount;
            a.cartCount += b.cartCount;
            a.orderCount += b.orderCount;
            a.payCount += b.payCount;
            a.payAmount += b.payAmount;
            return a;
        }
    }

    public static class MetricsWindowFunction
            extends ProcessWindowFunction<MetricsAccumulator, RealtimeMetric, String, TimeWindow> {
        @Override
        public void process(
                String key,
                Context context,
                Iterable<MetricsAccumulator> elements,
                Collector<RealtimeMetric> out) {
            MetricsAccumulator accumulator = elements.iterator().next();
            out.collect(new RealtimeMetric(
                    context.window().getStart(),
                    context.window().getEnd(),
                    accumulator.viewCount,
                    accumulator.cartCount,
                    accumulator.orderCount,
                    accumulator.payCount,
                    accumulator.payAmount));
        }
    }

    public static class MetricKafkaSerializer implements KafkaRecordSerializationSchema<RealtimeMetric> {
        private final String outputTopic;
        private final ObjectMapper objectMapper = new ObjectMapper();

        public MetricKafkaSerializer(String outputTopic) {
            this.outputTopic = outputTopic;
        }

        @Override
        public ProducerRecord<byte[], byte[]> serialize(
                RealtimeMetric metric,
                KafkaSinkContext context,
                Long timestamp) {
            byte[] key = String.valueOf(metric.getWindowStart()).getBytes(StandardCharsets.UTF_8);
            try {
                byte[] value = objectMapper.writeValueAsBytes(metric);
                return new ProducerRecord<>(outputTopic, key, value);
            } catch (IOException exception) {
                throw new IllegalStateException("failed to serialize realtime metric", exception);
            }
        }
    }

    private static Map<String, String> parseArgs(String[] args) {
        Map<String, String> values = new HashMap<>();
        for (int index = 0; index + 1 < args.length; index += 2) {
            values.put(args[index], args[index + 1]);
        }
        return values;
    }

    public static void main(String[] args) throws Exception {
        Map<String, String> params = parseArgs(args);
        String bootstrapServers = params.getOrDefault("--bootstrap-servers", "localhost:9092");
        String inputTopic = params.getOrDefault("--input-topic", "ecommerce_events");
        String outputTopic = params.getOrDefault("--output-topic", "ecommerce_realtime_metrics");
        String groupId = params.getOrDefault("--group-id", "ecommerce-realtime-metrics");

        StreamExecutionEnvironment environment = StreamExecutionEnvironment.getExecutionEnvironment();
        environment.setParallelism(1);
        environment.getConfig().setAutoWatermarkInterval(1000L);

        KafkaSource<OrderEvent> source = KafkaSource.<OrderEvent>builder()
                .setBootstrapServers(bootstrapServers)
                .setTopics(inputTopic)
                .setGroupId(groupId)
                .setStartingOffsets(OffsetsInitializer.earliest())
                .setDeserializer(KafkaRecordDeserializationSchema.valueOnly(new EventDeserializer()))
                .build();

        DataStream<OrderEvent> events = environment.fromSource(
                source,
                WatermarkStrategy.<OrderEvent>forBoundedOutOfOrderness(Duration.ofSeconds(120))
                        .withTimestampAssigner((event, timestamp) -> event.getEventTime()),
                "ecommerce-events");

        DataStream<OrderEvent> deduplicated = events
                .keyBy(OrderEvent::getEventId)
                .process(new KeyedProcessFunction<String, OrderEvent, OrderEvent>() {
                    private ValueState<Boolean> seen;

                    @Override
                    public void open(Configuration parameters) {
                        seen = getRuntimeContext().getState(
                                new ValueStateDescriptor<>("event-seen", Types.BOOLEAN));
                    }

                    @Override
                    public void processElement(
                            OrderEvent event,
                            Context context,
                            Collector<OrderEvent> out) throws Exception {
                        if (!Boolean.TRUE.equals(seen.value())) {
                            seen.update(true);
                            out.collect(event);
                        }
                    }
                });

        DataStream<RealtimeMetric> metrics = deduplicated
                .keyBy(event -> "global")
                .window(TumblingEventTimeWindows.of(Time.minutes(5)))
                .allowedLateness(Time.minutes(2))
                .aggregate(new MetricsAggregate(), new MetricsWindowFunction());

        KafkaSink<RealtimeMetric> sink = KafkaSink.<RealtimeMetric>builder()
                .setBootstrapServers(bootstrapServers)
                .setRecordSerializer(new MetricKafkaSerializer(outputTopic))
                .setDeliverGuarantee(DeliveryGuarantee.AT_LEAST_ONCE)
                .build();

        metrics.sinkTo(sink);
        environment.execute("ecommerce-realtime-metrics");
    }
}
