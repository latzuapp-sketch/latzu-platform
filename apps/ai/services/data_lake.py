"""
Data Lake Manager with S3 + Delta Lake.

Implements data lake architecture from "Designing Data-Intensive Applications":
- Write-ahead log pattern
- Immutable events
- Time-partitioned storage
- ACID guarantees with Delta Lake
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import boto3
    from deltalake import DeltaTable, write_deltalake
    import pyarrow as pa
    S3_AVAILABLE = True
except ImportError:
    S3_AVAILABLE = False

from shared.logging import get_logger

logger = get_logger(__name__)


class DataLakeManager:
    """
    Manages data lake for all interaction data.

    Supports:
    - Local development: MinIO (S3-compatible)
    - Production: AWS S3

    Architecture (Lambda Architecture pattern):
    - Batch layer: S3 + Delta Lake (ACID, historical)
    - Speed layer: Real-time with Pulsar
    - Serving layer: Aggregated views

    Directory structure:
    s3://latzu-data-lake/
      /raw/               # Raw events (immutable)
        /interactions/    # Partitioned by date
        /model-responses/
        /feedback/
      /processed/         # Processed/categorized
        /categorized/
        /feedback-signals/
      /aggregated/        # Aggregated metrics
        /daily-metrics/
        /graph-quality/
      /delta/             # Delta Lake tables
        /interactions/
        /feedback/
    """

    def __init__(self):
        """
        Initialize Data Lake with AWS S3 or local MinIO.

        Credentials are loaded from settings (environment variables).
        """
        from shared.config import get_settings

        settings = get_settings()

        self.use_aws = settings.use_aws_s3
        self.bucket = settings.s3_bucket
        self.s3_endpoint = settings.s3_endpoint if not self.use_aws else None
        self.region = settings.s3_region

        if not S3_AVAILABLE:
            logger.warning("S3/Delta Lake not available. Install: pip install boto3 deltalake pyarrow")
            self.s3_client = None
            return

        try:
            if self.use_aws:
                # AWS S3 Configuration (Production)
                logger.info("🌐 Initializing Data Lake with AWS S3")

                # Use AWS credentials from environment or IAM role
                self.s3_client = boto3.client(
                    's3',
                    region_name=self.region,
                    aws_access_key_id=settings.aws_access_key_id or None,
                    aws_secret_access_key=settings.aws_secret_access_key or None,
                    aws_session_token=settings.aws_session_token or None,
                )

                logger.info(f"   ✓ Connected to AWS S3")
                logger.info(f"   Region: {self.region}")
                logger.info(f"   Bucket: {self.bucket}")

            else:
                # MinIO Configuration (Local Development)
                logger.info("🏠 Initializing Data Lake with MinIO (local)")

                self.s3_client = boto3.client(
                    's3',
                    endpoint_url=self.s3_endpoint,
                    aws_access_key_id=settings.minio_access_key,
                    aws_secret_access_key=settings.minio_secret_key,
                    region_name=self.region,
                )

            # Create bucket if doesn't exist
            try:
                self.s3_client.head_bucket(Bucket=self.bucket)
                logger.info(f"   ✓ Bucket exists: {self.bucket}")
            except:
                if self.use_aws:
                    # AWS S3
                    self.s3_client.create_bucket(
                        Bucket=self.bucket,
                        CreateBucketConfiguration={'LocationConstraint': self.region}
                    )
                else:
                    # MinIO
                    self.s3_client.create_bucket(Bucket=self.bucket)

                logger.info(f"   ✅ Created bucket: {self.bucket}")

            logger.info(f"✅ Data Lake initialized")
            logger.info(f"   Using: {'AWS S3' if self.use_aws else 'MinIO'}")
            logger.info(f"   Endpoint: {self.s3_endpoint if self.s3_endpoint else 'AWS default'}")
            logger.info(f"   Bucket: {self.bucket}")

        except Exception as e:
            logger.error(f"Error initializing Data Lake: {e}")
            self.s3_client = None

    async def write_raw_events(
        self,
        events: List[Dict],
        event_type: str,
        date: Optional[datetime] = None
    ):
        """
        Write raw events to S3 as Parquet with time partitioning.

        Benefits of Parquet:
        - Columnar storage (10x faster queries)
        - Better compression (5-10x smaller than JSON)
        - Type safety
        - Industry standard

        Path: s3://bucket/raw/{event_type}/year=YYYY/month=MM/day=DD/events.parquet
        """

        if not self.s3_client:
            logger.debug(f"S3 unavailable, would write {len(events)} events")
            return

        date = date or datetime.utcnow()

        # Time-partitioned path (Hive-style partitioning)
        key = f"raw/{event_type}/year={date.year}/month={date.month:02d}/day={date.day:02d}/events_{date.hour:02d}.parquet"

        try:
            import pandas as pd

            # Convert events to DataFrame
            df = pd.DataFrame(events)

            # Add partition columns
            df['partition_year'] = date.year
            df['partition_month'] = date.month
            df['partition_day'] = date.day

            # Convert to Parquet bytes
            parquet_buffer = df.to_parquet(
                engine='pyarrow',
                compression='snappy',  # Good balance of speed/compression
                index=False
            )

            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=parquet_buffer,
                ContentType='application/octet-stream',
                Metadata={
                    'format': 'parquet',
                    'compression': 'snappy',
                    'rows': str(len(events))
                }
            )

            # Calculate compression ratio
            json_size = len(json.dumps(events).encode('utf-8'))
            parquet_size = len(parquet_buffer)
            compression_ratio = json_size / parquet_size if parquet_size > 0 else 1

            logger.info(f"📝 Wrote {len(events)} events to S3 (Parquet): {key}")
            logger.info(f"   Size: {parquet_size:,} bytes (vs {json_size:,} JSON)")
            logger.info(f"   Compression: {compression_ratio:.1f}x smaller")

        except Exception as e:
            logger.error(f"Error writing to S3: {e}")

            # Fallback to JSON if Parquet fails
            try:
                json_key = key.replace('.parquet', '.json')
                content = '\n'.join([json.dumps(event) for event in events])

                self.s3_client.put_object(
                    Bucket=self.bucket,
                    Key=json_key,
                    Body=content.encode('utf-8'),
                    ContentType='application/json'
                )

                logger.warning(f"   Fallback: Wrote as JSON instead: {json_key}")
            except Exception as fallback_error:
                logger.error(f"Fallback also failed: {fallback_error}")

    async def write_to_delta_table(
        self,
        events: List[Dict],
        table_name: str,
        mode: str = "append"
    ):
        """
        Write events to Delta Lake table.

        Benefits:
        - ACID transactions
        - Time travel
        - Schema evolution
        - Efficient queries
        """

        if not S3_AVAILABLE:
            return

        try:
            # Convert to PyArrow table
            pa_table = pa.Table.from_pylist(events)

            # Delta table path
            table_path = f"s3://{self.bucket}/delta/{table_name}"

            # Write with Delta Lake
            write_deltalake(
                table_path,
                pa_table,
                mode=mode,
                storage_options={
                    "AWS_ENDPOINT_URL": self.s3_endpoint,
                    "AWS_ACCESS_KEY_ID": "minioadmin",
                    "AWS_SECRET_ACCESS_KEY": "minioadmin",
                    "AWS_REGION": "us-east-1",
                    "AWS_S3_ALLOW_UNSAFE_RENAME": "true"
                }
            )

            logger.info(f"💾 Wrote to Delta table: {table_name} ({len(events)} rows)")

        except Exception as e:
            logger.error(f"Error writing to Delta: {e}")

    async def query_interactions(
        self,
        start_date: datetime,
        end_date: datetime,
        filters: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Query interactions from Parquet files in S3.

        Reads Parquet files and returns as DataFrame → dict.

        Much faster than JSON:
        - Columnar format
        - Predicate pushdown
        - Only reads needed columns
        """

        if not S3_AVAILABLE:
            return []

        try:
            import pandas as pd

            # Try Delta Lake first (if exists)
            try:
                table_path = f"s3://{self.bucket}/delta/interactions"

                dt = DeltaTable(
                    table_path,
                    storage_options=self._get_storage_options()
                )

                # Query with filters - Delta Lake is optimized for this
                df = dt.to_pandas()

                logger.info(f"   📊 Loaded {len(df)} rows from Delta table")

            except:
                # Fallback: Read Parquet files directly
                logger.info(f"   📊 Reading raw Parquet files...")

                # List all parquet files in date range
                parquet_files = self._list_parquet_files(start_date, end_date)

                if not parquet_files:
                    return []

                # Read all parquet files into single DataFrame
                dfs = []
                for key in parquet_files[:100]:  # Limit to 100 files
                    try:
                        obj = self.s3_client.get_object(Bucket=self.bucket, Key=key)
                        df_part = pd.read_parquet(obj['Body'])
                        dfs.append(df_part)
                    except:
                        pass

                if not dfs:
                    return []

                df = pd.concat(dfs, ignore_index=True)

                logger.info(f"   📊 Loaded {len(df)} rows from {len(dfs)} Parquet files")

            # Apply filters
            mask = (pd.to_datetime(df['timestamp']) >= start_date) & (pd.to_datetime(df['timestamp']) <= end_date)

            if filters:
                if 'user_id' in filters:
                    mask &= df['user_id'] == filters['user_id']
                if 'graph_id' in filters:
                    mask &= df['graph_id'] == filters['graph_id']
                if 'interaction_type' in filters:
                    mask &= df['interaction_type'] == filters['interaction_type']

            # Return as list of dicts
            result = df[mask].to_dict('records')

            logger.info(f"   ✓ Filtered to {len(result)} matching interactions")

            return result

        except Exception as e:
            logger.error(f"Error querying interactions: {e}")
            import traceback
            logger.debug(traceback.format_exc())
            return []

    def _get_storage_options(self) -> Dict:
        """Get storage options for Delta Lake."""
        if self.use_aws:
            return {
                "AWS_REGION": self.region,
            }
        else:
            return {
                "AWS_ENDPOINT_URL": self.s3_endpoint,
                "AWS_ACCESS_KEY_ID": "minioadmin",
                "AWS_SECRET_ACCESS_KEY": "minioadmin",
                "AWS_REGION": self.region,
                "AWS_S3_ALLOW_UNSAFE_RENAME": "true"
            }

    def _list_parquet_files(self, start_date: datetime, end_date: datetime) -> List[str]:
        """List Parquet files in date range."""
        files = []

        # Generate partitions to check
        current = start_date
        while current <= end_date:
            prefix = f"raw/interactions/year={current.year}/month={current.month:02d}/day={current.day:02d}/"

            try:
                response = self.s3_client.list_objects_v2(
                    Bucket=self.bucket,
                    Prefix=prefix
                )

                for obj in response.get('Contents', []):
                    if obj['Key'].endswith('.parquet'):
                        files.append(obj['Key'])
            except:
                pass

            current += timedelta(days=1)

        return files

    async def get_aggregated_metrics(
        self,
        graph_id: str,
        days: int = 7
    ) -> Dict:
        """
        Get aggregated metrics for a graph.

        Returns:
        - Total interactions
        - Unique users
        - Most queried concepts
        - User satisfaction
        - Knowledge gaps
        """

        start_date = datetime.utcnow() - timedelta(days=days)
        end_date = datetime.utcnow()

        interactions = await self.query_interactions(
            start_date,
            end_date,
            filters={'graph_id': graph_id}
        )

        if not interactions:
            return {}

        # Aggregate
        metrics = {
            'graph_id': graph_id,
            'period_days': days,
            'total_interactions': len(interactions),
            'unique_users': len(set(i.get('user_id') for i in interactions)),
            'interaction_types': self._count_by_field(interactions, 'interaction_type'),
            'avg_session_length': self._calculate_avg_session(interactions),
        }

        return metrics

    def _count_by_field(self, events: List[Dict], field: str) -> Dict[str, int]:
        """Count occurrences of field values."""
        counts = {}
        for event in events:
            value = event.get(field)
            if value:
                counts[value] = counts.get(value, 0) + 1
        return counts

    def _calculate_avg_session(self, interactions: List[Dict]) -> float:
        """Calculate average session length."""
        sessions = {}

        for interaction in interactions:
            session_id = interaction.get('session_id')
            if not session_id:
                continue

            if session_id not in sessions:
                sessions[session_id] = []
            sessions[session_id].append(interaction.get('timestamp'))

        if not sessions:
            return 0.0

        # Calculate duration for each session
        durations = []
        for timestamps in sessions.values():
            if len(timestamps) > 1:
                timestamps.sort()
                duration = (timestamps[-1] - timestamps[0]).seconds / 60  # minutes
                durations.append(duration)

        return sum(durations) / len(durations) if durations else 0.0


# Singleton
_data_lake = None


def get_data_lake() -> DataLakeManager:
    """Get or create data lake manager."""
    global _data_lake
    if _data_lake is None:
        _data_lake = DataLakeManager()
    return _data_lake

