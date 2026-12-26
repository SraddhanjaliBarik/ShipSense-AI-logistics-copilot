# Databricks notebook source
# MAGIC %md
# MAGIC # ShipSense ETL: bronze, silver, gold
# MAGIC Upload the 4 Olist CSVs to the volume `workspace.logistics.raw` first.

# COMMAND ----------

spark.sql("CREATE SCHEMA IF NOT EXISTS workspace.logistics")
spark.sql("CREATE VOLUME IF NOT EXISTS workspace.logistics.raw")

# COMMAND ----------

from pyspark.sql import functions as F

RAW = "/Volumes/workspace/logistics/raw"

# BRONZE: raw files, untouched, with an ingestion timestamp
for f in ["orders", "order_items", "customers", "sellers"]:
    (spark.read.option("header", True).csv(f"{RAW}/olist_{f}_dataset.csv")
          .withColumn("_ingested_at", F.current_timestamp())
          .write.mode("overwrite").saveAsTable(f"workspace.logistics.bronze_{f}"))
print("bronze done")

# COMMAND ----------

# SILVER: typed and deduplicated
orders = (spark.table("workspace.logistics.bronze_orders")
    .dropDuplicates(["order_id"])
    .select("order_id", "customer_id", "order_status",
            F.to_timestamp("order_purchase_timestamp").alias("purchase_ts"),
            F.to_timestamp("order_delivered_customer_date").alias("delivered_ts"),
            F.to_timestamp("order_estimated_delivery_date").alias("estimated_ts")))
customers = spark.table("workspace.logistics.bronze_customers").select("customer_id", "customer_state")
orders.write.mode("overwrite").saveAsTable("workspace.logistics.silver_orders")

# GOLD: delivered orders with delay metrics
gold = (orders.filter("order_status = 'delivered' AND delivered_ts IS NOT NULL")
    .join(customers, "customer_id")
    .withColumn("delay_days",
                F.floor((F.unix_timestamp("delivered_ts") - F.unix_timestamp("estimated_ts")) / 86400).cast("int"))
    .withColumn("is_late", F.col("delay_days") > 0)
    .select("order_id", "purchase_ts", "delivered_ts", "estimated_ts",
            "customer_state", "delay_days", "is_late"))

# DATA QUALITY CHECKS: the job fails if any of these break
n = gold.count()
assert n > 90_000, f"too few rows: {n}"
assert gold.filter("order_id IS NULL").count() == 0, "null order ids"
assert gold.groupBy("order_id").count().filter("count > 1").count() == 0, "duplicate orders"
assert gold.filter("delivered_ts < purchase_ts").count() < n * 0.001, "bad timestamps"

gold.write.mode("overwrite").saveAsTable("workspace.logistics.gold_shipments")
late = gold.filter("is_late").count()
print(f"rows={n}, late rate={100 * late / n:.1f}%")
