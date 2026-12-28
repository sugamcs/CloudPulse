import os
import psycopg

from psycopg.rows import dict_row


def get_connection():
    return psycopg.connect(
        os.getenv("DATABASE_URL", "dbname=cloudpulse"),
        connect_timeout=5
    )


def save_result(result):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                INSERT INTO websites (url)
                VALUES (%s)
                ON CONFLICT (url)
                DO UPDATE SET url = EXCLUDED.url
                RETURNING id;
            """, (result["url"],))

            website_id = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO monitoring_results (
                    website_id,
                    final_url,
                    status_code,
                    reachable,
                    latency_ms,
                    redirect_count,
                    message
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s);
            """, (
                website_id,
                result.get("final_url"),
                result.get("status_code"),
                result.get("reachable"),
                result.get("latency_ms"),
                result.get("redirect_count"),
                result.get("message")
            ))


def get_history():

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:

            cursor.execute("""
                SELECT websites.url, monitoring_results.*
                FROM monitoring_results
                JOIN websites
                ON websites.id = monitoring_results.website_id
                ORDER BY checked_at DESC, monitoring_results.id DESC
                LIMIT 100;
            """)

            return cursor.fetchall()