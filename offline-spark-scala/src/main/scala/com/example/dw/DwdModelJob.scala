package com.example.dw

import org.apache.spark.sql.{DataFrame, SparkSession}
import org.apache.spark.sql.expressions.Window
import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._

object Schemas {
  val userSnapshot: StructType = StructType(Seq(
    StructField("snapshot_date", DateType),
    StructField("user_id", StringType),
    StructField("user_name", StringType),
    StructField("gender", StringType),
    StructField("birth_date", StringType),
    StructField("province", StringType),
    StructField("city", StringType),
    StructField("member_level", StringType),
    StructField("register_channel", StringType),
    StructField("register_time", StringType)
  ))

  val productSnapshot: StructType = StructType(Seq(
    StructField("snapshot_date", DateType),
    StructField("product_id", StringType),
    StructField("product_name", StringType),
    StructField("category_id", StringType),
    StructField("category_name", StringType),
    StructField("brand_id", StringType),
    StructField("brand_name", StringType),
    StructField("price", DecimalType(18, 2)),
    StructField("cost", DecimalType(18, 2))
  ))

  val order: StructType = StructType(Seq(
    StructField("order_id", StringType),
    StructField("user_id", StringType),
    StructField("order_status", StringType),
    StructField("order_channel", StringType),
    StructField("order_time", StringType),
    StructField("pay_time", StringType),
    StructField("total_amount", DecimalType(18, 2)),
    StructField("discount_amount", DecimalType(18, 2)),
    StructField("pay_amount", DecimalType(18, 2)),
    StructField("province", StringType),
    StructField("city", StringType)
  ))

  val orderItem: StructType = StructType(Seq(
    StructField("order_item_id", StringType),
    StructField("order_id", StringType),
    StructField("user_id", StringType),
    StructField("product_id", StringType),
    StructField("quantity", IntegerType),
    StructField("unit_price", DecimalType(18, 2)),
    StructField("discount_amount", DecimalType(18, 2)),
    StructField("item_pay_amount", DecimalType(18, 2)),
    StructField("created_at", StringType)
  ))

  val payment: StructType = StructType(Seq(
    StructField("payment_id", StringType),
    StructField("order_id", StringType),
    StructField("user_id", StringType),
    StructField("pay_amount", DecimalType(18, 2)),
    StructField("pay_time", StringType),
    StructField("pay_channel", StringType),
    StructField("pay_status", StringType)
  ))

  val refund: StructType = StructType(Seq(
    StructField("refund_id", StringType),
    StructField("order_item_id", StringType),
    StructField("order_id", StringType),
    StructField("user_id", StringType),
    StructField("refund_amount", DecimalType(18, 2)),
    StructField("refund_time", StringType),
    StructField("refund_status", StringType)
  ))

  val userEvent: StructType = StructType(Seq(
    StructField("event_id", StringType),
    StructField("event_time", StringType),
    StructField("user_id", StringType),
    StructField("product_id", StringType),
    StructField("event_type", StringType),
    StructField("amount", DecimalType(18, 2)),
    StructField("session_id", StringType)
  ))
}

object DwdModelJob {
  private val timestampFormat = "yyyy-MM-dd HH:mm:ss"

  def readCsv(spark: SparkSession, path: String, schema: StructType): DataFrame = {
    spark.read.schema(schema).option("header", "true").option("timestampFormat", timestampFormat).csv(path)
  }

  def buildScd2(
      source: DataFrame,
      keyColumns: Seq[String],
      attributeColumns: Seq[String],
      snapshotColumn: String,
      surrogateKey: String
  ): DataFrame = {
    val ordered = Window.partitionBy(keyColumns.map(col): _*).orderBy(col(snapshotColumn))
    val withChange = source
      .dropDuplicates((keyColumns :+ snapshotColumn): _*)
      .withColumn("attribute_hash", xxhash64(attributeColumns.map(col): _*))
      .withColumn("previous_hash", lag(col("attribute_hash"), 1).over(ordered))
      .withColumn("change_flag", when(col("previous_hash").isNull || col("attribute_hash") =!= col("previous_hash"), 1).otherwise(0))
      .withColumn("version", sum(col("change_flag")).over(ordered.rowsBetween(Window.unboundedPreceding, Window.currentRow)))

    val versions = withChange
      .groupBy((keyColumns ++ Seq("version")).map(col): _*)
      .agg(
        (min(col(snapshotColumn)).as("valid_from") +: attributeColumns.map(name => first(col(name)).as(name))): _*
      )

    val versionWindow = Window.partitionBy(keyColumns.map(col): _*).orderBy(col("valid_from"))
    versions
      .withColumn("next_valid_from", lead(col("valid_from"), 1).over(versionWindow))
      .withColumn("valid_to", when(col("next_valid_from").isNull, lit("9999-12-31").cast(DateType)).otherwise(date_sub(col("next_valid_from"), 1)))
      .withColumn("is_current", col("next_valid_from").isNull)
      .withColumn(surrogateKey, xxhash64((keyColumns ++ Seq("valid_from")).map(col): _*).cast(LongType))
      .select(
        (Seq(surrogateKey) ++ keyColumns ++ attributeColumns ++ Seq("valid_from", "valid_to", "is_current")).map(col): _*
      )
  }

  def main(args: Array[String]): Unit = {
    require(args.length % 2 == 0, "arguments must be key-value pairs")
    val params = args.sliding(2, 2).map(pair => pair(0) -> pair(1)).toMap
    val inputDir = params.getOrElse("--input-dir", sys.error("--input-dir is required"))
    val outputDir = params.getOrElse("--output-dir", sys.error("--output-dir is required"))

    val spark = SparkSession.builder()
      .appName("EcommerceDwdModelJob")
      .config("spark.sql.sources.partitionOverwriteMode", "dynamic")
      .config("spark.sql.shuffle.partitions", "8")
      .getOrCreate()

    try {
      run(spark, inputDir, outputDir)
    } finally {
      spark.stop()
    }
  }

  private def run(spark: SparkSession, inputDir: String, outputDir: String): Unit = {
    import spark.implicits._

    val userSnapshot = readCsv(spark, s"$inputDir/user_snapshots.csv", Schemas.userSnapshot)
      .withColumn("user_id", trim(col("user_id")))
    val productSnapshot = readCsv(spark, s"$inputDir/product_snapshots.csv", Schemas.productSnapshot)
      .withColumn("product_id", trim(col("product_id")))

    val dimUser = buildScd2(
      userSnapshot,
      Seq("user_id"),
      Seq("user_name", "gender", "birth_date", "province", "city", "member_level", "register_channel"),
      "snapshot_date",
      "user_sk"
    )
    val dimProduct = buildScd2(
      productSnapshot,
      Seq("product_id"),
      Seq("product_name", "category_id", "category_name", "brand_id", "brand_name", "price", "cost"),
      "snapshot_date",
      "product_sk"
    )

    val orders = readCsv(spark, s"$inputDir/orders.csv", Schemas.order)
      .withColumn("order_id", trim(col("order_id")))
      .withColumn("user_id", trim(col("user_id")))
      .dropDuplicates("order_id")
      .withColumn("order_time_ts", to_timestamp(col("order_time"), timestampFormat))
      .withColumn("order_date", to_date(col("order_time_ts")))
      .filter(col("order_time_ts").isNotNull)

    val bounds = orders.agg(min(col("order_date")).as("min_date"), max(col("order_date")).as("max_date")).head()
    val minDate = bounds.getDate(0)
    val maxDate = bounds.getDate(1)
    val dimDate = spark.sql(
      s"SELECT explode(sequence(to_date('$minDate'), to_date('$maxDate'), interval 1 day)) AS date_value"
    ).withColumn("date_sk", date_format(col("date_value"), "yyyyMMdd").cast(IntegerType))
      .withColumn("year", year(col("date_value")))
      .withColumn("month", month(col("date_value")))
      .withColumn("day", dayofmonth(col("date_value")))
      .withColumn("week_of_year", weekofyear(col("date_value")))
      .withColumn("day_of_week", dayofweek(col("date_value")))
      .withColumn("is_weekend", dayofweek(col("date_value")).isin(1, 7))
      .withColumn("dt", date_format(col("date_value"), "yyyy-MM-dd"))

    val dimChannel = Seq(
      (1, "APP", "APP商城", "ONLINE"),
      (2, "MINI_APP", "微信小程序", "ONLINE"),
      (3, "WEB", "官方网站", "ONLINE"),
      (4, "OFFLINE", "线下门店", "OFFLINE")
    ).toDF("channel_sk", "channel_code", "channel_name", "channel_type")

    dimUser.write.mode("overwrite").parquet(s"$outputDir/dim_user")
    dimProduct.write.mode("overwrite").parquet(s"$outputDir/dim_product")
    dimDate.write.mode("overwrite").partitionBy("dt").parquet(s"$outputDir/dim_date")
    dimChannel.write.mode("overwrite").parquet(s"$outputDir/dim_channel")

    val userDim = dimUser.select(
      col("user_sk"),
      col("user_id").as("dim_user_id"),
      col("valid_from").as("user_valid_from"),
      col("valid_to").as("user_valid_to")
    )
    val productDim = dimProduct.select(
      col("product_sk"),
      col("product_id").as("dim_product_id"),
      col("cost"),
      col("valid_from").as("product_valid_from"),
      col("valid_to").as("product_valid_to")
    )

    val orderItems = readCsv(spark, s"$inputDir/order_items.csv", Schemas.orderItem)
      .withColumn("order_item_id", trim(col("order_item_id")))
      .withColumn("order_id", trim(col("order_id")))
      .withColumn("user_id", trim(col("user_id")))
      .withColumn("product_id", trim(col("product_id")))
      .dropDuplicates("order_item_id")
      .withColumn("created_at_ts", to_timestamp(col("created_at"), timestampFormat))
      .filter(col("quantity") > 0)

    val factOrderItem = orderItems
      .join(orders, Seq("order_id", "user_id"), "inner")
      .join(userDim, col("user_id") === col("dim_user_id") && col("order_date").between(col("user_valid_from"), col("user_valid_to")), "inner")
      .join(productDim, col("product_id") === col("dim_product_id") && col("order_date").between(col("product_valid_from"), col("product_valid_to")), "inner")
      .join(dimChannel, col("order_channel") === col("channel_code"), "inner")
      .withColumn("date_sk", date_format(col("order_date"), "yyyyMMdd").cast(IntegerType))
      .withColumn("item_cost_amount", round(col("quantity").cast(DecimalType(18, 2)) * col("cost"), 2).cast(DecimalType(18, 2)))
      .select(
        col("order_item_id"), col("order_id"), col("user_sk"), col("product_sk"), col("date_sk"),
        col("channel_sk"), col("order_status"), col("quantity"), col("unit_price"),
        col("discount_amount"), col("item_pay_amount"), col("item_cost_amount"),
        col("order_time_ts").as("order_time"), col("created_at_ts").as("created_at"),
        date_format(col("order_date"), "yyyy-MM-dd").as("dt")
      )
    factOrderItem.write.mode("overwrite").partitionBy("dt").parquet(s"$outputDir/fact_order_item")

    val payments = readCsv(spark, s"$inputDir/payments.csv", Schemas.payment)
      .withColumn("payment_id", trim(col("payment_id")))
      .withColumn("user_id", trim(col("user_id")))
      .dropDuplicates("payment_id")
      .withColumn("pay_time_ts", to_timestamp(col("pay_time"), timestampFormat))
      .withColumn("pay_date", to_date(col("pay_time_ts")))
      .filter(col("pay_time_ts").isNotNull)

    val factPayment = payments
      .join(userDim, col("user_id") === col("dim_user_id") && col("pay_date").between(col("user_valid_from"), col("user_valid_to")), "inner")
      .withColumn("date_sk", date_format(col("pay_date"), "yyyyMMdd").cast(IntegerType))
      .select(
        col("payment_id"), col("order_id"), col("user_sk"), col("date_sk"), col("pay_amount"),
        col("pay_channel"), col("pay_status"), col("pay_time_ts").as("pay_time"),
        date_format(col("pay_date"), "yyyy-MM-dd").as("dt")
      )
    factPayment.write.mode("overwrite").partitionBy("dt").parquet(s"$outputDir/fact_payment")

    val refunds = readCsv(spark, s"$inputDir/refunds.csv", Schemas.refund)
      .withColumn("refund_id", trim(col("refund_id")))
      .withColumn("user_id", trim(col("user_id")))
      .dropDuplicates("refund_id")
      .withColumn("refund_time_ts", to_timestamp(col("refund_time"), timestampFormat))
      .withColumn("refund_date", to_date(col("refund_time_ts")))
      .filter(col("refund_time_ts").isNotNull)

    val factRefund = refunds
      .join(userDim, col("user_id") === col("dim_user_id") && col("refund_date").between(col("user_valid_from"), col("user_valid_to")), "inner")
      .withColumn("date_sk", date_format(col("refund_date"), "yyyyMMdd").cast(IntegerType))
      .select(
        col("refund_id"), col("order_item_id"), col("order_id"), col("user_sk"), col("date_sk"),
        col("refund_amount"), col("refund_status"), col("refund_time_ts").as("refund_time"),
        date_format(col("refund_date"), "yyyy-MM-dd").as("dt")
      )
    factRefund.write.mode("overwrite").partitionBy("dt").parquet(s"$outputDir/fact_refund")

    val events = readCsv(spark, s"$inputDir/behavior_events.csv", Schemas.userEvent)
      .withColumn("event_id", trim(col("event_id")))
      .withColumn("user_id", trim(col("user_id")))
      .withColumn("product_id", trim(col("product_id")))
      .dropDuplicates("event_id")
      .withColumn("event_time_ts", to_timestamp(col("event_time"), timestampFormat))
      .withColumn("event_date", to_date(col("event_time_ts")))
      .filter(col("event_time_ts").isNotNull)

    val factUserEvent = events
      .join(userDim, col("user_id") === col("dim_user_id") && col("event_date").between(col("user_valid_from"), col("user_valid_to")), "inner")
      .join(productDim, col("product_id") === col("dim_product_id") && col("event_date").between(col("product_valid_from"), col("product_valid_to")), "inner")
      .withColumn("date_sk", date_format(col("event_date"), "yyyyMMdd").cast(IntegerType))
      .select(
        col("event_id"), col("user_sk"), col("product_sk"), col("date_sk"), col("event_type"),
        col("amount").as("event_amount"), col("session_id"), col("event_time_ts").as("event_time"),
        date_format(col("event_date"), "yyyy-MM-dd").as("dt")
      )
    factUserEvent.write.mode("overwrite").partitionBy("dt").parquet(s"$outputDir/fact_user_event")
  }
}
