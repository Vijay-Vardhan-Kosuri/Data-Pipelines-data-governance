"""Spark Structured Streaming job for governed Kafka customer events."""
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, struct, to_json
from pyspark.sql.types import BooleanType, StringType, StructField, StructType

schema = StructType([
    StructField("event_id", StringType(), False), StructField("event_type", StringType(), False),
    StructField("occurred_at", StringType(), False), StructField("customer_id", StringType(), False),
    StructField("consent", BooleanType(), False), StructField("email", StringType(), True),
    StructField("governance", StructType([StructField("status", StringType(), False), StructField("quality_score", StringType(), False), StructField("classifications", StringType(), True)]), True),
])

spark = SparkSession.builder.appName("GovernedCustomerEventIngestion").getOrCreate()
raw = spark.readStream.format("kafka").option("kafka.bootstrap.servers", "kafka:9092").option("subscribe", "customer-events-governed").load()
events = raw.select(from_json(col("value").cast("string"), schema).alias("event")).select("event.*")
accepted = events.filter(col("governance.status") == "accepted")
query = accepted.select(to_json(struct("*")).alias("value")).writeStream.format("console").option("checkpointLocation", "/tmp/governflow-checkpoints").start()
query.awaitTermination()
